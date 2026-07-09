# cluster1-default kpt Package

One application-level ConfigMap found in namespace `default` on
`cluster1-control-plane`, exported on 2026-07-08. Not covered by the
original 5 packages (which only captured NetworkAttachmentDefinitions from
`default`) — added after a live-vs-package comparison found it missing.

## Package Contents

| File | Description |
|------|-------------|
| Kptfile | kpt package definition and function pipeline |
| setters.yaml | Configurable parameters: `namespace`, `session-manager-config` |
| package-context.yaml | kpt package context |
| session-manager-configmap.yaml | `session-manager-configmap` (see below) |

### `session-manager-configmap`
Points a session-manager component at a controller endpoint. The entire
`data.config.yaml` block (containing `controllerK8s.ip` and
`controllerK8s.port`) is driven by **one combined setter**,
`session-manager-config`, in `setters.yaml` — edit that one value (both
ip and port together) and run `kpt fn render` to update it, instead of
hand-editing the ConfigMap. Default value is `192.168.10.10:7000` — the
`5g-control-plane` host's internal IP, a *different* cluster than
`cluster1-control-plane`.

**Why one combined setter instead of separate `ip`/`port` setters:**
`ip` and `port` live inside one multi-line YAML block scalar
(`config.yaml: |`). kpt's `apply-setters` can only attach a `# kpt-set:`
marker to an entire field, not to individual lines inside a multi-line
block (comments there are just part of the string content, not real YAML
comments) — verified directly against the real
`ghcr.io/kptdev/krm-functions-catalog/apply-setters:v0.2` container.
Attempting a template with two separate `${...}` tokens inside one comment
also breaks — the literal `\n` in the comment text does not become a real
newline in the substituted value, corrupting the output. Using one setter
whose *value* is the full multi-line block (so real newlines come from
`setters.yaml`'s own YAML parsing, not from comment text) is what actually
works correctly.

## Notes

- No RBAC/CRD associated with this package — a single ConfigMap only.
- `config-upf-configmap` was intentionally **removed** — no longer managed
  by Nephio/kpt for this deployment; see
  `../manual-cluster1-config-upf-configmap/` for a manual-apply template.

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
  Nephio/kpt management, moved to `manual-cluster1-config-upf-configmap/`
  for manual apply. First attempt at setter-driven `session-manager-ip`/
  `session-manager-port` used bare `${...}` placeholders with **no**
  `# kpt-set:` comment — `apply-setters` silently did nothing (verified:
  it produced `no matches for input setter(s)`).
- **2026-07-10**: fixed the setter: replaced the two non-functional
  `${session-manager-ip}`/`${session-manager-port}` placeholders with a
  single working `# kpt-set: ${session-manager-config}` on the whole
  `config.yaml` field, backed by one `session-manager-config` setter
  (multi-line value) in `setters.yaml`. Verified end-to-end against the
  real `apply-setters:v0.2` container — substitution now correctly
  produces real newlines (previously it either did nothing, or corrupted
  the value with literal `\n` characters).
