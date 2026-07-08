# nephio-cluster1-package

Point-in-time export of the live Kubernetes cluster **`cluster1-control-plane`**,
captured on **2026-07-08** for the purpose of later redeploying its workloads
elsewhere via `kpt`. This is a **read-only export** — nothing on the source
cluster was modified (only `kubectl get` was used, no `apply`/`edit`/`delete`).

## Source cluster

| | |
|---|---|
| Access path | `local -> 3.147.195.93 (SSH jump, key 5g.pem) -> 192.168.20.20 (ubuntu, key 5g.pem)` |
| SSH config alias | `cluster1-control-plane` (added to `~/.ssh/config`, `ProxyJump 3.147.195.93`) |
| Nodes | `ip-192-168-20-20` (control-plane, 192.168.20.20), `ip-192-168-20-21` (worker, 192.168.20.21) — both AWS EC2, Ubuntu 22.04.5 LTS |
| Kubernetes | v1.34.7, kubeadm-based (not CAPI-managed on this cluster itself) |
| Container runtime | CRI-O 1.34.7 |
| CNI | Cilium v1.15.4 (tunnel routing mode) |
| Multi-network | Multus CNI (thick daemon) + 5G N3/N4/N6 NetworkAttachmentDefinitions |
| Storage | No StorageClass defined |

Full non-sensitive node/cluster metadata: [`cluster-info.yaml`](cluster-info.yaml).

## What was intentionally excluded

Per export policy, **no secrets or TLS material** are included anywhere in
this package set:

- No `admin.conf` / kubeconfig content (certificate-authority-data,
  client-certificate-data, client-key-data).
- No `Secret` objects or their `data`/`stringData` (checked across all
  namespaces touched by this export, including the two
  `kubernetes.io/service-account-token` secrets in `karmada-cluster`).
- The auto-injected `kube-root-ca.crt` ConfigMap (present in every namespace,
  contains only the cluster's public CA cert) was dropped as boilerplate.

Everything else observed on the cluster — Deployments, DaemonSets,
ConfigMaps, CRDs, RBAC, NetworkAttachmentDefinitions, and the one live
`Checkpoint` custom resource that existed — was captured in full.

## Package layout

Five independent kpt packages, one per functional area, each following the
same convention as `workload-catalog/free5gc-workload/pkg-free5gc-*`
(`Kptfile` + `package-context.yaml` + `setters.yaml` + `README.md` + resource
YAML):

| Package | Namespace | Contents | Deploy on target? |
|---|---|---|---|
| [`pkg-cluster1-multus/`](pkg-cluster1-multus/README.md) | `default` | N3/N4/N6 NAD templates + observed dynamic NAD instances | Yes (only the 3 NAD templates — see package README) |
| [`pkg-cluster1-migrate-system/`](pkg-cluster1-migrate-system/README.md) | `migrate-system` | Custom `migrate.ahihi.ahuhu` CRDs (Checkpoint/Restore) + controller + one live Checkpoint CR | Yes |
| [`pkg-cluster1-agent-system/`](pkg-cluster1-agent-system/README.md) | `agent-system` | `agent-controller-manager` DaemonSet (node-local checkpoint/restore agent) + RBAC | Yes |
| [`pkg-cluster1-karmada/`](pkg-cluster1-karmada/README.md) | `karmada-cluster` | Namespace only (Karmada fleet-membership marker; SA tokens excluded) | Only if joining a Karmada fleet |
| [`pkg-cluster1-default/`](pkg-cluster1-default/README.md) | `default` | 3 UPF/session-manager application ConfigMaps (found missing in the first export pass) | Yes |

Each package's own README documents its exact contents, caveats, and a
`kpt fn render` / `kpt live apply` deploy snippet — read those before
redeploying, several packages call out cluster-specific values (NIC names,
node IPs, a Secret reference) that need review on the target cluster first.

### Cilium and the Multus DaemonSet/RBAC were removed (2026-07-08)

Confirmed with the user that the intended target deployment already has
Cilium and the Multus DaemonSet (`kube-multus-ds`) — and therefore the NAD
CRD — pre-installed as platform/infra components. Removed accordingly:

- **`pkg-cluster1-cilium/`** — deleted entirely (Cilium agent/operator/
  config/RBAC).
- **`pkg-cluster1-multus/multus-daemonset.yaml`** and **`multus-rbac.yaml`**
  — deleted. That package now only contains the workload-specific NAD
  templates (`nad-n3-conf.yaml`, `nad-n4-conf.yaml`, `nad-n6-conf.yaml`) and
  the observed dynamic NAD instances (reference only).

If a *different* target does not already have Cilium/Multus installed,
these components will need to be sourced separately (e.g.
`helm install cilium`, official Multus manifests) — they are no longer part
of this package set.

## None of this is tracked in `catalog/` or `workload-catalog/`

A survey of both local Nephio repos (`catalog` — github.com/vitu-mafeni/catalog,
`workload-catalog` — github.com/bactp/workload-catalog) found no existing
package or commit referencing `cluster1`, `migrate.ahihi.ahuhu`, `karmada`,
or `agent-controller-manager`. This export therefore lives in its own
directory rather than being committed into either repo, so nothing here gets
pushed to those GitHub remotes.

## Regenerating this export

Raw `kubectl get -o yaml` output and the Python processing scripts used to
produce this package set are kept in [`_raw/`](_raw/) for reference/audit —
they are not part of the deployable package content.
