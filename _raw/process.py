import yaml, re, os, sys

BASE = r"C:\Users\khamb\Downloads\nephio-cluster1-package"
RAW = os.path.join(BASE, "_raw")

def load_sections(path):
    sections = {}
    cur = None
    buf = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"=====RESOURCE:(.+)=====\s*$", line)
            if m:
                if cur is not None:
                    sections[cur] = "".join(buf)
                cur = m.group(1)
                buf = []
            else:
                buf.append(line)
    if cur is not None:
        sections[cur] = "".join(buf)
    return sections

sections = {}
sections.update(load_sections(os.path.join(RAW, "dump.txt")))
sections.update(load_sections(os.path.join(RAW, "dump2.txt")))

NOISY_META_KEYS = [
    "resourceVersion", "uid", "selfLink", "creationTimestamp",
    "generation", "managedFields",
]
NOISY_ANNOTATIONS = [
    "kubectl.kubernetes.io/last-applied-configuration",
    "deployment.kubernetes.io/revision",
    "deprecated.daemonset.template.generation",
]

def clean_obj(obj):
    if not isinstance(obj, dict):
        return obj
    obj.pop("status", None)
    md = obj.get("metadata", {})
    for k in NOISY_META_KEYS:
        md.pop(k, None)
    ann = md.get("annotations")
    if ann:
        for k in NOISY_ANNOTATIONS:
            ann.pop(k, None)
        if not ann:
            md.pop("annotations", None)
    if md.get("namespace") == "":
        md.pop("namespace", None)
    md.pop("ownerReferences", None)
    return obj

def get_items(text):
    """Return list of cleaned k8s objects from a kubectl -o yaml output (single obj or List)."""
    if not text.strip():
        return []
    doc = yaml.safe_load(text)
    if doc is None:
        return []
    if isinstance(doc, dict) and doc.get("kind") == "List":
        return [clean_obj(i) for i in doc.get("items", [])]
    return [clean_obj(doc)]

def dump_yaml_multi(objs):
    return "---\n".join(yaml.dump(o, default_flow_style=False, sort_keys=False, width=100) for o in objs)

def write(path, objs):
    if not objs:
        return
    full = os.path.join(BASE, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(dump_yaml_multi(objs))
    print("wrote", path, "(", len(objs), "objects)")

# ---- cilium ----
write("pkg-cluster1-cilium/cilium-daemonset.yaml", get_items(sections["cilium-ds"]))
write("pkg-cluster1-cilium/cilium-operator-deployment.yaml", get_items(sections["cilium-operator-deploy"]))
write("pkg-cluster1-cilium/cilium-config-configmap.yaml", get_items(sections["cilium-config-cm"]))
sa = get_items(sections["cilium-sa"])
cr = get_items(sections["cilium-clusterrole-full"])
crb = get_items(sections["cilium-clusterrolebinding-full"])
write("pkg-cluster1-cilium/cilium-rbac.yaml", sa + cr + crb)

# ---- multus ----
write("pkg-cluster1-multus/multus-daemonset.yaml", get_items(sections["multus-ds"]))
sa = get_items(sections["multus-sa"])
cr = get_items(sections["multus-clusterrole-full"])
crb = get_items(sections["multus-clusterrolebinding-full"])
write("pkg-cluster1-multus/multus-rbac.yaml", sa + cr + crb)

nads = get_items(sections["nad-all"])
template_nads = [n for n in nads if n["metadata"]["name"] in ("n3-conf", "n4-conf", "n6-conf")]
instance_nads = [n for n in nads if n["metadata"]["name"] not in ("n3-conf", "n4-conf", "n6-conf")]
for n in template_nads:
    write(f"pkg-cluster1-multus/nad-{n['metadata']['name']}.yaml", [n])
write("pkg-cluster1-multus/nad-instances-observed.yaml", instance_nads)

# ---- migrate-system ----
write("pkg-cluster1-migrate-system/namespace.yaml", get_items(sections["migrate-ns"]))
write("pkg-cluster1-migrate-system/crd-checkpoints.yaml", get_items(sections["migrate-crd-checkpoints"]))
write("pkg-cluster1-migrate-system/crd-restores.yaml", get_items(sections["migrate-crd-restores"]))
write("pkg-cluster1-migrate-system/migrate-controller-deployment.yaml", get_items(sections["migrate-deploy"]))
write("pkg-cluster1-migrate-system/migrate-controller-service.yaml", get_items(sections["migrate-svc"]))
sa = get_items(sections["migrate-sa"])
cr = get_items(sections["migrate-clusterrole-full"])
crb = get_items(sections["migrate-clusterrolebinding-full"])
write("pkg-cluster1-migrate-system/migrate-controller-rbac.yaml", sa + cr + crb)
cps = get_items(sections["migrate-cr-checkpoints"])
rst = get_items(sections["migrate-cr-restores"])
write("pkg-cluster1-migrate-system/checkpoint-restore-instances.yaml", cps + rst)

# ---- agent-system ----
write("pkg-cluster1-agent-system/namespace.yaml", get_items(sections["agent-ns"]))
write("pkg-cluster1-agent-system/agent-controller-daemonset.yaml", get_items(sections["agent-deploy-or-ds"]))
write("pkg-cluster1-agent-system/agent-controller-service.yaml", get_items(sections["agent-svc"]))
agent3 = load_sections(os.path.join(RAW, "dump3_agent_rbac.txt")) if False else None
with open(os.path.join(RAW, "dump3_agent_rbac.txt"), encoding="utf-8") as f:
    agent_rbac_raw = f.read()
agent_cr_text, agent_crb_text = agent_rbac_raw.split("=====SPLIT=====")
agent_rbac = get_items(sections["agent-sa"]) + get_items(agent_cr_text) + get_items(agent_crb_text)
write("pkg-cluster1-agent-system/agent-controller-rbac.yaml", agent_rbac)

# ---- karmada ----
# exclude the auto-injected per-namespace kube-root-ca.crt ConfigMap (public CA cert, boilerplate, present in every namespace)
karmada_res = [o for o in get_items(sections["karmada-all"])
               if not (o.get("kind") == "ConfigMap" and o["metadata"]["name"] == "kube-root-ca.crt")]
write("pkg-cluster1-karmada/namespace.yaml", get_items(sections["karmada-ns"]))
write("pkg-cluster1-karmada/resources.yaml", karmada_res)

print("---secrets in karmada-cluster (names only, not exported)---")
print(sections.get("karmada-secrets-names-only", "").strip() or "(none)")

print("---agent clusterroles/bindings observed (none expected)---")
print(sections.get("agent-clusterroles-list", "").strip() or "(none)")
print(sections.get("agent-clusterrolebindings-list", "").strip() or "(none)")

# ---- nodes / cluster-info summary (hand-picked non-sensitive fields) ----
nodes_doc = yaml.safe_load(sections["nodes"])
node_summaries = []
for n in nodes_doc["items"]:
    md = n["metadata"]
    st = n["status"]
    node_summaries.append({
        "name": md["name"],
        "roles": "control-plane" if "node-role.kubernetes.io/control-plane" in md.get("labels", {}) else "worker",
        "internalIP": next(a["address"] for a in st["addresses"] if a["type"] == "InternalIP"),
        "kubeletVersion": st["nodeInfo"]["kubeletVersion"],
        "containerRuntimeVersion": st["nodeInfo"]["containerRuntimeVersion"],
        "osImage": st["nodeInfo"]["osImage"],
        "kernelVersion": st["nodeInfo"]["kernelVersion"],
        "architecture": st["nodeInfo"]["architecture"],
        "podCIDR": n["spec"].get("podCIDR"),
        "allocatable": {k: st["allocatable"][k] for k in ("cpu", "memory", "pods")},
    })

cluster_info = {
    "clusterName": "cluster1-control-plane",
    "exportedAt": "2026-07-08",
    "accessPath": "local -> 3.147.195.93 (jump) -> 192.168.20.20 (ubuntu)",
    "kubernetesVersion": node_summaries[0]["kubeletVersion"],
    "cni": "cilium (v1.15.4, tunnel routing mode, cluster-pool-ipv4-cidr 10.245.0.0/16)",
    "multiNetwork": "multus-cni (thick, snapshot) + NetworkAttachmentDefinitions n3-conf/n4-conf/n6-conf",
    "namespaces": ["agent-system", "default", "karmada-cluster", "kube-node-lease", "kube-public", "kube-system", "migrate-system"],
    "nodes": node_summaries,
    "notes": [
        "No StorageClass defined on this cluster.",
        "karmada-cluster namespace indicates this cluster is registered as a member of a Karmada fleet; member-cluster kubeconfig Secret(s) in that namespace were NOT exported (see README).",
        "agent-controller-manager (namespace agent-system) is a DaemonSet of unclear/custom purpose (image docker.io/kiemtcb/controller-migrate:agent); it has its own ClusterRole/ClusterRoleBinding (agent-manager-role, agent-metrics-*) but no CRDs of its own -- captured as-is.",
        "migrate.ahihi.ahuhu CRDs (Checkpoint/Restore) and their controller implement custom pod checkpoint/restore, related to UPF live-migration work; one live Checkpoint CR (checkpoint-upf-test-pod) was observed and exported.",
    ],
}
with open(os.path.join(BASE, "cluster-info.yaml"), "w", encoding="utf-8") as f:
    yaml.dump(cluster_info, f, default_flow_style=False, sort_keys=False, width=100)
print("wrote cluster-info.yaml")
