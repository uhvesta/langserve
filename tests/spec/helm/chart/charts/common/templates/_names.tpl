{{- define "common.name" -}}
{{ .Chart.Name | trunc 63 }}
{{- end }}
