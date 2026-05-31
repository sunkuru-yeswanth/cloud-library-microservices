# ══════════════════════════════════════════════════════════════════════════════
# Terraform Configuration for AWS Deployment
# ══════════════════════════════════════════════════════════════════════════════
#
# This defines the AWS infrastructure needed for the project:
# - S3 Buckets
# - Lambda Functions  
# - IAM Roles & Policies
# - API Gateway (AWS)
#
# BEGINNER EXPLANATION:
#   Terraform = "Infrastructure as Code"
#   Instead of clicking buttons in AWS Console, you write code
#   that describes what infrastructure you want. Terraform creates it.
#
# COMMANDS:
#   terraform init    → Download providers
#   terraform plan    → Preview what will be created
#   terraform apply   → Create the infrastructure
#   terraform destroy → Delete everything
# ══════════════════════════════════════════════════════════════════════════════

terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# ── Variables ─────────────────────────────────────────────────────────────────

variable "aws_region" {
  description = "AWS region to deploy to"
  default     = "us-east-1"
}

variable "project_name" {
  description = "Project name prefix for all resources"
  default     = "cloud-library"
}

variable "environment" {
  description = "Environment (dev, staging, prod)"
  default     = "dev"
}

# ── S3 Buckets ────────────────────────────────────────────────────────────────

resource "aws_s3_bucket" "file_storage" {
  bucket = "${var.project_name}-file-storage-${var.environment}"

  tags = {
    Name        = "File Storage Bucket"
    Environment = var.environment
    Project     = var.project_name
  }
}

resource "aws_s3_bucket" "json_storage" {
  bucket = "${var.project_name}-json-storage-${var.environment}"

  tags = {
    Name        = "JSON Data Storage Bucket"
    Environment = var.environment
    Project     = var.project_name
  }
}

# Enable versioning on JSON bucket (keep history of changes)
resource "aws_s3_bucket_versioning" "json_versioning" {
  bucket = aws_s3_bucket.json_storage.id
  versioning_configuration {
    status = "Enabled"
  }
}

# ── IAM Roles ─────────────────────────────────────────────────────────────────

# IAM Role for Lambda functions
resource "aws_iam_role" "lambda_role" {
  name = "${var.project_name}-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Project = var.project_name
  }
}

# Policy: Allow Lambda to access S3
resource "aws_iam_role_policy" "lambda_s3_policy" {
  name = "${var.project_name}-lambda-s3-access"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject",
          "s3:ListBucket",
        ]
        Resource = [
          aws_s3_bucket.file_storage.arn,
          "${aws_s3_bucket.file_storage.arn}/*",
          aws_s3_bucket.json_storage.arn,
          "${aws_s3_bucket.json_storage.arn}/*",
        ]
      }
    ]
  })
}

# Policy: Allow Lambda to write logs
resource "aws_iam_role_policy_attachment" "lambda_logs" {
  role       = aws_iam_role.lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# ── Lambda Functions ──────────────────────────────────────────────────────────

resource "aws_lambda_function" "file_processor" {
  filename         = "../../aws_lambda/file_processor/deployment.zip"
  function_name    = "${var.project_name}-file-processor"
  role             = aws_iam_role.lambda_role.arn
  handler          = "handler.handler"
  runtime          = "python3.11"
  timeout          = 60
  memory_size      = 256
  source_code_hash = filebase64sha256("../../aws_lambda/file_processor/deployment.zip")

  environment {
    variables = {
      S3_JSON_BUCKET_NAME = aws_s3_bucket.json_storage.bucket
    }
  }

  tags = {
    Project     = var.project_name
    Environment = var.environment
  }
}

resource "aws_lambda_function" "data_transformer" {
  filename         = "../../aws_lambda/data_transformer/deployment.zip"
  function_name    = "${var.project_name}-data-transformer"
  role             = aws_iam_role.lambda_role.arn
  handler          = "handler.handler"
  runtime          = "python3.11"
  timeout          = 120
  memory_size      = 512
  source_code_hash = filebase64sha256("../../aws_lambda/data_transformer/deployment.zip")

  environment {
    variables = {
      S3_BUCKET_NAME      = aws_s3_bucket.file_storage.bucket
      S3_JSON_BUCKET_NAME = aws_s3_bucket.json_storage.bucket
    }
  }

  tags = {
    Project     = var.project_name
    Environment = var.environment
  }
}

# ── S3 Event → Lambda Trigger ────────────────────────────────────────────────

resource "aws_lambda_permission" "s3_invoke" {
  statement_id  = "AllowS3Invoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.file_processor.function_name
  principal     = "s3.amazonaws.com"
  source_arn    = aws_s3_bucket.file_storage.arn
}

resource "aws_s3_bucket_notification" "file_upload_trigger" {
  bucket = aws_s3_bucket.file_storage.id

  lambda_function {
    lambda_function_arn = aws_lambda_function.file_processor.arn
    events              = ["s3:ObjectCreated:*"]
    filter_prefix       = "uploads/"
  }

  depends_on = [aws_lambda_permission.s3_invoke]
}

# ── Outputs ───────────────────────────────────────────────────────────────────

output "file_bucket_name" {
  value = aws_s3_bucket.file_storage.bucket
}

output "json_bucket_name" {
  value = aws_s3_bucket.json_storage.bucket
}

output "file_processor_arn" {
  value = aws_lambda_function.file_processor.arn
}

output "data_transformer_arn" {
  value = aws_lambda_function.data_transformer.arn
}

output "lambda_role_arn" {
  value = aws_iam_role.lambda_role.arn
}
