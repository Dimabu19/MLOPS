output "project" { value = var.project }
output "aws_region" { value = var.aws_region }
output "aws_account_id" { value = var.aws_account_id }
output "bucket_name" { value = aws_s3_bucket.artifacts.id }
output "repository_name" { value = aws_ecr_repository.sms.name }
output "repository_arn" { value = aws_ecr_repository.sms.arn }
output "repository_url" { value = aws_ecr_repository.sms.repository_url }
output "publisher_role_arn" { value = one(aws_iam_role.publisher[*].arn) }
