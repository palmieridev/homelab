# Lab 04 solution

The Ingress refers to `lab-web-v2`. The namespace contains `lab-web`, which still has a ready endpoint on port `8080`. Traefik logs `Cannot create service` with `service not found`. It skips the broken route, so the request typically receives Traefik's HTTP 404.

ExternalDNS can continue to publish the same A record because the Ingress hostname and load balancer status are unchanged. `curl --resolve` sends the original hostname to the same IP and reproduces the failure, ruling out DNS. The successful port-forward confirms that a Pod selected by the Service can still serve `/trace`.

Edit `ingress/lab-web` in `lab-ingress` and set `spec.rules[0].http.paths[0].backend.service.name` to `lab-web`. Keep backend port `80`, the Service's client-facing port. The Service maps it to the Pod's named `http` port, `8080`.

To restore the same configuration from disk and verify the request against the Traefik IP, run the following from the repository root.

```bash
kubectl apply -k base/kubernetes-labs/04-trace-a-lan-request
lb_ip=$(kubectl -n traefik-system get service traefik -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
curl --noproxy '*' --max-time 5 -fsSi --resolve "k8s-lab04.home:80:$lb_ip" http://k8s-lab04.home/trace
```

Expect HTTP 200 and `lab04-ok`. Repeat the request without `--resolve` to confirm the complete path from DNS to the Pod.
