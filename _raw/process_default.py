import yaml, os
BASE = r"C:\Users\khamb\Downloads\nephio-cluster1-package"
with open(os.path.join(BASE, "_raw", "dump4_default_cms.txt"), encoding="utf-8") as f:
    doc = yaml.safe_load(f)
items = doc["items"] if doc.get("kind") == "List" else [doc]
NOISY = ["resourceVersion", "uid", "selfLink", "creationTimestamp", "generation", "managedFields"]
clean = []
for o in items:
    o.pop("status", None)
    md = o["metadata"]
    for k in NOISY:
        md.pop(k, None)
    ann = md.get("annotations")
    if ann:
        ann.pop("kubectl.kubernetes.io/last-applied-configuration", None)
        if not ann:
            md.pop("annotations", None)
    clean.append(o)
d = os.path.join(BASE, "pkg-cluster1-default")
os.makedirs(d, exist_ok=True)
with open(os.path.join(d, "upf-configmaps.yaml"), "w", encoding="utf-8") as f:
    f.write("---\n".join(yaml.dump(o, default_flow_style=False, sort_keys=False, width=100) for o in clean))
print("wrote pkg-cluster1-default/upf-configmaps.yaml with", len(clean), "objects")
for o in clean:
    print(" -", o["kind"], o["metadata"]["name"])
