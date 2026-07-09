# cluster1-default kpt Package

One application-level ConfigMap found in namespace `default` on
`cluster1-control-plane`, exported on 2026-07-08. Not covered by the
original 5 packages (which only captured NetworkAttachmentDefinitions from
`default`) — added after a live-vs-package comparison found it missing.

## Package Contents

| File | Description |
|------|-------------|
| Kptfile | kpt package definition and function pipeline |
| setters.yaml | Configurable parameters: `namespace`, `session-manager-ip`, `session-manager-port` |
| package-context.yaml | kpt package context |
| session-manager-configmap.yaml | `session-manager-configmap` (see below) |

### `session-manager-configmap`
Points a session-manager component at a controller endpoint. IP/port are
**setter-driven** (`session-manager-ip`, `session-manager-port` in
`setters.yaml`, defaulting to `192.168.10.10:7000` — the `5g-control-plane`
host's internal IP, a *different* cluster than `cluster1-control-plane`) —
edit `setters.yaml` and run `kpt fn render` to point this at a different
controller endpoint instead of hand-editing the ConfigMap.

## Notes

- No RBAC/CRD associated with this package — a single ConfigMap only.
- `config-upf-configmap` was intentionally **removed** — no longer managed
  by Nephio/kpt for this deployment (see History below).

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
- **2026-07-09**: removed `config-upf-configmap` entirely — taken out of
  Nephio/kpt management, to be created/maintained manually instead.
  Reworked `session-manager-configmap` so its `ip`/`port` values come from
  `setters.yaml` (`session-manager-ip`, `session-manager-port`) via
  `${...}` placeholders substituted by the `apply-setters` function on
  `kpt fn render`, instead of being hardcoded in the ConfigMap.
