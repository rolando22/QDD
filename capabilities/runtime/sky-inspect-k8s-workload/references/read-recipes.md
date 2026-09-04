# Read-only Kubernetes inspection recipes

Use only for an explicit non-PROD context and namespace resolved from current
runtime/workspace configuration. Never hardcode a cluster context, namespace,
deployment, label selector, or personal kubeconfig path.

Verify access before a correlated QA/Stage case:

```bash
kubectl --context <context> -n <namespace> auth can-i get pods
kubectl --context <context> -n <namespace> get deployment/<deployment>
```

```bash
kubectl get pods -n <namespace> --context <context>
kubectl get deployment <deployment> -n <namespace> --context <context> -o yaml
kubectl describe pod <pod> -n <namespace> --context <context>
kubectl logs -n <namespace> deployment/<deployment> --context <context> --since=<window> --tail=<limit>
kubectl logs -n <namespace> <pod> -c <container> --previous --context <context> --tail=<limit>
```

Start with the incident window and a conservative line limit. Save temporary material outside the
repository when local filtering is required.

For a case-correlated read, accept the UTC start time and stable correlator from
`sky-verify-change`/`sky-run-tests`, then read only the matching window:

```bash
kubectl --context <context> -n <namespace> logs deployment/<deployment> \
  --since-time=<UTC-start> --all-pods=true
```

When multi-pod logs are required, resolve the live selector from the deployment
instead of assuming `app=<name>`. Return the exact context, namespace,
deployment, candidate/environment, correlator, time window, and case-relevant
representative line with Local/QA/Stage data intact. Never scale, restart,
delete, or execute a mutating command.
