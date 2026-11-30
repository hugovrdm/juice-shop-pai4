#!/usr/bin/env python3
"""Triaje en DefectDojo desde el pipeline (credenciales solo por secrets).
Uso:
  dd_triage.py list                 -> resumen por test y severidad + hallazgos activos unicos
  dd_triage.py verify <id> [<id>..] -> marca hallazgos como verificados (confirmados)
"""
import json, os, sys, urllib.parse, urllib.request
from collections import Counter

URL = os.environ["DD_URL"].rstrip("/")
H = {"Authorization": f"Token {os.environ['DD_TOKEN']}", "Content-Type": "application/json",
     "User-Agent": "pai4-devsecops/1.0"}  # el proxy de DD rechaza el User-Agent por defecto de urllib
PRODUCT = os.environ.get("DD_PRODUCT", "juice-shop-pai4")
ENGAGEMENT = os.environ.get("DD_ENGAGEMENT", "CI-main")
SEVS = ["Critical", "High", "Medium", "Low", "Info"]

def api(path, method="GET", body=None):
    req = urllib.request.Request(URL + path, method=method, headers=H,
                                 data=json.dumps(body).encode() if body is not None else None)
    with urllib.request.urlopen(req) as r:
        return json.load(r)

def all_pages(path):
    out, nxt = [], path
    while nxt:
        d = api(nxt)
        out += d["results"]
        nxt = d.get("next")
        if nxt:
            nxt = nxt[nxt.index("/api/v2"):]
    return out

def engagement_id():
    prod = api("/api/v2/products/?" + urllib.parse.urlencode({"name": PRODUCT}))["results"][0]
    eng = api(f"/api/v2/engagements/?product={prod['id']}&" + urllib.parse.urlencode({"name": ENGAGEMENT}))["results"][0]
    return prod, eng

def list_findings():
    prod, eng = engagement_id()
    tests = {t["id"]: t["title"] or t.get("scan_type") for t in all_pages(f"/api/v2/tests/?engagement={eng['id']}&limit=100")}
    fs = all_pages(f"/api/v2/findings/?test__engagement={eng['id']}&duplicate=false&limit=250")
    print(f"Producto {prod['name']} (id {prod['id']}), engagement {eng['name']} (id {eng['id']}), {len(tests)} tests")
    print(f"Hallazgos unicos (no duplicados): {len(fs)}  | activos: {sum(f['active'] for f in fs)}"
          f"  | verificados: {sum(f['verified'] for f in fs)}  | falsos positivos: {sum(f['false_p'] for f in fs)}")
    by = {}
    for f in fs:
        by.setdefault(tests.get(f["test"], f["test"]), Counter())[f["severity"]] += 1
    print(f"\n{'TEST':16}" + "".join(f"{s:>10}" for s in SEVS) + f"{'TOTAL':>8}")
    tot = Counter()
    for name, c in sorted(by.items()):
        tot.update(c)
        print(f"{name:16}" + "".join(f"{c.get(s,0):>10}" for s in SEVS) + f"{sum(c.values()):>8}")
    print(f"{'TOTAL':16}" + "".join(f"{tot.get(s,0):>10}" for s in SEVS) + f"{sum(tot.values()):>8}")
    print("\nID | TEST | SEVERIDAD | ACTIVO | VERIF | FP | TITULO | FICHERO/COMPONENTE")
    order = {s: i for i, s in enumerate(SEVS)}
    for f in sorted(fs, key=lambda f: (order.get(f["severity"], 9), f["id"])):
        where = f.get("file_path") or f.get("component_name") or ""
        if f.get("component_version"):
            where += "@" + f["component_version"]
        print(f"{f['id']} | {tests.get(f['test'], f['test'])} | {f['severity']} | {f['active']} | {f['verified']} | "
              f"{f['false_p']} | {f['title'][:90]} | {where[:90]}")

def verify(ids):
    for fid in ids:
        api(f"/api/v2/findings/{fid}/", "PATCH", {"verified": True, "active": True})
        api(f"/api/v2/findings/{fid}/notes/", "POST", {"entry": "Verificado en el triaje: hallazgo real, se prioriza su correccion."})
        print("Verificado", fid)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        list_findings()
    elif cmd == "verify":
        verify(sys.argv[2:])
    else:
        sys.exit(__doc__)
