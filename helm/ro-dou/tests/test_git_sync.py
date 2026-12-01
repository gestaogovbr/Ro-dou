"""Render real Helm manifests without importing Airflow or contacting a cluster.

Run: python3 -m unittest discover -s helm/ro-dou/tests -v
Requires Helm 3 on PATH (or HELM_BIN) and PyYAML.
"""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import yaml


CHART = Path(__file__).resolve().parents[1]


class GitSyncChartTest(unittest.TestCase):
    def render(self, values=None, error=None):
        result = subprocess.run(
            [os.getenv("HELM_BIN", "helm"), "template", "test", str(CHART), "-f", "-"],
            input=yaml.safe_dump(values or {}),
            text=True,
            capture_output=True,
            check=False,
        )
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return [doc for doc in yaml.safe_load_all(result.stdout) if doc]

    def workloads(self, docs):
        pods = [
            doc["spec"]["template"]["spec"]
            for doc in docs
            if doc["kind"] == "Deployment"
            and doc["metadata"]["name"].split("-airflow-")[0] != doc["metadata"]["name"]
        ]
        self.assertEqual(len(pods), 3)
        return pods

    def test_disabled_keeps_baked_configs(self):
        docs = self.render()
        for pod in self.workloads(docs):
            self.assertNotIn("initContainers", pod)
            self.assertEqual(len(pod["containers"]), 1)
            self.assertNotIn("dag-confs", [v["name"] for v in pod["volumes"]])
        config = next(d for d in docs if d["metadata"]["name"].endswith("-airflow-config"))
        self.assertEqual(config["data"]["RO_DOU__DAG_CONF_DIR"], "/opt/airflow/dags/ro_dou/dag_confs")

    def test_enabled_has_local_volume_and_initial_sync_in_every_pod(self):
        docs = self.render({"gitSync": {"enabled": True, "repository": "https://example.org/config.git"}})
        self.assertNotIn("CronJob", [d["kind"] for d in docs])
        self.assertFalse(any("git-rsync" in d["metadata"]["name"] or "dag-confs-pvc" in d["metadata"]["name"] for d in docs))
        for pod in self.workloads(docs):
            volume = next(v for v in pod["volumes"] if v["name"] == "dag-confs")
            self.assertEqual(volume, {"name": "dag-confs", "emptyDir": {}})
            self.assertEqual(pod["securityContext"]["fsGroup"], 65533)
            init, check_config = pod["initContainers"]
            self.assertEqual(check_config["name"], "git-sync-check-config")
            self.assertEqual(check_config["image"], pod["containers"][0]["image"])
            self.assertTrue(check_config["volumeMounts"][0]["readOnly"])
            self.assertEqual(check_config["args"][1], "/opt/airflow/git-sync/repo")
            main, sidecar = pod["containers"]
            self.assertIn("--one-time=true", init["args"])
            self.assertNotIn("--one-time=true", sidecar["args"])
            self.assertNotIn("restartPolicy", init)  # conventional init, Kubernetes 1.19+
            for sync in (init, sidecar):
                self.assertEqual(sync["image"], "registry.k8s.io/git-sync/git-sync:v4.8.1")
                self.assertIn("--period=5m", sync["args"])
                self.assertIn("--sync-timeout=120s", sync["args"])
                self.assertIn("--root=/opt/airflow/git-sync/root", sync["args"])
                self.assertIn("--link=/opt/airflow/git-sync/repo", sync["args"])
                self.assertTrue(sync["securityContext"]["runAsNonRoot"])
                self.assertEqual(sync["securityContext"]["runAsUser"], 65533)
                self.assertNotIn("GITSYNC_PASSWORD", [e["name"] for e in sync["env"]])
            mount = next(m for m in main["volumeMounts"] if m["name"] == "dag-confs")
            self.assertTrue(mount["readOnly"])
            self.assertEqual(mount["mountPath"], "/opt/airflow/git-sync")
            for container in (main, init, sidecar):
                self.assertTrue(all("subPath" not in m for m in container["volumeMounts"]))
        config = next(d for d in docs if d["metadata"]["name"].endswith("-airflow-config"))
        self.assertEqual(config["data"]["RO_DOU__DAG_CONF_DIR"], "/opt/airflow/git-sync/repo")

    def test_custom_settings_and_secret_are_used_only_by_sync(self):
        docs = self.render({
            "airflow": {"config": {"RO_DOU__DAG_CONF_DIR": "/ignored"}},
            "gitSync": {
                "enabled": True, "repository": "https://example.org/private.git",
                "ref": "release/config", "sourceDir": "team/dag_confs",
                "period": "30s", "syncTimeout": "60s",
                "env": {"HTTPS_PROXY": "http://proxy.example.org:8080"},
                "secret": {"name": "git-credentials", "key": "pat", "username": "git-user"},
                "resources": {"requests": {"cpu": "10m", "memory": "64Mi"}},
                "image": {"repository": "mirror.example.org/git-sync", "tag": "v4.8.1"},
            },
        })
        config = next(d for d in docs if d["metadata"]["name"].endswith("-airflow-config"))
        self.assertEqual(config["data"]["RO_DOU__DAG_CONF_DIR"], "/opt/airflow/git-sync/repo/team/dag_confs")
        for pod in self.workloads(docs):
            main, sidecar = pod["containers"]
            self.assertNotIn("env", main)
            for sync in (pod["initContainers"][0], sidecar):
                self.assertEqual(sync["image"], "mirror.example.org/git-sync:v4.8.1")
                for arg in ("--ref=release/config", "--period=30s", "--sync-timeout=60s", "--username=git-user"):
                    self.assertIn(arg, sync["args"])
                env = {e["name"]: e for e in sync["env"]}
                self.assertEqual(env["HTTPS_PROXY"]["value"], "http://proxy.example.org:8080")
                self.assertEqual(env["GITSYNC_PASSWORD"]["valueFrom"]["secretKeyRef"], {"name": "git-credentials", "key": "pat"})
                self.assertEqual(sync["resources"]["requests"], {"cpu": "10m", "memory": "64Mi"})

    def test_source_directory_change_triggers_rollout(self):
        annotations = []
        for source in ("team-a", "team-b"):
            docs = self.render({"gitSync": {"enabled": True, "repository": "https://example.org/repo.git", "sourceDir": source}})
            annotations.append({d["metadata"]["name"]: d["spec"]["template"]["metadata"]["annotations"]["checksum/airflow-config"] for d in docs if d["kind"] == "Deployment" and "-airflow-" in d["metadata"]["name"]})
        self.assertEqual(len(annotations[0]), 3)
        for name, checksum in annotations[0].items():
            self.assertNotEqual(checksum, annotations[1][name])

    def test_directory_check_accepts_published_symlink_and_rejects_missing_directory(self):
        docs = self.render({"gitSync": {"enabled": True, "repository": "https://example.org/repo.git"}})
        check = self.workloads(docs)[0]["initContainers"][1]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            checkout = root / "commit-a"
            checkout.mkdir()
            link = root / "repo"
            link.symlink_to(checkout, target_is_directory=True)
            for path, expected in ((link, 0), (link / "missing", 1)):
                with self.subTest(path=path):
                    result = subprocess.run(["python3", "-c", check["args"][0], str(path)], capture_output=True, text=True, check=False)
                    self.assertEqual(result.returncode, expected, result.stderr)
                    if expected:
                        self.assertIn("missing or unreadable", result.stderr)

    def test_missing_repository_fails(self):
        self.render({"gitSync": {"enabled": True}}, error="gitSync.repository is required")

    def test_invalid_source_paths_fail(self):
        for source in ("/absolute", "..", "../escape", "a/../b", "a/..", "a:b"):
            with self.subTest(source=source):
                self.render({"gitSync": {"enabled": True, "repository": "https://example.org/repo.git", "sourceDir": source}}, error="gitSync.sourceDir must be a relative path")

    def test_legacy_enabled_fails_even_when_new_sync_enabled(self):
        for enabled in (False, True):
            with self.subTest(enabled=enabled):
                self.render({"gitRsync": {"enabled": True}, "gitSync": {"enabled": enabled, "repository": "https://example.org/repo.git"}}, error="gitRsync.enabled is no longer supported")

    def test_legacy_disabled_is_harmless(self):
        self.render({"gitRsync": {"enabled": False}})


if __name__ == "__main__":
    unittest.main()
