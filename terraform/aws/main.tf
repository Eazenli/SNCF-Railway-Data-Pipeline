provider "aws" {
    region = var.aws_region
}

# create S3 bucket
resource "aws_s3_bucket" "lakehouse" {
    bucket = var.bucket_name

    tags = {
        Project = "sncf-data-pipeline"
        Env = var.environment
        Layer = "bronze-silver-gold"
    }
}
# --- Configuration infra to create a RDS database --- 
# 1 - Existing default VPC 
data "aws_vpc" "default" {
    default = true
}
# 2 - Existing subnet
data "aws_subnets" "default_vpc_subnets" {
    filter {
        name = "vpc-id"
        values = [data.aws_vpc.default.id]
    }
}
# 3 - DB subnet group for RDS 
resource  "aws_db_subnet_group" "postgres" {
    name = "sncf-postgres-subnet-group"
    subnet_ids = data.aws_subnets.default_vpc_subnets.ids

    tags = {
        Name = "sncf-postgres-subnet-group"
        Project = "sncf-data-pipeline"
    }
}

# 4 - security group for Postgres 
resource "aws_security_group" "postgres" {
    name = "aws-postres-sncf-data-sg"
    description = "Allow PostgresSQL access"
    vpc_id = data.aws_vpc.default.id 

    ingress {
        description = "Allow Postgres"
        from_port = 5432
        to_port = 5432
        protocol = "tcp"
        cidr_blocks = [var.my_ip_cidr]
    }

    egress {
        from_port = 0
        to_port = 0
        protocol = "-1"
        cidr_blocks = ["0.0.0.0/0"]
    }

    tags = {
        Name    = "aws-postgres-sncf-data-sg"
        Project = "sncf-data-pipeline"
    }
}

# 5 - Create RDS PostgreSQL instance
resource "aws_db_instance" "postgres" {
    identifier = "sncf-data-pipeline-db"
    engine = "postgres"
    engine_version = "17.7"
    instance_class = "db.t3.micro"
    allocated_storage = 20

    db_name = var.db_name
    username = var.db_username
    password = var.db_password
    port = 5432

    db_subnet_group_name = aws_db_subnet_group.postgres.name
    vpc_security_group_ids = [aws_security_group.postgres.id]

    publicly_accessible = true
    skip_final_snapshot = true
    deletion_protection = false
    multi_az = false

    tags = {
        Name = "sncf-gold-db"
        Project = "sncf-data-pipeline"
    }
}