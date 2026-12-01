"""Opt-in Docker integration against a synthetic local Git repository.

GITSYNC_DOCKER_TESTS=1 python3 -m unittest discover -s helm/ro-dou/tests -v
Uses no cluster, real credentials or external Git server. Docker may pull images.
"""

import contextlib
import os
from pathlib import Path
import subprocess
import tempfile
import time
import unittest
import uuid

import test_git_sync


@unittest.skipUnless(os.getenv("GITSYNC_DOCKER_TESTS") == "1", "opt-in Docker integration")
class GitSyncRuntimeTest(unittest.TestCase):
    def run_command(self, *args, **kwargs):
        result = subprocess.run(args, text=True, capture_output=True, check=False, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def restore_owner(self, storage):
        # Only restore ownership of files created by this test's non-root container.
        code = "import os,sys; uid=int(sys.argv[1]); gid=int(sys.argv[2]); paths=['/data']; paths += [os.path.join(root, name) for root, dirs, files in os.walk('/data') for name in dirs + files]; [os.chown(path, uid, gid, follow_symlinks=False) for path in paths]"
        self.run_command("docker", "run", "--rm", "--user=0", "-v", f"{storage}:/data", os.getenv("GITSYNC_READER_IMAGE", "python:3.10-bookworm"), "python", "-c", code, str(os.getuid()), str(os.getgid()), timeout=30)

    def test_initial_sync_updates_failures_recovery_and_airflow_uid(self):
        with contextlib.ExitStack() as cleanup:
            tmp = cleanup.enter_context(tempfile.TemporaryDirectory(prefix="ro-dou-git-sync-"))
            fixture = Path(tmp)
            fixture.chmod(0o755)
            remote = fixture / "remote"
            remote.mkdir()
            storage = fixture / "storage"
            storage.mkdir(mode=0o777)
            storage.chmod(0o777)  # writable emptyDir supplied by Kubernetes fsGroup
            cleanup.callback(self.restore_owner, storage)
            self.run_command("git", "init", "-b", "main", str(remote))
            configs = remote / "dag_confs"
            configs.mkdir()
            (configs / "old.yaml").write_text("id: synthetic_old\n")

            def commit():
                self.run_command("git", "-C", str(remote), "add", "-A")
                self.run_command("git", "-C", str(remote), "-c", "user.name=Synthetic Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-m", "test fixture")

            commit()
            chart = test_git_sync.GitSyncChartTest()
            docs = chart.render({"gitSync": {"enabled": True, "repository": "file:///fixtures/remote", "sourceDir": "dag_confs", "period": "100ms"}})
            pod = chart.workloads(docs)[0]
            initial, check = pod["initContainers"]
            sidecar = pod["containers"][1]

            def command(container):
                return ["docker", "run", "--rm", "--user=65533:65533", "--cap-drop=ALL", "--security-opt=no-new-privileges", "-v", f"{fixture}:/fixtures:ro", "-v", f"{storage}:/opt/airflow/git-sync", container["image"], *container["args"], "--git-config=safe.directory:/fixtures/remote/.git"]

            self.run_command(*command(initial), timeout=30)
            # Resolve absolute container symlink paths inside the reader container.
            reader_image = os.getenv("GITSYNC_READER_IMAGE", "python:3.10-bookworm")

            def read_as_airflow(code, *args, success=True):
                result = subprocess.run(["docker", "run", "--rm", "--user=50000:0", "--group-add=65533", "-v", f"{storage}:/opt/airflow/git-sync:ro", reader_image, "python", "-c", code, *args], text=True, capture_output=True, timeout=30)
                if success:
                    self.assertEqual(result.returncode, 0, result.stderr)
                else:
                    self.assertNotEqual(result.returncode, 0)
                return result

            read_as_airflow(check["args"][0], check["args"][1])
            read_as_airflow(check["args"][0], check["args"][1] + "/missing", success=False)
            read_as_airflow("from pathlib import Path; assert Path('/opt/airflow/git-sync/repo/dag_confs/old.yaml').read_text() == 'id: synthetic_old\\n'")

            name = "ro-dou-git-sync-test-" + uuid.uuid4().hex[:12]
            running_command = command(sidecar)
            running_command[3:3] = ["--name", name]
            process = subprocess.Popen(running_command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            try:
                (configs / "old.yaml").unlink()
                (configs / "new.yaml").write_text("id: synthetic_new\n")
                commit()
                expected = self.run_command("git", "-C", str(remote), "rev-parse", "HEAD").stdout.strip()
                deadline = time.monotonic() + 20
                while time.monotonic() < deadline:
                    if (storage / "repo").is_symlink() and Path(os.readlink(storage / "repo")).name == expected:
                        break
                    if process.poll() is not None:
                        self.fail(process.communicate()[1])
                    time.sleep(0.1)
                else:
                    self.fail("sidecar did not publish the new commit")
                read_as_airflow("from pathlib import Path; p=Path('/opt/airflow/git-sync/repo/dag_confs'); assert (p/'new.yaml').read_text() == 'id: synthetic_new\\n'; assert not (p/'old.yaml').exists()")
                remote.rename(fixture / "unavailable")
                process.communicate(timeout=20)
                self.assertNotEqual(process.returncode, 0)
                read_as_airflow("from pathlib import Path; assert Path('/opt/airflow/git-sync/repo/dag_confs/new.yaml').is_file()")
                # A first sync with an unavailable remote cannot release the init.
                failed = subprocess.run(command(initial), capture_output=True, text=True, timeout=30)
                self.assertNotEqual(failed.returncode, 0)
                (fixture / "unavailable").rename(remote)
                self.run_command(*command(initial), timeout=30)
                read_as_airflow(check["args"][0], check["args"][1])
                # Recreating a pod starts with an empty volume and must clone again.
                storage = fixture / "recreated-storage"
                storage.mkdir(mode=0o777)
                storage.chmod(0o777)
                cleanup.callback(self.restore_owner, storage)
                self.run_command(*command(initial), timeout=30)
                read_as_airflow(check["args"][0], check["args"][1])
                read_as_airflow("from pathlib import Path; assert Path('/opt/airflow/git-sync/repo/dag_confs/new.yaml').is_file()")
            finally:
                if process.poll() is None:
                    subprocess.run(["docker", "stop", name], capture_output=True, timeout=20, check=False)
                    process.communicate(timeout=20)
