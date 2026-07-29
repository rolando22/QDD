# Read-only Kubernetes inspection recipes

```bash
kubectl get pods -n <namespace> --context <context>
kubectl get deployment <deployment> -n <namespace> --context <context> -o yaml
kubectl describe pod <pod> -n <namespace> --context <context>
kubectl logs -n <namespace> deployment/<deployment> --context <context> --since=<window> --tail=<limit>
kubectl logs -n <namespace> <pod> -c <container> --previous --context <context> --tail=<limit>
```

Start with the incident window and a conservative line limit. Save temporary material outside the
repository when local filtering is required.
