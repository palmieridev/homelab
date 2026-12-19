# Lab 03 solution

## Incident A — The Service forwards to the wrong port

The Service still accepts traffic on port `80` and selects the ready API Pod. Its `targetPort` is `8081`, so the EndpointSlice points to the Pod IP on `8081`. The API listens on `8080`, and the lab's NetworkPolicies allow client traffic to that port only.

Edit `service/lab-api` in `lab-availability` and set `spec.ports[0].targetPort` to `http`. Kubernetes resolves that name to the matching container port, `8080`. Verify the EndpointSlice shows `8080` and the client Job succeeds. The Service change needs no Pod replacement.

## Incident B — The readiness probe receives HTTP 404

The replacement Pod runs the API, so a direct request still works. The readiness probe requests `/status/ready`, which returns HTTP 404. The Pod shows `0/1 Running` and a readiness failure in its events. The Service still selects the Pod, and its EndpointSlice lists it with `ready: false`. Kubernetes excludes that endpoint from normal Service traffic.

The liveness probe continues to receive HTTP 200 from `/livez`, so the kubelet leaves the process running. Readiness controls whether the Pod receives Service traffic. Liveness failures can trigger a container restart.

Edit `deployment/lab-api` in `lab-availability` and restore the `api` container's `readinessProbe.httpGet.path` to `/readyz`. Wait for the replacement Pod to become ready and verify that the client Job succeeds.

## Restore either incident from disk

```bash
kubectl apply -k base/kubernetes-labs/03-running-but-unavailable
kubectl -n lab-availability rollout status deployment/lab-api --timeout=120s
kubectl -n lab-availability get endpointslices -l kubernetes.io/service-name=lab-api -o yaml
```

Confirm the endpoint is ready on port `8080` and repeat the [client check](../README.md#run-the-client-check).
