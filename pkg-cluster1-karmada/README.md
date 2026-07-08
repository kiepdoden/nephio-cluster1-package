# cluster1-karmada kpt Package

Namespace `karmada-cluster` exported from `cluster1-control-plane` on
2026-07-08. Its presence indicates this cluster is registered as a **member
cluster of a Karmada fleet** (pull-mode registration convention: the member
cluster gets a dedicated namespace holding a ServiceAccount token Karmada
uses to talk back to this cluster's API server).

## Package Contents

| File | Description |
|------|-------------|
| Kptfile | kpt package definition and function pipeline |
| setters.yaml | Configurable parameters (currently just `namespace`) |
| package-context.yaml | kpt package context |
| namespace.yaml | Namespace `karmada-cluster` |

## Notes

- The namespace contained **only** two `kubernetes.io/service-account-token`
  Secrets (`karmada-cluster1`, `karmada-impersonator`) and the standard
  auto-injected `kube-root-ca.crt` ConfigMap — neither was exported (Secret
  contents excluded per policy; `kube-root-ca.crt` is boilerplate CA-cert
  data present in every namespace, not meaningful package content).
- Re-registering this cluster as a Karmada member on a different Karmada
  control plane is **not** achieved by reapplying this namespace — it
  requires re-running Karmada's member-cluster registration flow
  (`karmadactl join` / equivalent), which will recreate the SA and tokens.
  This package is captured for inventory/documentation purposes only.

## Deploying elsewhere

```bash
kpt fn render pkg-cluster1-karmada/
kpt live apply pkg-cluster1-karmada/
```
