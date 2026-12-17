"""Short-lived, read-only AWS credentials for the sandbox.

Why not Novita Secrets? Secrets swap a placeholder for the real value in HTTPS
*headers*. AWS SigV4 never sends the secret key: boto3 uses it locally to sign
the request. So the key has to be inside the sandbox. The next best thing is a
key that is read-only and dies in 15 minutes.
"""
import json

import boto3

from . import config

TRUST_POLICY = {
    "Version": "2012-10-17",
    "Statement": [{"Effect": "Allow", "Principal": {"AWS": None}, "Action": "sts:AssumeRole"}],
}
# Metadata only: SecurityAudit + ViewOnlyAccess can list and describe, not read data.
MANAGED_POLICIES = [
    "arn:aws:iam::aws:policy/SecurityAudit",
    "arn:aws:iam::aws:policy/job-function/ViewOnlyAccess",
]
# Session policy: narrows the session to the audit services only. The effective
# permission is the intersection of this and the (already read-only) role.
READ_ONLY_SERVICES = ["s3", "ec2", "iam", "rds", "lambda", "cloudwatch", "logs",
                      "elasticloadbalancing", "cloudtrail", "kms", "ce", "pricing"]
SESSION_POLICY = {
    "Version": "2012-10-17",
    "Statement": [{
        "Effect": "Allow",
        "Action": [f"{svc}:{verb}*" for svc in READ_ONLY_SERVICES for verb in ("Describe", "Get", "List")],
        "Resource": "*",
    }],
}


def ensure_role() -> str:
    """Create the read-only audit role once. Returns its ARN."""
    iam = boto3.client("iam")
    try:
        return iam.get_role(RoleName=config.AUDIT_ROLE_NAME)["Role"]["Arn"]
    except iam.exceptions.NoSuchEntityException:
        pass
    me = boto3.client("sts").get_caller_identity()["Arn"]
    trust = json.loads(json.dumps(TRUST_POLICY))
    trust["Statement"][0]["Principal"]["AWS"] = me
    arn = iam.create_role(
        RoleName=config.AUDIT_ROLE_NAME,
        AssumeRolePolicyDocument=json.dumps(trust),
        Description="Read-only role assumed for agent code running in a Novita sandbox",
        MaxSessionDuration=3600,
        Tags=[{"Key": "purpose", "Value": "novita-sandbox-audit-demo"}],
    )["Role"]["Arn"]
    for p in MANAGED_POLICIES:
        iam.attach_role_policy(RoleName=config.AUDIT_ROLE_NAME, PolicyArn=p)
    return arn


def mint_session() -> dict:
    """15-minute credentials, returned as env vars for the sandbox."""
    arn = ensure_role()
    c = boto3.client("sts").assume_role(
        RoleArn=arn,
        RoleSessionName="novita-sandbox-agent",
        DurationSeconds=900,
        Policy=json.dumps(SESSION_POLICY),
    )["Credentials"]
    return {
        "AWS_ACCESS_KEY_ID": c["AccessKeyId"],
        "AWS_SECRET_ACCESS_KEY": c["SecretAccessKey"],
        "AWS_SESSION_TOKEN": c["SessionToken"],
        "AWS_DEFAULT_REGION": config.AWS_REGION,
        "AWS_CREDS_EXPIRE": c["Expiration"].isoformat(),
    }
