variable "aws_region" {
  description = "AWS region where resources will be created"
  type        = string
  default     = "eu-south-1" # Milano
}

variable "project_name" {
  description = "Project name used for resource naming"
  type        = string
  default     = "climate-data-api-demo"
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "ssh_public_key_path" {
  description = "Path to SSH public key file (inside container)"
  type        = string
  default     = "/root/.ssh/climate-data-api-demo-key.pub"
}
