# cluster1-migrate-system kpt Package

Custom pod checkpoint/restore CRDs and their controller, exported from
`cluster1-control-plane` (namespace `migrate-system`) on 2026-07-08. This
component is not part of upstream Nephio `catalog`/`workload-catalog` — it is
a bespoke controller (image `kiemtcb/controller-migrate:checkpoint-restore-v1`,
built with kubebuilder/controller-gen v0.17.0) related to this project's
UPF live-migration work.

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
| migrate-controller-rbac-*.yaml | 13 separate files (1 resource each, split 2026-07-08 to avoid multi-document YAML — see History below): 2 ServiceAccounts, 9 ClusterRoles (admin/editor/viewer per CRD, manager, metrics), 2 ClusterRoleBindings |

This package only defines the CRDs and controller — it does not include any
`Checkpoint`/`Restore` custom resource instances (those are runtime data
created by users/other controllers, not part of the reusable blueprint).

## Notes

- Any `Checkpoint` CR you create later that references
  `spec.imageRepository.secret.name` will need that Secret (credentials for
  a checkpoint image repository, e.g. MinIO/OCI registry, similar in spirit
  to `catalog/nephio/optional/checkpoint-agent/`) created separately —
  not part of this package.
- Standard kustomize/kubebuilder scaffold labels
  (`app.kubernetes.io/managed-by: kustomize`, `app.kubernetes.io/name: migrate`)
  were kept as-is.

## Deploying elsewhere

```bash
kpt fn render pkg-cluster1-migrate-system/
kpt live apply pkg-cluster1-migrate-system/
kubectl get checkpoints,restores -A
```

## History

- **2026-07-08**: split multi-document YAML files (originally bundled via
  `---`) into one file per object, and normalized CRLF to LF line endings —
  fixed the Nephio UI clone-blueprint wizard erroring with `expected a
  single document in the stream, but found more`.
- **2026-07-08**: removed `checkpoint-restore-instances.yaml` (the one live
  `Checkpoint` CR `checkpoint-upf-test-pod` observed at export time) — this
  package now only contains the reusable CRD/controller definitions, not
  instance-specific runtime data.
