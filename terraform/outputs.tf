output "load_balancer_ip" {
  description = "External IP address of the load balancer"
  value       = module.load_balancer.external_ip
}

output "cloud_run_urls" {
  description = "Cloud Run service URLs by region"
  value = {
    europe = module.cloud_run_europe.service_url
    us     = module.cloud_run_us.service_url
    asia   = module.cloud_run_asia.service_url
  }
}

output "api_gateway_url" {
  description = "API Gateway URL (if enabled)"
  value       = var.enable_api_gateway ? module.api_gateway[0].gateway_url : null
}

output "monitoring_dashboard_url" {
  description = "URL to the monitoring dashboard"
  value       = module.monitoring.dashboard_url
}

output "dns_configuration" {
  description = "DNS A record to configure"
  value = {
    name  = var.domain_name
    type  = "A"
    value = module.load_balancer.external_ip
  }
}

