# cluster1-default kpt Package

Two application-level ConfigMaps found in namespace `default` on
`cluster1-control-plane`, exported on 2026-07-08. These were **not** covered
by the original 5 packages (which only captured NetworkAttachmentDefinitions
from `default`) — added after a live-vs-package comparison found them
missing.

## Package Contents

| File | Description |
|------|-------------|
| Kptfile | kpt package definition and function pipeline |
| setters.yaml | Configurable parameters (currently just `namespace`) |
| package-context.yaml | kpt package context |
| upf-configmaps-configmap-config-upf-configmap.yaml | `config-upf-configmap` (see below) |
| upf-configmaps-configmap-session-manager-configmap.yaml | `session-manager-configmap` (see below) |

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

## Notes

- No RBAC/CRD associated with this package — plain ConfigMaps only.

## Deploying elsewhere

```bash
kpt fn render pkg-cluster1-default/
kpt live apply pkg-cluster1-default/
kubectl get cm -n default
```

## History

- **2026-07-08**: split multi-document YAML files (originally bundled via
  `---`) into one file per object, and normalized CRLF to LF line endings —
  fixed the Nephio UI clone-blueprint wizard erroring with `expected a
  single document in the stream, but found more`.
- **2026-07-08**: removed `checkpoint-upf-test-pod-upf-test-pod` ConfigMap
  (a point-in-time snapshot of a checkpointed Pod's spec/annotations, tied
  to the specific `Checkpoint` CR instance that was also removed from
  `pkg-cluster1-migrate-system`) — this package now only contains reusable
  UPF/session-manager config, not instance-specific checkpoint metadata.
