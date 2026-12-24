# Lab 06 solution

## Incident A — Insufficient CPU

The Pod requests `8` CPUs, or `8000m`. When this exercise was created, the two nodes had `3950m` and `7950m` allocatable. Even with no other workloads, neither could fit the Pod. A single Pod must fit on one node. The scheduler reports `Insufficient cpu`.

The namespace quota admits this request, so a Pod exists for the scheduler to evaluate. The scheduler accounts for resource requests already assigned to each node. `kubectl top` reports recent usage, which can be low even when most CPU is already requested.

Edit the `web` container in `deployment/lab-web` and restore `resources.requests.cpu` to `25m` and `resources.limits.cpu` to `200m`. The request determines CPU fit. The limit caps CPU use at runtime. The incident raised both so the request would pass admission.

## Incident B — Required node affinity

Both Talos nodes were `Ready` when this exercise was checked. Neither had a `topology.kubernetes.io/zone` label. The baseline and incident use the same expression, but the scheduler applies it at different stages.

| Release | Filtering | Scoring and binding |
| --- | --- | --- |
| Baseline | The zone preference lets both nodes through if they meet the other requirements. | Neither earns the zone bonus. Other scores can still decide the placement. |
| Incident B | The zone requirement excludes both nodes. | Zero candidates remain, so the scheduler cannot score or bind one. |

That explains a message like `0/2 nodes are available: 2 node(s) didn't match Pod's node affinity/selector`. Preemption can free resources by removing lower-priority Pods, but both nodes would still lack the label.

The two long field names share the suffix `IgnoredDuringExecution`. If a node's labels change after binding, this affinity rule alone will not evict the running Pod. The incident changes the Deployment template, so the controller creates a **new** Pod that must go through scheduling again.

Replace the entire `spec.template.spec.affinity.nodeAffinity` value with this preference. Remove the required rule when doing so.

```yaml
preferredDuringSchedulingIgnoredDuringExecution:
  - weight: 50
    preference:
      matchExpressions:
        - key: topology.kubernetes.io/zone
          operator: In
          values: [rack-a]
```

The weight of `50` contributes to the affinity score when a node matches. It represents points, not a percentage or a guarantee. A toleration lets a Pod tolerate a matching taint. It cannot satisfy a missing label or increase available CPU.

## Restore either release

```bash
kubectl apply -k base/kubernetes-labs/06-pods-stuck-pending
kubectl -n lab-scheduling rollout status deployment/lab-web --timeout=120s
kubectl -n lab-scheduling get pods -o wide
```

Repeat the [HTTP check](../README.md#repair-and-verify) and confirm the new Pod returns `lab06-ok`.
