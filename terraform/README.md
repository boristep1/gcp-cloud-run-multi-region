# Terraform Infrastructure

This directory contains the Terraform configuration for deploying the multi-region Cloud Run architecture.

## Structure


terraform/
├── main.tf                 # Root module
├── variables.tf            # Input variables
├── outputs.tf              # Output values
├── terraform.tfvars.example # Example variable values
└── modules/
    ├── cloud-run/          # Cloud Run service module
    ├── load-balancer/      # Global LB module
    ├── api-gateway/        # API Gateway module
    └── monitoring/         # Monitoring & alerting module


## Usage

### 1. Configure Variables

```bash
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars`:

```hcl
project_id = "your-gcp-project-id"
regions    = ["europe-west1", "us-central1", "asia-southeast1"]
domain_name = "api.yourdomain.com"
environment = "production"
```

### 2. Initialize

```bash
terraform init
```

### 3. Plan

```bash
terraform plan -out=tfplan
```

### 4. Apply

```bash
terraform apply tfplan
```

## Modules

### cloud-run

Deploys Cloud Run services in specified regions.

**Inputs:**

- `project_id` - GCP project ID
- `region` - Deployment region
- `container_image` - Container image URL
- `min_instances` - Minimum instances (default: 5)
- `max_instances` - Maximum instances (default: 100)

**Outputs:**

- `service_url` - Cloud Run service URL
- `neg_id` - Serverless NEG ID

### load-balancer

Creates Global Load Balancer with SSL.

**Inputs:**

- `project_id` - GCP project ID
- `regional_negs` - List of NEG IDs
- `domain_name` - Domain for SSL certificate

**Outputs:**
- `external_ip` - Load balancer IP address
- `ssl_certificate_id` - Managed SSL certificate ID

### api-gateway

Deploys API Gateway with OpenAPI spec.

**Inputs:**

- `project_id` - GCP project ID
- `region` - Gateway region
- `openapi_spec` - Path to OpenAPI YAML

**Outputs:**

- `gateway_url` - API Gateway URL

### monitoring

Sets up monitoring and alerting.

**Inputs:**

- `project_id` - GCP project ID
- `notification_email` - Email for alerts

**Outputs:**

- `dashboard_url` - Monitoring dashboard URL

## State Management

This configuration uses GCS backend for state storage:

```hcl
terraform {
  backend "gcs" {
    bucket = "your-terraform-state-bucket"
    prefix = "cloud-run/prod"
  }
}
```

Create the bucket before initializing:

```bash
gsutil mb gs://your-terraform-state-bucket
gsutil versioning set on gs://your-terraform-state-bucket
```

## Outputs

After deployment, retrieve outputs:

```bash
terraform output
terraform output -json > outputs.json
```

Key outputs:

- `load_balancer_ip` - External IP address
- `cloud_run_urls` - Map of region to Cloud Run URL
- `monitoring_dashboard_url` - Dashboard URL
