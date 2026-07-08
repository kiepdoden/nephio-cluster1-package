# cluster1-agent-system kpt Package

`agent-controller-manager` DaemonSet exported from `cluster1-control-plane`
(namespace `agent-system`) on 2026-07-08. Purpose was not independently
confirmed during export — the image is
`docker.io/kiemtcb/controller-migrate:agent`, the same `kiemtcb/controller-migrate`
image family as the `migrate-system` controller (see
[`pkg-cluster1-migrate-system`](../pkg-cluster1-migrate-system/README.md)),
so this is likely a node-local agent counterpart to that checkpoint/restore
controller (e.g. performing the actual per-node checkpoint/restore
operations that `migrate-controller-manager` orchestrates). It runs as a
DaemonSet (1/1 on the worker node `ip-192-168-20-21`), not a Deployment.

## Package Contents

| File | Description |
|------|-------------|
| Kptfile | kpt package definition and function pipeline |
| setters.yaml | Configurable parameters (currently just `namespace`) |
| package-context.yaml | kpt package context |
| namespace.yaml | Namespace `agent-system` |
| agent-controller-daemonset.yaml | DaemonSet `agent-controller-manager` |
| agent-controller-service.yaml | Service `agent-controller-manager-metrics-service` (metrics, :8443) |
| agent-controller-rbac-*.yaml | 7 separate files (1 resource each, split 2026-07-08 to avoid multi-document YAML): 2 ServiceAccounts, ClusterRoles (`agent-manager-role`, `agent-metrics-auth-role`, `agent-metrics-reader`), 2 ClusterRoleBindings |

## Notes

- No CRDs are owned by this component (it consumes the `migrate.ahihi.ahuhu`
  CRDs defined in `pkg-cluster1-migrate-system`, based on its RBAC).
- Runtime-only fields stripped as in other packages.

## Deploying elsewhere

```bash
kpt fn render pkg-cluster1-agent-system/
kpt live apply pkg-cluster1-agent-system/
kubectl get ds -n agent-system
```


## 2026-07-08: split multi-document YAML files

Files that originally bundled multiple Kubernetes objects in one file
(joined with `---`) were split into one file per object, and all files in
this package set were normalized from CRLF to LF line endings. This was
done after the Nephio UI's "clone external blueprint" wizard failed with
`expected a single document in the stream, but found more` when parsing a
multi-document RBAC file — some Nephio/Porch code paths expect one resource
per file.
