
# Main Terraform configuration for Cloud Run multi-region deployment

terraform {
  required_version = ">= 1.0"
  
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
    google-beta = {
      source  = "hashicorp/google-beta"
      version = "~> 5.0"
    }
  }

  backend "gcs" {
    bucket = "YOUR_TERRAFORM_STATE_BUCKET"  # Replace with your bucket
    prefix = "cloud-run/prod"
  }
}

provider "google" {
  project = var.project_id
}

provider "google-beta" {
  project = var.project_id
}

# Enable required APIs
resource "google_project_service" "required_apis" {
  for_each = toset([
    "run.googleapis.com",
    "compute.googleapis.com",
    "apigateway.googleapis.com",
    "servicemanagement.googleapis.com",
    "servicecontrol.googleapis.com",
    "monitoring.googleapis.com",
    "logging.googleapis.com",
    "cloudscheduler.googleapis.com",
    "cloudfunctions.googleapis.com",
    "pubsub.googleapis.com",
  ])

  service            = each.key
  disable_on_destroy = false
}

# Deploy Cloud Run to Europe
module "cloud_run_europe" {
  source = "./modules/cloud-run"

  project_id       = var.project_id
  region           = "europe-west1"
  service_name     = var.service_name
  container_image  = var.container_image
  min_instances    = var.min_instances
  max_instances    = var.max_instances
  environment      = var.environment

  depends_on = [google_project_service.required_apis]
}

# Deploy Cloud Run to US
module "cloud_run_us" {
  source = "./modules/cloud-run"

  project_id       = var.project_id
  region           = "us-central1"
  service_name     = var.service_name
  container_image  = var.container_image
  min_instances    = var.min_instances
  max_instances    = var.max_instances
  environment      = var.environment

  depends_on = [google_project_service.required_apis]
}

# Deploy Cloud Run to Asia
module "cloud_run_asia" {
  source = "./modules/cloud-run"

  project_id       = var.project_id
  region           = "asia-southeast1"
  service_name     = var.service_name
  container_image  = var.container_image
  min_instances    = var.min_instances
  max_instances    = var.max_instances
  environment      = var.environment

  depends_on = [google_project_service.required_apis]
}

# Global Load Balancer
module "load_balancer" {
  source = "./modules/load-balancer"

  project_id  = var.project_id
  domain_name = var.domain_name
  
  regional_negs = {
    europe = module.cloud_run_europe.neg_id
    us     = module.cloud_run_us.neg_id
    asia   = module.cloud_run_asia.neg_id
  }

  depends_on = [
    module.cloud_run_europe,
    module.cloud_run_us,
    module.cloud_run_asia,
  ]
}

# API Gateway (optional)
module "api_gateway" {
  source = "./modules/api-gateway"
  count  = var.enable_api_gateway ? 1 : 0

  project_id      = var.project_id
  region          = "europe-west1"
  api_id          = var.service_name
  openapi_spec    = "${path.module}/modules/api-gateway/openapi.yaml"
  backend_address = module.load_balancer.external_ip

  depends_on = [module.load_balancer]
}

# Monitoring and Alerting
module "monitoring" {
  source = "./modules/monitoring"

  project_id         = var.project_id
  service_name       = var.service_name
  notification_email = var.notification_email
  pagerduty_key      = var.pagerduty_key

  cloud_run_services = {
    europe = module.cloud_run_europe.service_name
    us     = module.cloud_run_us.service_name
    asia   = module.cloud_run_asia.service_name
  }

  depends_on = [
    module.cloud_run_europe,
    module.cloud_run_us,
    module.cloud_run_asia,
  ]
}
