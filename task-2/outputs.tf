output "bucket_name" {
  description = "Nombre del bucket S3"
  value       = aws_s3_bucket.this.id
}

output "bucket_arn" {
  description = "ARN del bucket S3"
  value       = aws_s3_bucket.this.arn
}

output "bucket_region" {
  description = "Region donde se crea el bucket S3"
  value       = aws_s3_bucket.this.region
}

output "bucket_policy_enabled" {
  description = "Indica si la resource policy de restriccion por IP esta activa"
  value       = var.create_bucket_policy
}
