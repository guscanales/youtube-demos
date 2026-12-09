terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}
provider "aws" {
  region = "us-east-1"
}
# Documentation fixture only. Do not run terraform apply.
#trivy:ignore:AVD-AWS-0089 No logging sink in this non-deployed demo.
resource "aws_s3_bucket" "notes" {
  bucket = "trust-your-code-notes-example"
  # checkov:skip=CKV_AWS_144:Single-region ephemeral demo, no replication destination.
  # checkov:skip=CKV_AWS_145:SSE-S3 is intentional for this no-KMS demo; encryption is enabled below.
  # checkov:skip=CKV_AWS_18:No access-log destination is provisioned in this non-deployed fixture.
  # checkov:skip=CKV2_AWS_62:No event consumers in this non-deployed fixture.
}
resource "aws_s3_bucket_public_access_block" "notes" {
  bucket                  = aws_s3_bucket.notes.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
 #trivy:ignore:AVD-AWS-0132 SSE-S3 is intentional; no customer KMS key in demo.
resource "aws_s3_bucket_server_side_encryption_configuration" "notes" {
  bucket = aws_s3_bucket.notes.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}
resource "aws_s3_bucket_versioning" "notes" {
  bucket = aws_s3_bucket.notes.id
  versioning_configuration {
    status = "Enabled"
  }
}
resource "aws_s3_bucket_lifecycle_configuration" "notes" {
  bucket = aws_s3_bucket.notes.id
  rule {
    id     = "cleanup"
    status = "Enabled"
    filter {}
    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }
}
resource "aws_s3_bucket_policy" "notes" {
  bucket = aws_s3_bucket.notes.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid = "DenyInsecureTransport"
      Effect = "Deny"
      Principal = "*"
      Action = "s3:*"
      Resource = [aws_s3_bucket.notes.arn, "${aws_s3_bucket.notes.arn}/*"]
      Condition = { Bool = { "aws:SecureTransport" = "false" } }
    }]
  })
}
