# --- S3 BUCKET --- 
output "bucket_name" {
    value = aws_s3_bucket.lakehouse.bucket
}

output "bucket_arn" {
    value = aws_s3_bucket.lakehouse.arn
}

# --- RDS Postgres Instance ---
output "db_endpoint" {
    value = aws_db_instance.postgres.address
}

output "db_port" {
    value = aws_db_instance.postgres.port
}

output "db_name" {
    value = aws_db_instance.postgres.db_name
}

output "db_username" {
    value = aws_db_instance.postgres.username
}

output "db_password" {
    value = aws_db_instance.postgres.password
    sensitive = true
}