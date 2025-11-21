variable "project_id" {
  description = "GCP Project ID"
  type        = string
}

variable "service_name" {
  description = "Name of the Cloud Run service"
  type        = string
  default     = "transport-api"
}

variable "container_image" {
  description = "Container image to deploy"
  type        = string
}

variable "min_instances" {
  description = "Minimum number of instances per region"
  type        = number
  default     = 5
}

variable "max_instances" {
  description = "Maximum number of instances per region"
  type        = number
  default     = 100
}

variable "environment" {
  description = "Environment name (e.g., production, staging)"
  type        = string
  default     = "production"
}

variable "domain_name" {
  description = "Domain name for SSL certificate"
  type        = string
}

variable "enable_api_gateway" {
  description = "Enable API Gateway"
  type        = bool
  default     = true
}

variable "notification_email" {
  description = "Email address for monitoring alerts"
  type        = string
}

variable "pagerduty_key" {
  description = "PagerDuty integration key (optional)"
  type        = string
  default     = ""
  sensitive   = true
}

