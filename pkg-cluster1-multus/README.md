# cluster1-multus kpt Package

> **Note (2026-07-08):** `multus-daemonset.yaml` and `multus-rbac.yaml` were
> **removed** from this package — confirmed the target deployment already
> has the Multus DaemonSet (and therefore the NAD CRD) pre-installed, so
> there was nothing to deploy there. This package now only contains the
> workload-specific 5G NetworkAttachmentDefinitions.

5G N3/N4/N6 `NetworkAttachmentDefinition` (NAD) objects for Multus,
exported as-is from `cluster1-control-plane` on 2026-07-08.

## Package Contents

| File | Description |
|------|-------------|
| Kptfile | kpt package definition and function pipeline |
| setters.yaml | Configurable parameters (currently just `namespace`) |
| package-context.yaml | kpt package context |
| nad-n3-conf.yaml | NAD `n3-conf` (namespace `default`) — ipvlan on `ens6`, subnet `192.168.41.0/24` |
| nad-n4-conf.yaml | NAD `n4-conf` (namespace `default`) — ipvlan on `ens7`, subnet `192.168.51.0/24` |
| nad-n6-conf.yaml | NAD `n6-conf` (namespace `default`) — ipvlan on `ens8`, subnet `192.168.61.0/24` |
| nad-instances-observed-*.yaml | **Not templates** — 3 separate files (split 2026-07-08), one per dynamically-generated NAD (`n3-7c1e52dfa1e3`, `n4-7c1e52dfa303`, `n6-7c1e52dfa669`), labeled `upf.ahihi.ahuhu/generated-by: upf-migrate`, each a `host-device` NAD bound to one MAC address/static IP. These were created at runtime by the `migrate`/UPF-migration controller for a specific UPF instance — captured for reference only, do not reapply verbatim on a different cluster/host. |

## Notes

- `n3-conf`/`n4-conf`/`n6-conf` are the reusable "template" NADs (ipvlan over
  a physical NIC, same shape as `workload-catalog/free5gc-workload/pkg-free5gc-upf/n{3,4,6}-nad.yaml`
  but using `ipvlan`+`host-local` instead of `macvlan`). The NIC names
  (`ens6`/`ens7`/`ens8`) and subnets are specific to this cluster's EC2
  instances — adjust before reusing elsewhere.
- Requires Multus + the NAD CRD to already be installed on the target
  cluster (not included in this package — see root README).
- Runtime-only fields stripped as in other packages; `spec.config` (the CNI
  JSON) is captured verbatim.

## Deploying elsewhere

```bash
kpt fn render pkg-cluster1-multus/
kpt live apply pkg-cluster1-multus/
# or, without kpt:
kubectl apply -f nad-n3-conf.yaml -f nad-n4-conf.yaml -f nad-n6-conf.yaml
kubectl get network-attachment-definitions -n default
```


## 2026-07-08: split multi-document YAML files

Files that originally bundled multiple Kubernetes objects in one file
(joined with `---`) were split into one file per object, and all files in
this package set were normalized from CRLF to LF line endings. This was
done after the Nephio UI's "clone external blueprint" wizard failed with
`expected a single document in the stream, but found more` when parsing a
multi-document RBAC file — some Nephio/Porch code paths expect one resource
per file.
