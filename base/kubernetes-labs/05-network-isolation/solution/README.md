# Lab 05 solution

| Test from the API Pod | Healthy | Incident A | Incident B |
| --- | --- | --- | --- |
| Resolve the database name | ClusterIP | Lookup fails | ClusterIP |
| Send a Redis PING to the ClusterIP | PONG | PONG | Connection times out |
| Request `/db` through the API | 200 | 503 | 503 |

## Incident A — DNS egress

The `api-dns` policy allows the API to contact Pods labeled `k8s-app: coredns` in `kube-system`. The actual CoreDNS Pods carry `k8s-app: kube-dns`. With no matching peer, the API cannot resolve the Service. Supplying the ClusterIP directly still works because the database policies allow that connection.

Run `kubectl -n lab-network edit networkpolicy api-dns`. Restore `k8s-app: kube-dns` under the egress peer's `podSelector.matchLabels`. Keep the namespace selector in the same peer and allow both UDP and TCP on port 53.

## Incident B — Database ingress

The `database-clients` policy permits the API and check Job to send TCP traffic to Redis on port 6379. The `database-ingress` policy now accepts only Pods labeled `app.kubernetes.io/name: lab-backend`. The API's label is `lab-api`. Cilium enforces both directions, so the API can resolve the name but cannot establish the TCP connection.

Run `kubectl -n lab-network edit networkpolicy database-ingress`. Restore `app.kubernetes.io/name: lab-api` under `spec.ingress[0].from[0].podSelector.matchLabels`. Keep the destination selector on `lab-db`. Allowing every source would restore the API and also let the check Job connect.

The EndpointSlice shows which Pods are ready to serve traffic. It does not evaluate whether a particular client may connect. After each repair, repeat [both client checks](../README.md#check-both-clients). The API must receive `PONG` while the other Pod times out.

To restore all four policies from disk, run `kubectl apply -k base/kubernetes-labs/05-network-isolation`.
