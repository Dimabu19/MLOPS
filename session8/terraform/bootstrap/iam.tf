# A shared GitHub identity provider stays owned by the account administrator.
data "aws_iam_openid_connect_provider" "github" {
  count = var.github_oidc_subject == null ? 0 : 1
  url   = "https://token.actions.githubusercontent.com"
}
resource "aws_iam_role" "publisher" {
  count = var.github_oidc_subject == null ? 0 : 1
  name  = "${var.project}-github-publisher"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow", Action = "sts:AssumeRoleWithWebIdentity"
      Principal = { Federated = data.aws_iam_openid_connect_provider.github[0].arn }
      Condition = { StringEquals = {
        "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com"
        "token.actions.githubusercontent.com:sub" = var.github_oidc_subject
      } }
    }]
  })
}
resource "aws_iam_role_policy" "publish" {
  count = var.github_oidc_subject == null ? 0 : 1
  name  = "push-session-image"
  role  = aws_iam_role.publisher[0].id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["ecr:GetAuthorizationToken"], Resource = "*" },
      {
        Effect = "Allow", Resource = aws_ecr_repository.sms.arn
        Action = ["ecr:BatchCheckLayerAvailability", "ecr:BatchGetImage", "ecr:InitiateLayerUpload",
        "ecr:UploadLayerPart", "ecr:CompleteLayerUpload", "ecr:PutImage", "ecr:DescribeImages"]
      }
    ]
  })
}
