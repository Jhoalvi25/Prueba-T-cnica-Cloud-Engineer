variable "bucket_name" {
  description = "Nombre del bucket S3 (unico global)"
  type        = string
}

variable "environment" {
  description = "Ambiente del recurso"
  type        = string
  default     = "Production"
}

variable "project_name" {
  description = "Nombre de la aplicacion del escenario"
  type        = string
  default     = "sentiment-analysis-app"
}

variable "data_classification" {
  description = "Clasificacion de datos almacenados"
  type        = string
  default     = "PII"
}

variable "owner" {
  description = "Unidad de negocio duena del recurso"
  type        = string
  default     = "business-unit-engagement"
}

variable "create_bucket_policy" {
  description = "Habilita la resource policy que restringe operaciones de escritura por rango IP"
  type        = bool
  default     = false
}

variable "allowed_ip_cidrs" {
  description = "Rangos IP (CIDR) autorizados para escritura cuando create_bucket_policy = true"
  type        = list(string)
  default     = []

  validation {
    condition     = !var.create_bucket_policy || length(var.allowed_ip_cidrs) > 0
    error_message = "allowed_ip_cidrs no puede estar vacio cuando create_bucket_policy = true (evita bloqueo accidental del acceso legitimo)."
  }
}
