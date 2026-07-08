# cluster1-migrate-system kpt Package

Custom pod checkpoint/restore CRDs and their controller, exported from
`cluster1-control-plane` (namespace `migrate-system`) on 2026-07-08. This
component is not part of upstream Nephio `catalog`/`workload-catalog` — it is
a bespoke controller (image `kiemtcb/controller-migrate:checkpoint-restore-v1`,
built with kubebuilder/controller-gen v0.17.0) related to this project's
UPF live-migration work (see `checkpoint-restore-instances.yaml` below).

## Package Contents

| File | Description |
|------|-------------|
| Kptfile | kpt package definition and function pipeline |
| setters.yaml | Configurable parameters (currently just `namespace`) |
| package-context.yaml | kpt package context |
| namespace.yaml | Namespace `migrate-system` |
| crd-checkpoints.yaml | CRD `checkpoints.migrate.ahihi.ahuhu` (kind `Checkpoint`) |
| crd-restores.yaml | CRD `restores.migrate.ahihi.ahuhu` (kind `Restore`) |
| migrate-controller-deployment.yaml | Deployment `migrate-controller-manager` (1 replica) |
| migrate-controller-service.yaml | Service `migrate-controller-manager-metrics-service` (metrics, :8443) |
| migrate-controller-rbac-*.yaml | 13 separate files (1 resource each, split 2026-07-08 to avoid multi-document YAML — see note below): 2 ServiceAccounts, 9 ClusterRoles (admin/editor/viewer per CRD, manager, metrics), 2 ClusterRoleBindings |
| checkpoint-restore-instances.yaml | **Live data, not template** — the one `Checkpoint` CR that existed at export time (`checkpoint-upf-test-pod`, targets pod `upf-test-pod` in `default`, references Secret `secret-basic-auth` by name only — secret contents NOT exported). No `Restore` CRs existed. |

## Notes

- `Checkpoint.spec.imageRepository.secret.name` references a Secret
  (`secret-basic-auth`) that holds credentials for the checkpoint image
  repository (likely MinIO/OCI registry, similar in spirit to
  `catalog/nephio/optional/checkpoint-agent/`). That Secret was **not**
  exported — recreate it manually on the target cluster before restoring
  this CR.
- Standard kustomize/kubebuilder scaffold labels
  (`app.kubernetes.io/managed-by: kustomize`, `app.kubernetes.io/name: migrate`)
  were kept as-is.

## Deploying elsewhere

```bash
kpt fn render pkg-cluster1-migrate-system/
kpt live apply pkg-cluster1-migrate-system/
kubectl get checkpoints,restores -A
```


## 2026-07-08: split multi-document YAML files

Files that originally bundled multiple Kubernetes objects in one file
(joined with `---`) were split into one file per object, and all files in
this package set were normalized from CRLF to LF line endings. This was
done after the Nephio UI's "clone external blueprint" wizard failed with
`expected a single document in the stream, but found more` when parsing a
multi-document RBAC file — some Nephio/Porch code paths expect one resource
per file.
