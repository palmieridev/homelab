# Lab 02 hints

<details>
<summary>Release A</summary>

1. Look at Events in `kubectl describe pod "$pod"`. Which operation is the kubelet retrying?
2. Read the earliest pull failure event. Check the exact image reference it tried to fetch.

</details>

<details>
<summary>Release B</summary>

1. Compare the image events with the error that follows. Did the kubelet reach container configuration?
2. Inspect the dependencies listed under Environment in `kubectl describe pod "$pod"`. List the lab's Secrets by name with `kubectl -n lab-startup get secrets`.

</details>

<details>
<summary>Release C</summary>

1. Watch the restart count. Once it increases, run `kubectl -n lab-startup logs "$pod" -c api --previous`.
2. Compare the file named in the error to the key mounted under `/app` by the Deployment's ConfigMap volume.

</details>
