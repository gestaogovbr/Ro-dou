{{/* The published symlink must remain in the path consumed by Airflow. */}}
{{- define "ro-dou.gitSync.configDir" -}}
/opt/airflow/git-sync/repo{{ if .Values.gitSync.sourceDir }}/{{ .Values.gitSync.sourceDir }}{{ end }}
{{- end }}

{{- define "ro-dou.gitSync.airflowMount" -}}
- name: dag-confs
  mountPath: /opt/airflow/git-sync
  readOnly: true
{{- end }}

{{/* A normal sidecar plus a one-shot init container works on Kubernetes 1.19+. */}}
{{- define "ro-dou.gitSync.container" -}}
{{- $sync := .root.Values.gitSync -}}
- name: {{ if .oneTime }}git-sync-init{{ else }}git-sync{{ end }}
  image: {{ printf "%s:%s" $sync.image.repository $sync.image.tag | quote }}
  imagePullPolicy: {{ $sync.image.pullPolicy }}
  args:
    - {{ printf "--repo=%s" $sync.repository | quote }}
    - {{ printf "--ref=%s" $sync.ref | quote }}
    - --root=/opt/airflow/git-sync/root
    - --link=/opt/airflow/git-sync/repo
    - --depth=1
    - --submodules=off
    - {{ printf "--period=%s" $sync.period | quote }}
    - {{ printf "--sync-timeout=%s" $sync.syncTimeout | quote }}
    - --max-failures=0
    {{- if .oneTime }}
    - --one-time=true
    {{- end }}
    {{- if $sync.secret.name }}
    - {{ printf "--username=%s" $sync.secret.username | quote }}
    {{- end }}
  env:
    {{- range $name, $value := $sync.env }}
    - name: {{ $name }}
      value: {{ $value | quote }}
    {{- end }}
    {{- if $sync.secret.name }}
    - name: GITSYNC_PASSWORD
      valueFrom:
        secretKeyRef:
          name: {{ $sync.secret.name | quote }}
          key: {{ $sync.secret.key | quote }}
    {{- end }}
  securityContext:
    runAsNonRoot: true
    runAsUser: 65533
    runAsGroup: 65533
    allowPrivilegeEscalation: false
    capabilities:
      drop: ["ALL"]
  resources:
    {{- toYaml $sync.resources | nindent 4 }}
  volumeMounts:
    - name: dag-confs
      mountPath: /opt/airflow/git-sync
{{- end }}

{{/* Check the selected directory with the same image/user as the consumer. */}}
{{- define "ro-dou.gitSync.checkConfig" -}}
- name: git-sync-check-config
  image: {{ printf "%s:%s" .Values.airflow.image.repository .Values.airflow.image.tag | quote }}
  imagePullPolicy: {{ .Values.airflow.image.pullPolicy }}
  command: ["python", "-c"]
  args:
    - |
      import os
      import pathlib
      import sys
      path = pathlib.Path(sys.argv[1])
      if not path.is_dir() or not os.access(path, os.R_OK | os.X_OK):
          sys.exit("Git configuration directory is missing or unreadable: " + str(path))
    - {{ include "ro-dou.gitSync.configDir" . | quote }}
  volumeMounts:
    {{- include "ro-dou.gitSync.airflowMount" . | nindent 4 }}
{{- end }}
