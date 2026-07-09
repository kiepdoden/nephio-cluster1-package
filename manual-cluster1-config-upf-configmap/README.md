# manual-cluster1-config-upf-configmap

`config-upf-configmap` (namespace `default`) taken **out of Nephio/kpt
management** on 2026-07-09 (removed from `pkg-cluster1-default`, see that
package's README History). This folder just keeps the original file as a
reference/template for manual `kubectl apply` — it is **not** a kpt package
(no Kptfile, not wired into any Repository/PackageRevision) and Nephio will
not touch it.

Values are copied as-exported from `cluster1-control-plane` on 2026-07-08:
PFCP node address / N4 `192.168.51.115`, GTP-U N3 interface `192.168.41.76`,
DNN `internet` with UE pool `10.50.0.0/16`. Edit the values in
`config-upf-configmap.yaml` directly to match wherever you're applying it,
then:

```bash
kubectl apply -f config-upf-configmap.yaml
```
