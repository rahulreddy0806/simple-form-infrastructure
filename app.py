#!/usr/bin/env python3
import os
import aws_cdk as cdk
from simple_form_infrastructure.simple_form_infrastructure_stack import SimpleFormInfrastructureStack

app = cdk.App()

SimpleFormInfrastructureStack(app, "SimpleFormStaging", env_name="staging",
    env=cdk.Environment(account=os.getenv("CDK_DEFAULT_ACCOUNT"), region="us-west-2")
)

SimpleFormInfrastructureStack(app, "SimpleFormProd", env_name="prod",
    env=cdk.Environment(account=os.getenv("CDK_DEFAULT_ACCOUNT"), region="us-west-2")
)

app.synth()