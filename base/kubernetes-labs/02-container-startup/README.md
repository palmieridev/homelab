# Lab 02 — The application won't start

Three releases of a small API fail before the Pod becomes ready. Diagnose and repair each release using Pod status, events, and container logs. Record where startup stopped and which evidence led you to the cause.

## Establish a healthy baseline

Run these commands from the repository root. Confirm that the current context is your homelab. The exercise uses the disposable `lab-startup` namespace and requires access to pull the Python image from Docker Hub. The Deployment uses one replica and the `Recreate` strategy, so each trial replaces the healthy Pod.

```bash
lab=base/kubernetes-labs/02-container-startup
kubectl config current-context
kubectl apply -k "$lab"
kubectl -n lab-startup rollout status deployment/lab-api --timeout=120s
kubectl -n lab-startup get pods
```

You should see one Pod with `1/1` ready and zero restarts. Check the API through a local port-forward.

```bash
kubectl -n lab-startup port-forward deployment/lab-api 18081:8080
```

In a second terminal, run `curl -fsS http://127.0.0.1:18081/healthz`. Expect `ok`. Stop the port-forward with Ctrl-C before starting a trial. Each new release changes the Pod that the port-forward targets.

## Diagnose and repair each release

1. Apply release A and watch the Pods. Press Ctrl-C after the old Pod is gone and the replacement shows the failure. The status can change during retries.

   ```bash
   kubectl apply -k "$lab/incidents/a"
   kubectl -n lab-startup get pods -w
   ```

2. Inspect the replacement Pod. Replace `POD_NAME` with its full name. Use `--previous` when a prior container instance has exited.

   ```bash
   pod=POD_NAME
   kubectl -n lab-startup describe pod "$pod"
   kubectl -n lab-startup logs "$pod" -c api
   kubectl -n lab-startup logs "$pod" -c api --previous
   ```

   For each release, capture the container's waiting reason, restart count, and the event or log line that explains the failure. If logs are unavailable, use the events to determine how far startup progressed.

3. Fix the relevant field in the live Deployment. This keeps the exercise files reusable.

   ```bash
   kubectl -n lab-startup edit deployment lab-api
   kubectl -n lab-startup rollout status deployment/lab-api --timeout=120s
   kubectl -n lab-startup get pods
   ```

   Repeat the port-forward and HTTP check from the baseline. A repair passes when the rollout completes, the replacement Pod is ready, and `/healthz` returns `ok`.

4. Reset to the healthy baseline before moving on. Then repeat steps 1–3 with `"$lab/incidents/b"`, and again with `"$lab/incidents/c"`.

Use the [progressive hints](HINTS.md) if you get stuck. The [solution](solution/README.md) includes all three causes and fixes.

## Reset and clean up

Reapply the baseline to recover from any trial or live edit.

```bash
kubectl apply -k "$lab"
kubectl -n lab-startup rollout status deployment/lab-api --timeout=120s
```

To replay a release, apply its overlay after the baseline is healthy. When you finish practicing, delete the namespace and its lab resources.

```bash
kubectl delete namespace lab-startup --ignore-not-found
```
