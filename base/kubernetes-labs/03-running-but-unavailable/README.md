# Lab 03 — Running but unavailable

An internal client can no longer reach the API after a change. In both incidents, the API process keeps running. Use the Service, EndpointSlice, and Pod status to find where traffic stops, then verify your repair from inside the cluster.

## Establish a healthy baseline

From the repository root, confirm that kubectl targets your homelab and deploy the isolated `lab-availability` namespace.

```bash
lab=base/kubernetes-labs/03-running-but-unavailable
kubectl config current-context
kubectl apply -k "$lab"
kubectl -n lab-availability rollout status deployment/lab-api --timeout=120s
kubectl -n lab-availability get pods
kubectl -n lab-availability get endpointslices -l kubernetes.io/service-name=lab-api -o yaml
```

Record the Pod IP, the endpoint's `ready` condition, and the port in the EndpointSlice. The Service has a ClusterIP, and the client Job uses that IP so it can run without DNS egress.

### Run the client check

Use these commands for the baseline, each incident, and each repair.

```bash
kubectl -n lab-availability delete job lab-check --ignore-not-found
kubectl apply -f "$lab/checks/job.yaml"
kubectl -n lab-availability get job lab-check -w
```

Press Ctrl-C after the Job reaches `Complete` or `Failed`, then read the result.

```bash
kubectl -n lab-availability logs job/lab-check
```

The baseline should complete and print `PASS`. If the check never starts, inspect the Job and its Pod events before proceeding.

## Diagnose each incident

1. Apply incident A. Re-run the client check once the EndpointSlice reflects the change. It should fail.

   ```bash
   kubectl apply -k "$lab/incidents/a"
   kubectl -n lab-availability get pods -o wide
   kubectl -n lab-availability get endpointslices -l kubernetes.io/service-name=lab-api -o yaml
   ```

2. Compare the failing state with your baseline. Find the selected Pod, the backend port, and whether the endpoint is ready. Replace `POD_NAME` with the current API Pod name.

   ```bash
   pod=POD_NAME
   kubectl -n lab-availability describe service lab-api
   kubectl -n lab-availability describe pod "$pod"
   kubectl -n lab-availability port-forward "pod/$pod" 18082:8080
   ```

   In another terminal, run `curl -fsS http://127.0.0.1:18082/`. Expect `lab-api`. This request goes directly to the Pod. Stop the port-forward with Ctrl-C before changing the Deployment.

3. Fix the relevant field in the live Service or Deployment with `kubectl edit`. Verify that the API Pod is ready, the EndpointSlice has a ready endpoint on the correct port, and a fresh client Job prints `PASS`. Record what the direct Pod request proved and what the in-cluster check proved.

4. Reapply the baseline before starting incident B.

   ```bash
   kubectl apply -k "$lab"
   kubectl -n lab-availability rollout status deployment/lab-api --timeout=120s
   kubectl apply -k "$lab/incidents/b"
   kubectl -n lab-availability get pods -w
   ```

   Wait until the original Pod is gone and the replacement shows `0/1 Running`, then press Ctrl-C. Repeat the client check, diagnosis, and repair. Compare the replacement Pod's restart count, probe events, and endpoint readiness. The Deployment uses `Recreate` so the old healthy Pod cannot mask this failure.

Use the [progressive hints](HINTS.md) if you get stuck. The [solution](solution/README.md) explains both fixes.

## Reset and clean up

Reapply the healthy baseline to reset the lab, then run the client check again.

```bash
kubectl apply -k "$lab"
kubectl -n lab-availability rollout status deployment/lab-api --timeout=120s
```

When you finish, delete the namespace and its lab resources.

```bash
kubectl delete namespace lab-availability --ignore-not-found
```
