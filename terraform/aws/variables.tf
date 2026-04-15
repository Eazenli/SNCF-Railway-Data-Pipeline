variable "aws_region" {
    type = string
    default = "eu-west-1"
}

variable "bucket_name" {
    type = string 
}

variable "environment" {
    type = string
    default = "dev"
}

variable "my_ip_cidr" {
    type = string 
}

# Postgres DB variables
variable "db_name" {
    type = string
}
variable "db_username" {
    type = string
}
variable "db_password" {
    type = string
    sensitive = true
}