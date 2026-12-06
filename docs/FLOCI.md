# Floci and Lambda

From the LAN, use `http://floci.home` for the emulated AWS API. SQS returns
queue URLs at `http://floci.home/<account>/<queue>`. Lambda Function URLs in
`us-east-1` are returned as `http://<id>.lambda-url.us-east-1.floci.home/`.
Both routes use Traefik's HTTP entrypoint and accept clients from
`192.168.50.0/24`. Configure LAN clients to use Pi-hole for DNS.

ExternalDNS publishes the API hostname. Pi-hole's dnsmasq configuration
resolves the generated Function URL hostnames to the Traefik MetalLB IP
`192.168.50.201`. Floci 2.5.0 derives the Function URL suffix from the API base
URL and serves the function on the same HTTP port. Another region needs a
matching Ingress wildcard and Pi-hole entry.

Pods can use `http://floci.floci.svc.cluster.local:4566` as their AWS endpoint
override. Returned URLs still advertise the LAN addresses. If an in-cluster
SQS client sends directly to the queue URL, use the Service origin with the
returned queue path. Floci starts Lambda pods in `floci-lambda` and supplies
them an internal endpoint for the AWS API. Only those pods can reach the
Lambda Runtime API on Floci's pod IP (TCP 12000–12499). Lambda pod egress is
limited to Floci and cluster DNS.

## Deploy and check

The upstream chart is pinned at 0.1.0 from the Floci 2.5.0 source commit, with
an explicit image digest for 2.5.0. Helm displays the chart's default app
version (2.4.0) in release metadata. The health endpoint reports the running
image version. The companion release creates the Lambda namespace before
Floci installs its namespace-scoped RBAC.

Select the homelab kube context before running Helmfile. These commands assume
Longhorn, MetalLB and ExternalDNS are already installed. The Floci sync includes the
shared Traefik release. Its Service preserves client IPs with
`externalTrafficPolicy: Local`, and its pod schedules on nodes eligible to
announce the MetalLB address. Ingress requires a ready Traefik pod on one
of those nodes. The Pi-hole change rolls its single DNS deployment.

```sh
helmfile -f helm/helmfile.yaml -l name=floci sync --include-transitive-needs --wait
helmfile -f helm/helmfile.yaml -l name=pihole sync --wait
helm test floci -n floci --logs --timeout 10m
dig +short @192.168.50.235 floci.home
dig +short @192.168.50.235 probe.lambda-url.us-east-1.floci.home
curl -fsS http://floci.home/_floci/health
```

Both DNS queries should return `192.168.50.201`. Floci stores emulated state
on a 2 GiB Longhorn PVC mounted at `/app/data`. When upgrading from memory
mode, recreate any resources you still need from their source definitions.
The first Lambda invocation may take longer while the node pulls the runtime image.

### Retain and reuse Floci data

Apply the current Helm values before uninstalling Floci or rolling it back to a
memory-only revision. The `helm.sh/resource-policy: keep` annotation tells Helm
to retain the `floci-data` claim when it removes the other release resources.
Keep the `floci` namespace and PVC. Deleting the PVC can delete the underlying
Longhorn volume because its reclaim policy is `Delete`.

To reinstall using the retained volume, confirm the claim is still bound with
`kubectl -n floci get pvc floci-data`. Add these keys under `persistence` in
`helm/values/floci.values.yaml`, then run the Floci sync command above.

```yaml
persistence:
  enabled: true
  existingClaim: floci-data
```

The chart mounts the existing claim at `/app/data` without creating a new one.

## Exercise the LAN endpoints

Run this in a fresh temporary directory from a Pi-hole client with AWS CLI v2,
curl and zip. The helper explicitly selects Floci with dummy credentials.

```sh
aws_floci() {
  AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_SESSION_TOKEN= AWS_PAGER= \
    aws --region us-east-1 --endpoint-url http://floci.home "$@"
}

suffix="$(date +%s)"
queue_url=$(aws_floci sqs create-queue --queue-name "floci-smoke-$suffix" \
  --query QueueUrl --output text)
curl -fsS "$queue_url" \
  --data 'Action=SendMessage&Version=2012-11-05&MessageBody=hello-floci'
aws_floci sqs receive-message --queue-url "$queue_url" \
  --query 'Messages[0].Body' --output text
aws_floci sqs delete-queue --queue-url "$queue_url"

cat > index.py <<'PY'
def handler(event, context):
    return {"statusCode": 200, "body": "hello-floci"}
PY
zip function.zip index.py
fn="floci-smoke-$suffix"
aws_floci lambda create-function --function-name "$fn" --runtime python3.12 \
  --handler index.handler --timeout 30 --zip-file fileb://function.zip \
  --role arn:aws:iam::000000000000:role/floci-smoke
aws_floci lambda wait function-active-v2 --function-name "$fn"
function_url=$(aws_floci lambda create-function-url-config --function-name "$fn" \
  --auth-type NONE --query FunctionUrl --output text)
curl -fsS --max-time 200 "$function_url"
kubectl -n floci-lambda get pods -l floci.io/service=lambda
aws_floci lambda delete-function --function-name "$fn"
```

The queue message and the Function URL response should both read
`hello-floci`. The chart's Helm tests additionally exercise the AWS API and
direct Lambda invocation through the ClusterIP Service.
