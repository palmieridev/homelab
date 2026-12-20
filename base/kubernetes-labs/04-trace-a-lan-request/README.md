# Lab 04 — Trace a LAN request

A LAN client resolves `k8s-lab04.home`, but its request to `/trace` stops working after an Ingress change. Trace the request from DNS to the Pod, identify the failing hop, and recover the route.

ExternalDNS watches the Ingress and publishes its hostname and load balancer address to Pi-hole. The client queries Pi-hole for the address. Its HTTP request then reaches Traefik via the MetalLB IP. Traefik matches the host and path and forwards to the lab Service's ClusterIP. Cilium routes that connection to the ready Pod.

## Establish a healthy route

Run from the repository root on the homelab LAN (`192.168.50.0/24`). Use a client with `kubectl`, `dig`, and `curl`. The lab creates resources in `lab-ingress` and uses the existing Traefik LoadBalancer and Pi-hole. Its Ingress permits clients from the LAN subnet.

```bash
lab=base/kubernetes-labs/04-trace-a-lan-request
host=k8s-lab04.home
dns_ip=192.168.50.235
kubectl config current-context
kubectl apply -k "$lab"
kubectl -n lab-ingress rollout status deployment/lab-web --timeout=120s
```

1. **Check the load balancer and Ingress.** Record the address of Traefik's Service and the node MetalLB is using to announce it on the LAN. Wait for the same address to appear in the Ingress's `ADDRESS` column.

   ```bash
   kubectl -n traefik-system get service traefik
   kubectl -n metallb-system get servicel2statuses.metallb.io \
     -l metallb.io/service-name=traefik,metallb.io/service-namespace=traefik-system \
     -o custom-columns='SERVICE:.status.serviceName,NODE:.status.node'
   kubectl -n lab-ingress get ingress lab-web -w
   ```

   Press Ctrl-C after the address appears. Save the Traefik Service address for the HTTP comparison.

   ```bash
   lb_ip=$(kubectl -n traefik-system get service traefik -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
   ```

2. **Compare DNS with HTTP routing.** Ask Pi-hole directly for the A record. ExternalDNS reconciles about once a minute. If the record is still missing after a couple of cycles, check the ExternalDNS logs for this Ingress.

   ```bash
   dig +short @"$dns_ip" "$host" A
   kubectl -n pihole-system logs -l app.kubernetes.io/instance=externaldns-pihole --since=5m
   ```

   The answer should match `$lb_ip`. Send one request using normal DNS and another using `--resolve`, which sends the request to the same IP while preserving the hostname Traefik matches.

   ```bash
   curl --noproxy '*' --max-time 5 -sSi "http://$host/trace"
   curl --noproxy '*' --max-time 5 -sSi --resolve "$host:80:$lb_ip" "http://$host/trace"
   ```

   Both should return HTTP 200 with body `lab04-ok`. If only the second succeeds, check the LAN client's DNS resolver and cache.

3. **Check the backend.** Record the Service port, the EndpointSlice port, and the ready Pod IP. Compare these with the Ingress's backend reference. Look for the `GET /trace` request in Traefik's access log.

   ```bash
   kubectl -n lab-ingress describe ingress lab-web
   kubectl -n lab-ingress describe service lab-web
   kubectl -n lab-ingress get endpointslices -l kubernetes.io/service-name=lab-web -o yaml
   kubectl -n lab-ingress get pods -o wide
   kubectl -n traefik-system logs deployment/traefik --since=5m | grep -E 'GET /trace|lab-ingress'
   ```

## Diagnose the incident

Apply the incident and repeat the DNS, HTTP, and backend checks. Give Traefik a few seconds to reconcile the change.

```bash
kubectl apply -k "$lab/incidents/a"
```

The A record should still resolve to the same IP. Both HTTP requests should now fail to return `lab04-ok`. To test the workload independently, forward a local port through the Service reference.

```bash
kubectl -n lab-ingress port-forward service/lab-web 18084:80
```

From a second terminal run `curl --noproxy '*' -fsS http://127.0.0.1:18084/trace`. Expect `lab04-ok`. This tunnel uses the Service selector and port mapping to reach a Pod directly. Stop it with Ctrl-C.

Find the first hop that differs from the healthy route. Record the evidence from the Ingress spec and Traefik logs, then repair the live lab Ingress with `kubectl -n lab-ingress edit ingress lab-web`. The repair passes when both LAN HTTP requests again return HTTP 200 and `lab04-ok`.

Use the [progressive hints](HINTS.md) if you get stuck. The [solution](solution/README.md) explains the failure and repair.

## Reset and clean up

Reapply the healthy baseline to overwrite the incident or any live edits. Repeat the normal and DNS-bypassing HTTP requests to check recovery.

```bash
kubectl apply -k "$lab"
```

When you finish, remove the lab namespace.

```bash
kubectl delete namespace lab-ingress --ignore-not-found
```

ExternalDNS uses `upsert-only`, so deleting the Ingress leaves the A record behind. In Pi-hole's **Local DNS Records**, remove the `k8s-lab04.home` entry. Query Pi-hole directly with `dig +short @"$dns_ip" "$host" A` and confirm it no longer returns the Traefik IP.
