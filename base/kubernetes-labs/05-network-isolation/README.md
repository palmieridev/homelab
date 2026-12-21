# Lab 05 — Network isolation

Two policy changes cause the same outage. The API and Redis Pods stay ready, but the API returns HTTP 503 when it tries to reach Redis. Find which connection each change blocked. Restore access for the API while keeping a second client out.

This lab uses the cluster's CoreDNS Pods and Cilium. The database is an in-memory Redis instance with no credentials or persistent data. Only the API should be able to reach it over the Pod network.

## Establish the baseline

Run from the repository root in terminal 1. Keep this shell open for the incident and reset commands.

```bash
lab=base/kubernetes-labs/05-network-isolation
kubectl config current-context
kubectl apply -k "$lab"
kubectl -n lab-network rollout status deployment/lab-db --timeout=120s
kubectl -n lab-network rollout status deployment/lab-api --timeout=120s
kubectl -n lab-network get pods --show-labels
kubectl -n lab-network get networkpolicies
```

In terminal 2, leave this tunnel running through both incidents.

```bash
kubectl -n lab-network port-forward deployment/lab-api 18085:8080
```

### Check both clients

In terminal 1, check the API process and then ask it to send Redis a fresh `PING` by Service name.

```bash
curl -sSi --max-time 20 http://127.0.0.1:18085/healthz
curl -sSi --max-time 20 http://127.0.0.1:18085/db
```

Expect HTTP 200 with `ok` and `PONG`, respectively. The tunnel reaches the API directly. The API still uses the Pod network to reach Redis.

Now test the same database from a different Pod. The Job uses the Service IP so a DNS problem cannot explain its result.

```bash
kubectl -n lab-network delete job lab-check --ignore-not-found
kubectl apply -f "$lab/checks/job.yaml"
kubectl -n lab-network wait --for=condition=complete job/lab-check --timeout=90s
kubectl -n lab-network logs job/lab-check
```

Expect `PASS` because this client's connection times out. A successful connection prints `FAIL`. Only count a timeout as evidence of isolation when the API can reach Redis at the same time.

## Incident A

```bash
kubectl apply -k "$lab/incidents/a"
```

Give Cilium a few seconds to enforce the change. Repeat the two HTTP requests. Expect `/healthz` to succeed and `/db` to return HTTP 503. Allow time for DNS retries.

### Trace the failing connection

1. Confirm the database still has a ready endpoint and inspect the latest API error.

   ```bash
   kubectl -n lab-network get endpointslices -l kubernetes.io/service-name=lab-db -o wide
   kubectl -n lab-network exec deployment/lab-db -- redis-cli ping
   kubectl -n lab-network logs deployment/lab-api --since=2m | grep 'Database check failed'
   ```

2. Run these two tests separately from the API Pod. The first asks its resolver for the Service address. The second uses the same Redis client as the API with the numeric ClusterIP supplied by kubectl.

   ```bash
   kubectl -n lab-network exec deployment/lab-api -- python -c \
     'import socket; print(socket.gethostbyname("lab-db.lab-network.svc.cluster.local."))'
   db_ip=$(kubectl -n lab-network get service lab-db -o jsonpath='{.spec.clusterIP}')
   kubectl -n lab-network exec deployment/lab-api -- python -B -c \
     'import sys; sys.path.insert(0, "/app"); from server import ping_database; ping_database(sys.argv[1]); print("PONG")' "$db_ip"
   ```

3. Record which test failed. Identify the source Pod, destination Pod, protocol, and port for that connection. Compare their labels with the policies.

   ```bash
   kubectl -n kube-system get pods -l k8s-app=kube-dns --show-labels
   kubectl -n lab-network get pods --show-labels
   kubectl -n lab-network describe networkpolicy
   ```

4. Repair the smallest possible part of the live policy using `kubectl -n lab-network edit networkpolicy NAME`. Keep the default deny policy and the restrictions on other clients. Repeat [both client checks](#check-both-clients) to verify recovery.

## Incident B

Restore the baseline and check that `/db` returns `PONG` before applying the second change.

```bash
kubectl apply -k "$lab"
curl -fsS --max-time 20 http://127.0.0.1:18085/db
```

```bash
kubectl apply -k "$lab/incidents/b"
```

Repeat the HTTP requests and [trace the connection](#trace-the-failing-connection). Which test changed from incident A? Explain why a healthy EndpointSlice alone cannot establish connectivity. Repair the policy and verify both clients again.

See the [hints](HINTS.md) for help or the [solution](solution/README.md) for the expected evidence and fixes.

## Reset and clean up

Reapply `kubectl apply -k "$lab"` to reset either incident. Each overlay updates an existing policy, so the baseline restores the original rules. Stop the port-forward with Ctrl-C and remove all lab resources when finished.

```bash
kubectl delete namespace lab-network --ignore-not-found
```
