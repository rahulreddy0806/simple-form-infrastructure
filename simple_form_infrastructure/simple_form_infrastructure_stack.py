from aws_cdk import (
    Stack,
    RemovalPolicy,
    aws_s3 as s3,
    aws_cloudfront as cloudfront,
    aws_cloudfront_origins as origins,
    aws_lambda as lambda_,
    aws_apigateway as apigateway,
    aws_dynamodb as dynamodb,
)
from constructs import Construct

class SimpleFormInfrastructureStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, env_name: str = "staging", **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # DynamoDB Table
        table = dynamodb.Table(
            self, f"SimpleForm-{env_name}-Table",
            partition_key=dynamodb.Attribute(name="id", type=dynamodb.AttributeType.STRING),
            removal_policy=RemovalPolicy.DESTROY  # For dev/staging only
        )

        # Lambda Function (source from backend repo)
        # Note: The code for this lambda is expected to be in ../simple-form-backend/src
        backend_lambda = lambda_.Function(
            self, f"SimpleForm-{env_name}-Lambda",
            runtime=lambda_.Runtime.PYTHON_3_9,
            handler="index.handler",
            code=lambda_.Code.from_asset("../simple-form-backend/src"),
            environment={
                "TABLE_NAME": table.table_name,
                "ENVIRONMENT": env_name
            },
        )
        table.grant_read_write_data(backend_lambda)

        # API Gateway (basic REST proxy)
        api = apigateway.RestApi(self, f"SimpleForm-{env_name}-API", rest_api_name=f"simple-form-{env_name}-api")
        integration = apigateway.LambdaIntegration(backend_lambda, proxy=True)
        api.root.add_method("POST", integration)

        # S3 bucket for frontend (block public access; serve through CloudFront)
        website_bucket = s3.Bucket(
            self, f"SimpleForm-{env_name}-frontend-bucket",
            website_index_document="index.html",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True,  # for dev only; be careful in prod
        )

        # CloudFront distribution with S3 origin
        distribution = cloudfront.Distribution(
            self, f"SimpleForm-{env_name}-distribution",
            default_behavior=cloudfront.BehaviorOptions(
                origin=origins.S3Origin(website_bucket),
                viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS
            ),
            default_root_object="index.html"
        )

        # Optionally export outputs (API URL, CloudFront domain, bucket name)
        self.api_url = api.url  # accessible in the stack/app for outputs
        self.cloudfront_domain = distribution.domain_name