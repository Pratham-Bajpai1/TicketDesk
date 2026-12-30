terraform {
    required_version = ">= 1.5.0"

    required_providers {
        aws = {
            source = "hashicorp/aws"
            version = "~> 6.75"
        }

        random = {
            source  = "hashicorp/random"
            version = "~> 3.5"
        }
    }
}

provider "aws" {
    region = var.aws_region

    default_tags {
        tags = {
            Owner       = var.owner_initials
            CostCenter  = "training"
            Project      = var.project_name
            Environment  = var.environment
        }
    }
}