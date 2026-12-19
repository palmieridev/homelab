# Lab 03 hints

<details>
<summary>Incident A</summary>

1. Compare the EndpointSlice with the healthy baseline. Check both the endpoint's readiness and the port listed under `ports`.
2. In `kubectl describe service lab-api`, locate the client-facing port and the target port. Which one should match the API's listener?

</details>

<details>
<summary>Incident B</summary>

1. Check the replacement Pod's `Ready` condition and its events. Look for a probe failure and compare the restart count over time.
2. Compare the liveness and readiness paths in the Pod spec. With the direct port-forward running, use `curl -i` to request each path and compare the HTTP status codes.

</details>
