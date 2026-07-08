import os

BASE = r"C:\Users\khamb\Downloads\nephio-cluster1-package"

PKGS = {
    "pkg-cluster1-cilium": {
        "name": "cluster1-cilium",
        "desc": "Cilium CNI (agent + operator) exported from cluster1-control-plane",
        "namespace": "kube-system",
    },
    "pkg-cluster1-multus": {
        "name": "cluster1-multus",
        "desc": "Multus CNI + 5G N3/N4/N6 NetworkAttachmentDefinitions exported from cluster1-control-plane",
        "namespace": "kube-system",
    },
    "pkg-cluster1-migrate-system": {
        "name": "cluster1-migrate-system",
        "desc": "Custom checkpoint/restore (migrate.ahihi.ahuhu) CRDs + controller exported from cluster1-control-plane",
        "namespace": "migrate-system",
    },
    "pkg-cluster1-agent-system": {
        "name": "cluster1-agent-system",
        "desc": "agent-controller-manager DaemonSet exported from cluster1-control-plane",
        "namespace": "agent-system",
    },
    "pkg-cluster1-karmada": {
        "name": "cluster1-karmada",
        "desc": "Karmada member-cluster namespace exported from cluster1-control-plane",
        "namespace": "karmada-cluster",
    },
}

KPTFILE_TMPL = """apiVersion: kpt.dev/v1
kind: Kptfile
metadata:
  name: {name}
  annotations:
    config.kubernetes.io/local-config: "true"
info:
  description: {desc}
pipeline:
  mutators:
    - image: ghcr.io/kptdev/krm-functions-catalog/apply-setters:v0.2
      configPath: setters.yaml
"""

CONTEXT_TMPL = """apiVersion: v1
kind: ConfigMap
metadata:
  name: kptfile.kpt.dev
  annotations:
    config.kubernetes.io/local-config: "true"
data:
  name: {name}
"""

SETTERS_TMPL = """apiVersion: v1
kind: ConfigMap
metadata:
  name: setters
  annotations:
    config.kubernetes.io/local-config: "true"
data:
  namespace: {namespace}
"""

for pkg, meta in PKGS.items():
    d = os.path.join(BASE, pkg)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "Kptfile"), "w", encoding="utf-8") as f:
        f.write(KPTFILE_TMPL.format(**meta))
    with open(os.path.join(d, "package-context.yaml"), "w", encoding="utf-8") as f:
        f.write(CONTEXT_TMPL.format(**meta))
    with open(os.path.join(d, "setters.yaml"), "w", encoding="utf-8") as f:
        f.write(SETTERS_TMPL.format(**meta))
    print("scaffolded", pkg)
