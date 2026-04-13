provider "aws" {
    region = var.aws_region
}

# create s3 bucket
resource "aws_s3_bucket" "lakehouse" {
    bucket = var.bucket_name

    tags = {
        Project = "sncf-data-pipeline"
        Env = var.environment
        Layer = "bronze-silver-gold"
    }
}