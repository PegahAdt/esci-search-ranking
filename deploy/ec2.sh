#!/usr/bin/env bash
# One-command EC2 deployment and teardown.  NOT VERIFIED: written without AWS credentials.
#   BUDGET_EMAIL=you@example.com deploy/ec2.sh up ARTIFACT_DIR IMAGE_TAR
#   deploy/ec2.sh down
# Everything is tagged project=esci-search. The instance terminates itself after HOURS hours.
set -euo pipefail
REGION=${REGION:-ca-central-1} TYPE=${TYPE:-c7i.2xlarge} HOURS=${HOURS:-72}
NAME=esci-search KEY="$HOME/.ssh/esci-search.pem"
here=$(cd "$(dirname "$0")" && pwd)
aws() { command aws --region "$REGION" --output text "$@"; }
instances() {
  aws ec2 describe-instances --query 'Reservations[].Instances[].InstanceId' \
    --filters "Name=tag:project,Values=$NAME" 'Name=instance-state-name,Values=pending,running,stopping,stopped'
}

up() {
  local artifact=$1 image=$2 account ami group id ip site me
  : "${BUDGET_EMAIL:?set BUDGET_EMAIL for the billing alert}"
  local running; running=$(instances)  # on its own line, so a failed call stops the script
  [ -z "$running" ] || { echo "an instance already exists; run: $0 down"; exit 1; }
  account=$(aws sts get-caller-identity --query Account)
  # The billing alert comes before anything that costs money.
  command aws budgets create-budget --account-id "$account" \
    --budget "{\"BudgetName\":\"$NAME\",\"BudgetLimit\":{\"Amount\":\"50\",\"Unit\":\"USD\"},\"TimeUnit\":\"MONTHLY\",\"BudgetType\":\"COST\"}" \
    --notifications-with-subscribers "[{\"Notification\":{\"NotificationType\":\"ACTUAL\",\"ComparisonOperator\":\"GREATER_THAN\",\"Threshold\":50},\"Subscribers\":[{\"SubscriptionType\":\"EMAIL\",\"Address\":\"$BUDGET_EMAIL\"}]}]" \
    || command aws budgets describe-budget --account-id "$account" --budget-name "$NAME" >/dev/null
  ami=$(aws ssm get-parameter --name /aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id --query Parameter.Value)
  me=$(curl -fsS https://checkip.amazonaws.com)
  if [ ! -f "$KEY" ]; then (umask 077; aws ec2 create-key-pair --key-name $NAME --query KeyMaterial > "$KEY"); fi
  group=$(aws ec2 create-security-group --group-name $NAME --description "$NAME" --query GroupId \
    --tag-specifications "ResourceType=security-group,Tags=[{Key=project,Value=$NAME}]")
  for port in 80 443; do aws ec2 authorize-security-group-ingress --group-id "$group" --protocol tcp --port $port --cidr 0.0.0.0/0 >/dev/null; done
  aws ec2 authorize-security-group-ingress --group-id "$group" --protocol tcp --port 22 --cidr "$me/32" >/dev/null
  # No instance role: the machine has no AWS permissions at all.
  id=$(aws ec2 run-instances --image-id "$ami" --instance-type "$TYPE" --key-name $NAME --security-group-ids "$group" \
    --instance-initiated-shutdown-behavior terminate --metadata-options HttpTokens=required \
    --block-device-mappings 'DeviceName=/dev/sda1,Ebs={VolumeSize=30,VolumeType=gp3,Encrypted=true,DeleteOnTermination=true}' \
    --tag-specifications "ResourceType=instance,Tags=[{Key=project,Value=$NAME}]" "ResourceType=volume,Tags=[{Key=project,Value=$NAME}]" \
    --user-data "#!/bin/bash
# A timer that survives reboots: the deadline is fixed at first boot.
date -d '+$HOURS hours' +%s > /var/deadline
echo '* * * * * root [ \$(date +\%s) -ge \$(cat /var/deadline) ] && /sbin/shutdown -h now' > /etc/cron.d/deadline" --query 'Instances[0].InstanceId')
  aws ec2 wait instance-status-ok --instance-ids "$id"
  ip=$(aws ec2 describe-instances --instance-ids "$id" --query 'Reservations[0].Instances[0].PublicIpAddress')
  site="${ip//./-}.sslip.io"
  remote() { ssh -i "$KEY" -o StrictHostKeyChecking=accept-new "ubuntu@$ip" "$@"; }
  remote 'sudo apt-get update -qq && sudo apt-get install -y -qq docker.io docker-compose-v2 && mkdir -p artifact'
  tar -C "$artifact" -czhf - . | remote 'tar -xzf - -C artifact && chmod -R a+rX artifact'
  gzip -c "$image" | remote 'gunzip | sudo docker load'
  tar -C "$here" -cf - compose.yaml Caddyfile | remote 'tar -xf -'
  remote "echo SITE=$site > .env && sudo docker compose up -d"
  echo "https://$site/search?q=running+shoes"
}

down() {
  local ids; ids=$(instances)
  if [ -n "$ids" ]; then
    # shellcheck disable=SC2086
    aws ec2 terminate-instances --instance-ids $ids >/dev/null
    # shellcheck disable=SC2086
    aws ec2 wait instance-terminated --instance-ids $ids
  fi
  aws ec2 delete-security-group --group-name $NAME || true
  aws ec2 delete-key-pair --key-name $NAME || true
  echo "left over (should be empty): $(aws resourcegroupstaggingapi get-resources --tag-filters Key=project,Values=$NAME --query 'ResourceTagMappingList[].ResourceARN')"
}

case ${1:-} in up) up "${2:?artifact directory}" "${3:?image tar}";; down) down;; *) sed -n 2,6p "$0"; exit 1;; esac
