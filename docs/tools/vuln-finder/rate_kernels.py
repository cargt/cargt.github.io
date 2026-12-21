#!/usr/bin/env python3
"""Rate every stable kernel release with sbom-cve-check, for the SBOM Vulnerability Finder.

The page checks the kernel in an opened SBOM by its version alone. sbom-cve-check's
kernel rules (NVD ranges, the kernel CVE team's records, stable-branch backports) are
too involved to repeat in the browser, so this script runs the tool itself once per
kernel version and keeps the CVEs it rates Unpatched:

  <out>/<version>.txt     one CVE per line

build_vuln_finder.py turns the folder into data/kernels.json.

It takes the kernel recipe from an image SBOM (any SPDX 3.0 image SBOM with a
linux_kernel CPE), drops everything else and the kernel's file list, and sets the
kernel's version. The SBOM's own VEX statements are ignored, so the result depends
only on the version; the page applies the opened SBOM's VEX afterwards.

Usage: rate_kernels.py --db CVEDB --sbom IMAGE.rootfs.spdx.json --out DIR
                       [--lines 5.15:227,6.1:193,...] [--last N] [--jobs 8]
Each line is "<major.minor>:<newest patch level>"; the default comes from
kernel.org's releases.json. Versions already in DIR are skipped, so a rerun only
adds new releases.
"""

import argparse
import json
import multiprocessing
import os
import subprocess
import sys
import tempfile
import urllib.request

LINES = ("5.15", "6.1", "6.6", "6.12", "6.18")


def kernel_lines():
    with urllib.request.urlopen("https://www.kernel.org/releases.json", timeout=30) as r:
        rel = json.load(r)["releases"]
    newest = {}
    for x in rel:
        parts = x["version"].split(".")
        if len(parts) == 3 and ".".join(parts[:2]) in LINES:
            newest[".".join(parts[:2])] = int(parts[2])
    return newest


def kernel_only(graph):
    """The kernel recipe's spdxId, purl prefix and version, from the image SBOM."""
    for o in graph:
        if o.get("type") == "software_Package" and o.get("software_primaryPurpose") == "specification":
            cpes = [e["identifier"].split(":") for e in o.get("externalIdentifier", [])
                    if e.get("externalIdentifierType") == "cpe23"]
            for c in cpes:
                if c[4] == "linux_kernel":
                    purl = (o.get("software_packageUrl") or "").split("@")[0]
                    return o["name"], purl, c[5]
    sys.exit("no recipe with a linux_kernel CPE in the SBOM")


def make_sbom(doc, name, purl, old, new):
    def is_kernel(o):
        return o.get("name") == name or (purl and (o.get("software_packageUrl") or "").startswith(purl + "@"))
    g = doc["@graph"]
    drop = {o["spdxId"] for o in g
            if (o.get("type") == "software_Package" and not is_kernel(o)) or o.get("type") == "software_File"}
    keep = []
    for o in g:
        if o.get("spdxId") in drop:
            continue
        if "from" in o or "to" in o:
            to = [t for t in o.get("to", []) if t not in drop]
            if o.get("from") in drop or not to:
                continue
            o = dict(o, to=to)
        if o.get("type") == "software_Package" and is_kernel(o):
            o = json.loads(json.dumps(o).replace(old, new))
        keep.append(o)
    return dict(doc, **{"@graph": keep})


def rate(job):
    db, doc, name, purl, old, version, out = job
    dst = os.path.join(out, version + ".txt")
    if os.path.exists(dst):
        return version, None
    with tempfile.TemporaryDirectory() as tmp:
        sbom, report = os.path.join(tmp, "k.spdx.json"), os.path.join(tmp, "k.json")
        with open(sbom, "w") as f:
            json.dump(make_sbom(doc, name, purl, old, version), f)
        subprocess.run(["sbom-cve-check", "--sbom-type", "spdx3", "--databases-dir", db,
                        "--disable-auto-updates", "--ignore-sbom-annotations", "--sbom-path", sbom,
                        "--export-type", "yocto-cve-check-manifest", "--export-path", report],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with open(report) as f:
            r = json.load(f)
    ids = sorted({i["id"] for p in r["package"] for i in p["issue"] if i["status"] == "Unpatched"})
    with open(dst + ".tmp", "w") as f:
        f.write("\n".join(ids) + "\n")
    os.replace(dst + ".tmp", dst)
    return version, len(ids)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", required=True, help="sbom-cve-check databases folder")
    ap.add_argument("--sbom", required=True, help="an SPDX 3.0 image SBOM with a kernel")
    ap.add_argument("--out", required=True)
    ap.add_argument("--lines", help="e.g. 6.6:163,6.12:120 (default: kernel.org's newest)")
    ap.add_argument("--last", type=int, help="rate only the newest N patch releases of each line")
    ap.add_argument("--jobs", type=int, default=8)
    args = ap.parse_args()
    lines = ({k: int(v) for k, v in (x.split(":") for x in args.lines.split(","))}
             if args.lines else kernel_lines())
    with open(args.sbom) as f:
        doc = json.load(f)
    name, purl, old = kernel_only(doc["@graph"])
    os.makedirs(args.out, exist_ok=True)
    first = lambda n: max(1, n - args.last + 1) if args.last else 1
    versions = [v for line, n in sorted(lines.items())
                for v in [line] * (first(n) == 1) + [f"{line}.{i}" for i in range(first(n), n + 1)]]
    jobs = [(args.db, doc, name, purl, old, v, args.out) for v in versions]
    print(f"rating {len(versions)} kernel versions from {name} {old}", flush=True)
    with multiprocessing.Pool(args.jobs) as pool:
        for version, n in pool.imap_unordered(rate, jobs):
            if n is not None:
                print(f"  {version}: {n} unpatched", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
