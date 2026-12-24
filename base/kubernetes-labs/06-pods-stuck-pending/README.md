# Lab 06 — Pods stuck Pending

Two releases leave a web server with zero available replicas. Find out whether Kubernetes created a Pod, whether the scheduler assigned it a node, and which condition prevented placement. Repair each release by editing only the lab Deployment.

The workload needs very little CPU. It should be able to run on either homelab node. If a node in zone `rack-a` is available, prefer it.

## What the scheduler does

The Deployment controller manages a ReplicaSet, and the ReplicaSet creates a Pod. At that point Kubernetes has a description of the work, but the Pod still needs a machine. The control plane's `kube-scheduler` watches for unassigned Pods and chooses a node for each one.

1. **Filter.** Which nodes meet every requirement? The scheduler checks available resources, required labels, taints, and other constraints. If none qualify, the Pod stays unassigned. Look for `PodScheduled=False`, reason `Unschedulable`, and a `FailedScheduling` event. The scheduler retries as conditions change.
2. **Score.** Which eligible node is the best fit? The scheduler combines scores from several rules. A matching preference can improve a node's score. A node that failed filtering never reaches this step.
3. **Bind.** The scheduler records the chosen node through the Kubernetes API. Its name appears in the Pod's `spec.nodeName` and the `NODE` column. The kubelet on that node then works with the container runtime to start the containers.

Use the node assignment to narrow down a failure. A Pod can still be `Pending` after binding, for example while its image downloads. In both incidents here, look for the reason the scheduler couldn't bind the replacement Pod.

## Establish a healthy baseline

Run from the repository root. The lab uses a single replica in the disposable `lab-scheduling` namespace. Its `Recreate` strategy removes the old Pod before creating the replacement.

```bash
lab=base/kubernetes-labs/06-pods-stuck-pending
kubectl config current-context
kubectl apply -k "$lab"
kubectl -n lab-scheduling rollout status deployment/lab-web --timeout=120s
kubectl -n lab-scheduling get pods -o wide
kubectl -n lab-scheduling describe pod -l app.kubernetes.io/name=lab-web
```

Record the node, CPU request, CPU limit, and `PodScheduled` condition. Find the `Scheduled` event and identify which component assigned the Pod.

## Incident A

```bash
kubectl apply -k "$lab/incidents/a"
kubectl -n lab-scheduling get pods -o wide -w
```

Wait for the old Pod to disappear and the replacement to stay `Pending` with `NODE` set to `<none>`. Press Ctrl-C. A brief `Pending` phase during a healthy rollout is normal.

### Investigate

```bash
kubectl -n lab-scheduling get deployments,replicasets,pods
kubectl -n lab-scheduling describe pod -l app.kubernetes.io/name=lab-web
kubectl -n lab-scheduling get events --field-selector reason=FailedScheduling
kubectl -n lab-scheduling describe resourcequota lab-budget
```

Read the current Pod's `PodScheduled` condition and the scheduler's message. Match events to the current Pod name because events from earlier trials can persist. If there is no Pod, inspect the newest ReplicaSet's events for `FailedCreate` before investigating scheduling.

Compare the Pod template with the nodes the scheduler can choose from.

```bash
kubectl -n lab-scheduling get deployment lab-web -o yaml
kubectl get nodes -o custom-columns='NODE:.metadata.name,CAPACITY:.status.capacity.cpu,ALLOCATABLE:.status.allocatable.cpu,TAINTS:.spec.taints'
kubectl get nodes -L topology.kubernetes.io/zone
kubectl describe nodes
```

For each node, identify one reason it is eligible or ineligible. Use the **Allocated resources** section of `kubectl describe nodes` to see existing requests. If metrics are available, compare them with `kubectl top nodes`. Which numbers explain the scheduler's decision?

### Repair and verify

Edit the Deployment's Pod template. Keep the namespace quota and node configuration intact.

```bash
kubectl -n lab-scheduling edit deployment lab-web
kubectl -n lab-scheduling rollout status deployment/lab-web --timeout=120s
kubectl -n lab-scheduling get pods -o wide
kubectl -n lab-scheduling exec deployment/lab-web -- python -c \
  'from urllib.request import urlopen; print(urlopen("http://127.0.0.1:8080/healthz", timeout=3).read().decode())'
```

Expect a new Pod with a node assignment, `1/1` ready, and the response `lab06-ok`. Explain which change made the Pod eligible.

## Incident B

### What is a zone?

A zone groups nodes that could fail together, for example machines in a data center that share power. Kubernetes represents this information with a **node label**, a key and value attached to a Node object. A cloud provider often supplies the label. On bare metal, the cluster operator can define the topology. Kubernetes cannot infer the physical rack from a Talos hostname.

In this exercise, `topology.kubernetes.io/zone` is the standard label key and `rack-a` is an example value chosen for the lab. Inspect the nodes before applying the incident.

```bash
kubectl get nodes -L kubernetes.io/hostname,topology.kubernetes.io/zone
kubectl get nodes -l 'topology.kubernetes.io/zone=rack-a'
```

Uppercase `-L` displays labels as columns for all nodes. Lowercase `-l` filters the list to matching nodes. A blank zone column is normal on this homelab. Compare the two results and predict what happens if a Pod *prefers* a matching node. What if it *requires* one?

### Compare the two releases

Restore the baseline. Read the placement rule on the running Pod before applying the second release.

```bash
kubectl apply -k "$lab"
kubectl -n lab-scheduling rollout status deployment/lab-web --timeout=120s
kubectl -n lab-scheduling get pods -o wide
kubectl -n lab-scheduling get pods -l app.kubernetes.io/name=lab-web \
  -o jsonpath='{.items[0].spec.affinity.nodeAffinity}{"\n"}'
```

Now apply the incident.

```bash
kubectl apply -k "$lab/incidents/b"
kubectl -n lab-scheduling get pods -o wide -w
```

Press Ctrl-C when the replacement stays pending. Repeat the command that prints `nodeAffinity` and compare the first field name with the baseline. Read the scheduler's explanation for this Pod.

```bash
kubectl -n lab-scheduling get pods -l app.kubernetes.io/name=lab-web \
  -o jsonpath='{range .items[*].status.conditions[?(@.type=="PodScheduled")]}{.status}{" "}{.reason}{" "}{.message}{"\n"}{end}'
```

Did the zone rule affect filtering or scoring? How many nodes reached the scoring step? Follow the [repair and verification steps](#repair-and-verify) while preserving the workload's zone preference. Explain whether adding a toleration would change the outcome given the actual node labels and taints.

Open the [hints](HINTS.md) as needed. The [solution](solution/README.md) includes both repairs and a way to verify them from disk.

## Reset and clean up

Apply `kubectl apply -k "$lab"` to restore the baseline after either incident. To replay a trial, wait for the healthy rollout before applying its overlay again.

```bash
kubectl delete namespace lab-scheduling --ignore-not-found
```
