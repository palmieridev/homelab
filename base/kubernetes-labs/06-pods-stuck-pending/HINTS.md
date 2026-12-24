# Lab 06 hints

## Concepts to look up

Use the keywords in each question to find the relevant section of the Kubernetes documentation.

| Question | Keywords | Kubernetes documentation |
| --- | --- | --- |
| Who chooses the node, and when? | `kube-scheduler`, filtering, scoring, binding | [Kubernetes Scheduler](https://kubernetes.io/docs/concepts/scheduling-eviction/kube-scheduler/) |
| Why can a Pod be Pending? | Pod phase, `PodScheduled`, conditions | [Pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) |
| Which CPU number determines whether a Pod fits? | requests, limits, allocatable, millicores | [How Pods with resource requests are scheduled](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/#how-pods-with-resource-requests-are-scheduled) |
| How does Kubernetes know a node's zone? | node labels, `topology.kubernetes.io/zone`, failure domains | [Running in multiple zones](https://kubernetes.io/docs/setup/best-practices/multiple-zones/) |
| Does a placement rule exclude a node or give it extra points? | node affinity, `required`, `preferred`, `In`, weight | [Node affinity](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/#node-affinity) |
| What can a toleration fix? | `NoSchedule`, taints, tolerations | [Taints and tolerations](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/) |

## Progressive hints

<details>
<summary>First check for either incident</summary>

Find the current Pod's `FailedScheduling` event. A Pod with no assigned node has no container logs yet. The scheduler's message explains which checks ruled out the nodes.

</details>

<details>
<summary>Incident A</summary>

1. Convert all CPU quantities to millicores. One CPU equals `1000m`.
2. Compare the request with each node's allocatable CPU. Subtract existing requests to estimate what remains. Can one node fit the whole Pod?
3. Compare the request and limit with your baseline notes. Kubernetes requires a request to be less than or equal to its corresponding limit.

</details>

<details>
<summary>Incident B — Read the label expression</summary>

Read `key`, `operator`, and `values` as a sentence. With `In`, the node must carry the specified key and its value must appear in the list for the expression to match. Use `kubectl get nodes -l 'topology.kubernetes.io/zone=rack-a'` to test that expression directly.

</details>

<details>
<summary>Incident B — Find the scheduling step</summary>

Compare the field **above** the label expression in the two releases. The prefix `required` makes the expression a filter. The prefix `preferred` lets matching nodes earn points. If the selector returns no nodes, which version still lets the scheduler choose a machine?

Read the API's field descriptions from your terminal with `kubectl explain pod.spec.affinity.nodeAffinity`.

</details>

<details>
<summary>Incident B — Interpret the rest of the event</summary>

If the event says preemption would not help, imagine removing every other workload from the node. Would that change its zone label? A toleration addresses a taint. Check whether the event mentions an untolerated taint.

</details>
