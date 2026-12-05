# Session 8 references

## Included materials

- [AWS release architecture](architecture.svg). The release path connects versioned S3 artifacts, an ECR image identified by digest, a Fargate task behind an application load balancer, and CloudWatch metrics and logs.
- [SMS Spam Collection attribution](sms/README.md). The `sms/SMSSpamCollection` file is the training snapshot. The [Session 4 training source](training/session4_train.py) provides the split, training and validation functions. Both files match the corresponding checksums in the approved release manifests. The manifests record the source paths and code checksums from the original build.
- [Saved Evidently report](drift/monitoring_report.html). The original synthetic monitoring windows are bundled in `drift/data/` along with the code used to extract features and render the report.
- [Recorded lab results](../evidence/). Includes candidate metrics, MLflow runs, previous CI runs, local HTTP results, Docker builds and aggregate drift results.

## Further reading

- SMS Spam Collection, Tiago A. Almeida and José M. Gómez Hidalgo. [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/228/sms+spam+collection)
- Artifact and image identity. [S3 Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html), [Amazon ECR](https://docs.aws.amazon.com/AmazonECR/latest/userguide/what-is-ecr.html)
- Temporary credentials and scoped publication. [IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html), [GitHub Actions OIDC with AWS](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)
- Serving and operational metrics. [ECS with an application load balancer](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/alb.html), [Fargate networking](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/fargate-task-networking.html), [ALB CloudWatch metrics](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-cloudwatch-metrics.html)
- The cost of a deployed lab. [AWS Pricing Calculator](https://calculator.aws/)
