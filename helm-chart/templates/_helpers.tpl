{{/*
Generate the full name for resources.
*/}}
{{- define "cream.fullname" -}}
{{- printf "%s" .Release.Name | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{/*
Common labels.
*/}}
{{- define "cream.labels" -}}
app.kubernetes.io/name: cream-de-la-creme
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
helm.sh/chart: {{ .Chart.Name }}-{{ .Chart.Version }}
{{- end -}}

{{/*
Frontend selector labels.
*/}}
{{- define "cream.frontend.selectorLabels" -}}
app: {{ include "cream.fullname" . }}-frontend
component: frontend
{{- end -}}

{{/*
Database selector labels.
*/}}
{{- define "cream.db.selectorLabels" -}}
app: {{ include "cream.fullname" . }}-db
component: database
{{- end -}}
