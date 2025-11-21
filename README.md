```markdown
# GCP Cloud Run Multi-Region Architecture

A production-ready, multi-region Cloud Run deployment with global load balancing, API Gateway integration, and automated scaling for handling predictable traffic spikes.

## 🏗️ Architecture Overview

This solution implements a highly available, multi-region architecture using:

- **Cloud Run** for serverless compute across multiple regions
- **Global Load Balancer** with Serverless NEGs for intelligent traffic routing
- **API Gateway** for centralized authentication and rate limiting
- **Cloud Monitoring** for comprehensive observability
- **Scheduled warm-up** to prevent cold starts during traffic spikes

```
![Schema]( assets/cr-gh.png)

## 🚀 Quick Start

### Prerequisites

- Google Cloud Project with billing enabled
- `gcloud` CLI installed and authenticated
- Terraform >= 1.0
- Docker (for building container images)

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/gcp-cloud-run-multi-region.git
cd gcp-cloud-run-multi-region
```

### 2. Configure Variables

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your project details
```

### 3. Deploy Infrastructure

```bash
# Initialize Terraform
terraform init

# Review the plan
terraform plan

# Apply the configuration
terraform apply
```

### 4. Build and Deploy Application

```bash
cd ../app
./build.sh
```

Or use Cloud Build:

```bash
gcloud builds submit --config=../cloud-build/cloudbuild.yaml
```

## 📋 Features

### ✅ Multi-Region Deployment
- Automatic deployment to 3 regions (configurable)
- Global load balancing with health checks
- Automatic SSL certificate management

### ✅ Scaling & Performance
- Configurable min/max instances per region
- Pre-warmed instances to prevent cold starts
- Scheduled warm-up for predictable traffic spikes
- Container concurrency tuning

### ✅ Security
- Workload Identity for secure service authentication
- API Gateway with authentication and rate limiting
- Least-privilege IAM roles
- Managed SSL certificates

### ✅ Observability
- Cloud Monitoring dashboards
- Alerting for latency, errors, and instance count
- Structured logging
- Request tracing

## 📊 Cost Optimization

This architecture is designed for cost efficiency:

- **Pay-per-use**: Only charged for actual request processing time
- **Scheduled scaling**: Pre-warm instances only during known traffic spikes
- **CDN integration**: Cache static content at edge locations
- **Automatic scale-to-zero**: No charges during idle periods

**Estimated monthly cost** (1M requests/day, 80% during peak hours):
- Compute: ~$150
- Networking: ~$50
- Load Balancer: ~$20
- **Total: ~$220/month**

## 🔧 Configuration

### Scaling Configuration

Edit `terraform/modules/cloud-run/main.tf`:

```hcl
annotations = {
  "autoscaling.knative.dev/minScale" = "5"   # Minimum instances
  "autoscaling.knative.dev/maxScale" = "100" # Maximum instances
  "autoscaling.knative.dev/containerConcurrency" = "80"
}
```

### Regions

Edit `terraform/main.tf` to add/remove regions:

```hcl
module "cloud_run_europe" {
  source = "./modules/cloud-run"
  region = "europe-west1"
  # ...
}
```

### Scheduled Warm-Up

Configure warm-up times in `cloud-function/warm-up/main.py` and deploy with Cloud Scheduler.

## 📖 Documentation

- [Architecture Details](docs/architecture.md)
- [Deployment Guide](docs/deployment-guide.md)
- [Troubleshooting](docs/troubleshooting.md)

## 🧪 Testing

```bash
# Validate Terraform configuration
cd terraform
terraform validate

# Test the deployed service
curl https://YOUR_LOAD_BALANCER_IP/health

# Load test
cd ../scripts
./load-test.sh
```

## 🔄 CI/CD

This repository includes Cloud Build configuration for automated deployments:

```bash
# Trigger a build
gcloud builds submit --config=cloud-build/cloudbuild.yaml

# Set up automated builds on git push
gcloud builds triggers create github \
  --repo-name=gcp-cloud-run-multi-region \
  --repo-owner=yourusername \
  --branch-pattern="^main$" \
  --build-config=cloud-build/cloudbuild.yaml
```

## 🛡️ Security Best Practices

- ✅ Workload Identity enabled
- ✅ Least-privilege service accounts
- ✅ API Gateway for authentication
- ✅ Managed SSL certificates
- ✅ VPC Service Controls (optional)
- ✅ Binary Authorization (optional)

## 📈 Monitoring & Alerting

Access pre-configured dashboards:

```bash
# Get dashboard URL
terraform output monitoring_dashboard_url
```

Alerts are configured for:
- High request latency (>1s p95)
- Error rate >5%
- Instance count spikes
- Backend dependency failures

## 🧹 Cleanup

```bash
cd terraform
terraform destroy
```

## 🤝 Contributing

Contributions welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🆘 Support

- [GitHub Issues](https://github.com/yourusername/gcp-cloud-run-multi-region/issues)
- [GCP Cloud Run Documentation](https://cloud.google.com/run/docs)
- [Terraform GCP Provider](https://registry.terraform.io/providers/hashicorp/google/latest/docs)

## 🎯 Use Cases

This architecture is ideal for:

- 🚌 Public transport APIs with rush-hour traffic patterns
- 🛒 E-commerce platforms with regional traffic
- 📱 Mobile backends requiring global low latency
- 🌐 Multi-region web applications
- 📊 APIs with unpredictable, bursty traffic

## 🔗 Related Resources

- [GCP Architecture Center](https://cloud.google.com/architecture)
- [Cloud Run Best Practices](https://cloud.google.com/run/docs/best-practices)
- [Serverless NEG Concepts](https://cloud.google.com/load-balancing/docs/negs/serverless-neg-concepts)

---

**Built with ❤️ for production workloads on Google Cloud Platform**
```