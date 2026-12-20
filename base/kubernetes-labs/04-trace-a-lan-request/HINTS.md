# Lab 04 hints

<details>
<summary>Check where the request fails</summary>

Compare `dig`, the normal HTTP request, and the `--resolve` request. If Pi-hole gives the correct IP and Traefik returns an HTTP response in both cases, inspect how Traefik selects the backend.

</details>

<details>
<summary>Compare the Ingress and Service</summary>

Read the backend under `kubectl -n lab-ingress describe ingress lab-web`. Does the Service name and port on that line exist in the Ingress's namespace?

</details>

<details>
<summary>Confirm it with Traefik</summary>

Look for a message about creating the service in the Traefik controller logs. Compare the Service named in that message with the Service whose EndpointSlice you inspected.

</details>
