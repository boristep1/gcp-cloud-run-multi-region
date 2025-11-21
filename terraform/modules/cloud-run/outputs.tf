output "service_url" {
  description = "URL of the Cloud Run service"
  value       = google_cloud_run_service.service.status[0].url
}

output "service_name" {
  description = "Name of the Cloud Run service"
  value       = google_cloud_run_service.service.name
}

output "neg_id" {
  description = "ID of the serverless NEG"
  value       = google_compute_region_network_endpoint_group.serverless_neg.id
}

output "service_account_email" {
  description = "Email of the service account"
  value       = google_service_account.cloud_run.email
}