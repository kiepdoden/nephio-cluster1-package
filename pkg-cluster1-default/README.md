# cluster1-default kpt Package

Three application-level ConfigMaps found in namespace `default` on
`cluster1-control-plane`, exported on 2026-07-08. These were **not** covered
by the original 5 packages (which only captured NetworkAttachmentDefinitions
from `default`) — added after a live-vs-package comparison found them
missing.

At export time, **no UPF Pod/Deployment was actually running** in `default`
— only these ConfigMaps, the `kubernetes` Service, and Secret
`secret-basic-auth` remained. This strongly suggests a UPF instance was
deployed, checkpointed, and torn down previously (consistent with the one
`Checkpoint` CR `checkpoint-upf-test-pod` captured in
[`pkg-cluster1-migrate-system`](../pkg-cluster1-migrate-system/README.md)).

## Package Contents

| File | Description |
|------|-------------|
| Kptfile | kpt package definition and function pipeline |
| setters.yaml | Configurable parameters (currently just `namespace`) |
| package-context.yaml | kpt package context |
| upf-configmaps-*.yaml | 3 separate files (1 ConfigMap each, split 2026-07-08 to avoid multi-document YAML — see below) |

### `config-upf-configmap`
UPF runtime config (PFCP + GTP-U): PFCP node address `192.168.51.115` (N4
interface), GTP-U forwarder `wmnsk/go-gtp`, N3 interface `192.168.41.76`,
DNN `internet` with UE pool `10.50.0.0/16`. IPs are specific to this
cluster's N3/N4 subnets (`pkg-cluster1-multus`) — must be updated for a
different cluster's addressing.

### `session-manager-configmap`
Points a session-manager component at a controller endpoint
`192.168.10.10:7000` — this is the `5g-control-plane` host's internal IP
(a *different* cluster than `cluster1-control-plane`), i.e. this
session-manager was configured to call back to a shared/central controller
outside this cluster. Confirm whether that controller endpoint is reachable
from wherever this package gets redeployed, or update the IP.

### `checkpoint-upf-test-pod-upf-test-pod`
A serialized snapshot of the last-known Pod spec/annotations for the
checkpointed `upf-test-pod` (base image
`docker.io/kiemtcb/upf-test:nextmn-test-not-debug`, checkpoint image
`docker.io/kiepdoden123/checkpoint-test:upf-test-pod`, checkpoint tar
filename, and its Multus network-status at checkpoint time). This is
metadata produced by the `migrate` controller, not something to hand-edit;
kept for reference/audit alongside the `Checkpoint` CR.

## Notes

- Not a "restore" mechanism by itself — restoring the actual UPF pod
  requires the referenced checkpoint image/tar (in the
  `docker.io/kiepdoden123/checkpoint-test` repo) plus the `Restore` CR
  workflow from `pkg-cluster1-migrate-system`; none of that data is
  duplicated here.
- No RBAC/CRD associated with this package — plain ConfigMaps only.

## Deploying elsewhere

```bash
kpt fn render pkg-cluster1-default/
kpt live apply pkg-cluster1-default/
kubectl get cm -n default
```


## 2026-07-08: split multi-document YAML files

Files that originally bundled multiple Kubernetes objects in one file
(joined with `---`) were split into one file per object, and all files in
this package set were normalized from CRLF to LF line endings. This was
done after the Nephio UI's "clone external blueprint" wizard failed with
`expected a single document in the stream, but found more` when parsing a
multi-document RBAC file — some Nephio/Porch code paths expect one resource
per file.
