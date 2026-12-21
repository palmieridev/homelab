# Lab 05 hints

<details>
<summary>How to read the policies</summary>

Start with `spec.podSelector` to see which Pods a policy governs. For each connection, check the source's egress and the destination's ingress. Policies add permissions together. An empty default-deny policy leaves room for more specific policies to grant access.

</details>

<details>
<summary>Incident A</summary>

If a numeric IP works, inspect how the API learns that IP. Check the labels on the DNS Pods in `kube-system`. The namespace and Pod selectors in one `to` entry must both match. A Deployment's name and its Pod labels can differ.

</details>

<details>
<summary>Incident B</summary>

If DNS succeeds, compare the API's permission to send TCP traffic with Redis's permission to receive it. Which Pod labels does the database's `from` selector require? Which labels does the API actually have?

</details>
