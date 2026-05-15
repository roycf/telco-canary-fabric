# Example naming patterns for cloud-layer canaries.
# DO NOT attach these resources to real 5G network functions.

variable "tenant_id" {
  description = "Enterprise customer ID"
  type        = string
  default     = "ent-plant-012"
}

variable "region" {
  type    = string
  default = "eu-west-2"
}

# Fake S3 bucket — attractive name, empty, access logged to SIEM
resource "aws_s3_bucket" "canary_subscriber_export" {
  bucket = "canary-${var.tenant_id}-subscriber-db-export-${var.region}"

  tags = {
    Purpose     = "canary-decoy"
    Tenant      = var.tenant_id
    CanaryType  = "fake-storage-bucket"
    DoNotUse    = "legitimate-5g-nfs-must-never-access"
  }
}

resource "aws_s3_bucket_public_access_block" "canary_subscriber_export" {
  bucket                  = aws_s3_bucket.canary_subscriber_export.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Fake IAM role — never attached to production workloads
resource "aws_iam_role" "canary_platform_admin" {
  name = "canary-${var.tenant_id}-platform-root-admin"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Deny"
      Principal = { AWS = "*" }
      Action    = "sts:AssumeRole"
    }]
  })

  tags = {
    Purpose    = "canary-decoy"
    Tenant     = var.tenant_id
    CanaryType = "fake-iam-role"
  }
}

output "canary_bucket_name" {
  value       = aws_s3_bucket.canary_subscriber_export.id
  description = "Reference only — for deception registry, not production use"
}

output "canary_role_arn" {
  value = aws_iam_role.canary_platform_admin.arn
}
