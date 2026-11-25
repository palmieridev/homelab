# Lab 02 solution

## Release A — Image unavailable

The image tag `3.13.7-alpine3.22-lab-nonexistent` does not exist. The Pod's events show the registry failing to find the manifest. The container typically moves from `ErrImagePull` to `ImagePullBackOff` as the kubelet backs off between attempts. The application has no logs because the image never became available to start it.

Set the `api` container's `image` to `python:3.13.7-alpine3.22`.

## Release B — Required Secret reference is wrong

The image is available, but `LAB_PROFILE` references the absent Secret `lab-startup-settings`. The Pod shows `CreateContainerConfigError`, and its events identify the missing Secret. The kubelet cannot assemble the environment, so the process has yet to run.

Set `env[name=LAB_PROFILE].valueFrom.secretKeyRef.name` to `lab-startup-config`. Keep the key `profile`. The baseline provides this Secret with a synthetic training value.

## Release C — Startup command points to the wrong script

Python starts and exits with code 2 because `/app/serve.py` does not exist. Check the last terminated state in `kubectl describe pod "$pod"` and Python's error in `kubectl logs "$pod" -c api --previous -n lab-startup`. Repeated exits lead to `CrashLoopBackOff`.

Set the `api` container's `command` to `[python, -u, -B, /app/server.py]`. The ConfigMap mounts the script at that path.

## Verify recovery

The original baseline is also the declarative repair for all three incidents.

```bash
kubectl apply -k base/kubernetes-labs/02-container-startup
kubectl -n lab-startup rollout status deployment/lab-api --timeout=120s
kubectl -n lab-startup get pods
kubectl -n lab-startup port-forward deployment/lab-api 18081:8080
```

From a second terminal, run `curl -fsS http://127.0.0.1:18081/healthz` and confirm it returns `ok`. Stop the port-forward with Ctrl-C.

The `STATUS` column in `kubectl get pods` is a display summary. Use the container's current and last state in `kubectl describe pod` to tell whether the kubelet failed to pull the image, failed to configure the container, or started a process that then exited.
