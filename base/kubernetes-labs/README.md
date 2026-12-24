# Kubernetes practice labs

Each scenario has its own instructions, optional hints, solution, and disposable resources.
Run commands from the repository root. These manifests are separate from the infrastructure Helmfile.

## Available labs

| Scenario | Focus | Instructions |
| --- | --- | --- |
| 01 | Healthy application, unreachable Service | [Start exercise](01-service-unreachable/README.md) |
| 02 | The application won't start | [Start exercise](02-container-startup/README.md) |
| 03 | Running but unavailable | [Start exercise](03-running-but-unavailable/README.md) |
| 04 | Trace a LAN request | [Start exercise](04-trace-a-lan-request/README.md) |
| 05 | Network isolation | [Start exercise](05-network-isolation/README.md) |
| 06 | Pods stuck Pending | [Start exercise](06-pods-stuck-pending/README.md) |

Start with the scenario README. Open hints when you need them. The solution contains spoilers.

## 12-scenario roadmap

The series began with the Service troubleshooting exercise we chose for Lab 01. This table preserves the original practice plan.

| Lab | Scenario | What you practice |
| --- | --- | --- |
| 1. Deploy from scratch | Deploy the application with configuration and credentials. Delete a Pod and watch recovery. | Pods, Deployments, reconciliation, ConfigMaps, Secrets |
| 2. The application won't start | Introduce a bad image tag, missing Secret, and invalid startup command, one at a time. | Events, container logs, `ImagePullBackOff`, `CrashLoopBackOff` |
| 3. Running but unavailable | Break a Service selector, target port, or readiness probe. | Services, EndpointSlices, readiness versus liveness |
| 4. Trace a LAN request | Expose the lab through Traefik and a dedicated lab hostname. Introduce an incorrect Ingress backend. | Pi-hole, MetalLB, Traefik, Services, Pods, ExternalDNS |
| 5. Network isolation | Restrict the database to the API, then accidentally block DNS or database traffic. | Cilium, NetworkPolicies, ingress and egress, DNS troubleshooting |
| 6. Pods stuck Pending | Set impossible CPU requests or conflicting placement rules. | Scheduling, requests versus limits, affinity, taints and tolerations |
| 7. Restarts under load | Give the API too little memory. In a separate trial, introduce a bad liveness probe. | Distinguishing OOM kills, application crashes, and probe failures |
| 8. Data survives failure | Write records to PostgreSQL on a Longhorn PVC, recreate the Pod, then restore a backup into a separate lab database. | StatefulSets, PVCs, volume attachment, recovery validation |
| 9. Ship a broken release | Roll out an unhealthy version while sending traffic, then recover. | Rolling updates, rollout history, availability, rollback |
| 10. Permission denied | Give a ServiceAccount insufficient permissions and fix its Role. | Authentication versus authorization, RBAC, `kubectl auth can-i` |
| 11. Investigate an incident | Inject an unknown failure and diagnose it using metrics and logs. | Prometheus, Grafana, Loki, evidence-based troubleshooting |
| 12. Package and reproduce | Turn the working application into a Helm chart with separate lab values. | Helm templating, Helmfile, configuration drift, reproducibility |
