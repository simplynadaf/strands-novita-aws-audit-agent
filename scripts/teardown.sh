#!/usr/bin/env bash
# Remove everything this project creates: running sandboxes, the sandbox template, the audit IAM role.
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; [ -f .env ] && . ./.env; set +a
ROLE=${AUDIT_ROLE_NAME:-novita-sandbox-audit-readonly}
TEMPLATE=${NOVITA_TEMPLATE:-aws-audit-py}

echo "1/3 killing sandboxes started by this project"
novita sandbox kill --all --metadata purpose=strands-aws-audit --yes || true

echo "2/3 deleting sandbox template $TEMPLATE"
novita template delete "$TEMPLATE" --yes || true

echo "3/3 deleting IAM role $ROLE"
for p in $(aws iam list-attached-role-policies --role-name "$ROLE" --query 'AttachedPolicies[].PolicyArn' --output text 2>/dev/null); do
  aws iam detach-role-policy --role-name "$ROLE" --policy-arn "$p"
done
aws iam delete-role --role-name "$ROLE" 2>/dev/null && echo "role deleted" || echo "role not found"
