#!/usr/bin/env python3
"""Assemble the Vulnerability Finder page, published at dev.cargt.com/vuln-finder/.

Reads a work folder with one subfolder per checked image:

  <work>/images/<slug>/info.json     release, machine, image, built, build_id, sbom (URL)
  <work>/images/<slug>/sbom.spdx.json   the image's SPDX 3.0 SBOM
  <work>/images/<slug>/report.json   sbom-cve-check --export-type yocto-cve-check-manifest
                                     (all statuses, not --export-filter-vulnerable)
  <work>/data-info.json              data_date, tool_version (written by the refresh job)

and the NVD JSON feeds that sbom-cve-check downloaded (fkie-cad/nvd-json-data-feeds),
and writes docs/en/_extra/vuln-finder/:

  index.html              the page (vuln-finder/template.html)
  data/images/<slug>.json each image's report, as table rows
  data/index.json         the CVE list the page checks an opened SBOM against:
                          - recipes: "<recipe>@<version>" -> CVEs sbom-cve-check found
                            to affect that recipe version in a nightly image
                            (unpatched, or patched or ignored by that build)
                          - products: NVD version ranges for every CPE product
                            that appears in a nightly image's SBOM
                          - ignored: "<recipe>@<version> <CVE>" -> reason, for CVEs
                            sbom-cve-check itself ignores (disputed, for example)
                            rather than the SBOM
                          - cves: score, severity and summary for each CVE, and 1
                            when NVD tags it as disputed
  data/kernels.json       which kernel versions each CVE leaves unpatched, for every
                          stable release of the kernel lines in <work>/kernels
                          (<version>.txt, one CVE per line, written by
                          vuln-finder/rate_kernels.py): {"versions": [...],
                          "cves": {"CVE-…": [first, last, first, last, …]}}, the
                          numbers being indexes into "versions"

Without a work folder the page is not built.

Usage: python3 docs/tools/build_vuln_finder.py --work DIR --nvd DIR [--out DIR]
"""

import argparse
import glob
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.normpath(os.path.join(HERE, ".."))
SUMMARY_LEN = 240
# sbom-cve-check marks a CVE "Patched" with these details when the recipe's
# version is outside the affected range. They say nothing about the build's own
# patches, so the page counts them instead of listing them.
BY_VERSION = {"fixed-version", "version-not-in-range", "cpe-stable-backport"}
# NVD lists over 100,000 version ranges for the kernel, and they are the noisy
# part of a kernel check. The page checks a kernel only against the nightly
# reports, which use the kernel CVE team's data, and lists other kernel
# versions as not checked.
NO_NVD_FALLBACK = {"linux_kernel", "linux"}


def is_kernel(recipe):
    """Same rule as the page's isKernel."""
    return recipe.startswith("linux-") and not recipe.startswith(("linux-firmware", "linux-libc-headers"))


def sev_of(score):
    if score is None:
        return "NONE"
    return "CRITICAL" if score >= 9 else "HIGH" if score >= 7 else "MEDIUM" if score >= 4 else "LOW" if score > 0 else "NONE"


def short(text):
    text = " ".join((text or "").split())
    return text if len(text) <= SUMMARY_LEN else text[:SUMMARY_LEN - 1].rstrip() + "…"


def read_sbom(path):
    """From an SPDX 3 image SBOM: recipe name -> (version, [(vendor, product, version)]),
    and the (recipe, CVE) pairs its VEX statements cover."""
    with open(path) as f:
        graph = json.load(f)["@graph"]
    recipes, names, vulns, vex = {}, {}, {}, set()
    for o in graph:
        if o.get("type") == "software_Package":
            names[o["spdxId"]] = o["name"]
        if o.get("type") == "security_Vulnerability":
            vulns[o["spdxId"]] = next((e["identifier"] for e in o.get("externalIdentifier", [])
                                       if e.get("externalIdentifierType") == "cve"), None)
        if o.get("type", "").startswith("security_Vex"):
            vex.update((o["from"], t) for t in o.get("to", []))
        if o.get("type") == "software_Package" and o.get("software_primaryPurpose") == "specification":
            cpes = [e["identifier"].split(":") for e in o.get("externalIdentifier", [])
                    if e.get("externalIdentifierType") == "cpe23"]
            recipes.setdefault(o["name"], (o.get("software_packageVersion", ""),
                                           [(c[3], c[4], c[5]) for c in cpes]))
    return recipes, {(names.get(t), vulns.get(f)) for f, t in vex}


def report_score(issue):
    scores = []
    for k in ("scorev4", "scorev3", "scorev2"):
        try:
            v = float(issue.get(k) or 0)
        except ValueError:
            continue
        if v > 0:
            scores.append(v)
    return max(scores) if scores else None


def nvd_meta(cve):
    score = None
    metrics = cve.get("metrics", {})
    for key in ("cvssMetricV40", "cvssMetricV31", "cvssMetricV30", "cvssMetricV2"):
        rows = metrics.get(key) or []
        primary = [m for m in rows if m.get("type") == "Primary"] or rows
        if primary:
            score = primary[0]["cvssData"]["baseScore"]
            break
    desc = next((d["value"] for d in cve.get("descriptions", []) if d.get("lang") == "en"), "")
    disputed = any("disputed" in t.get("tags", []) for t in cve.get("cveTags", []))
    return [score, sev_of(score), short(desc)] + ([1] if disputed else [])


def walk_cpe_matches(nodes):
    for n in nodes:
        yield from n.get("cpeMatch", [])
        yield from walk_cpe_matches(n.get("children", []))


def vkey(v):
    return [int(x) for x in v.split(".")]


def read_kernel_ratings(folder):
    """<folder>/<version>.txt (unpatched CVEs per kernel version) -> the kernels.json
    structure, or None when there are no ratings."""
    files = glob.glob(os.path.join(folder, "*.txt"))
    if not files:
        print(f"warning: no kernel ratings in {folder}; kernels are checked only "
              "against the nightly reports", file=sys.stderr)
        return None
    versions = sorted((os.path.basename(p)[:-4] for p in files), key=vkey)
    hits = {}
    for i, v in enumerate(versions):
        with open(os.path.join(folder, v + ".txt")) as f:
            for line in f:
                if line.strip():
                    hits.setdefault(line.strip(), []).append(i)
    cves = {}
    for cve_id, idx in sorted(hits.items()):
        runs = [idx[0], idx[0]]
        for i in idx[1:]:
            if i == runs[-1] + 1:
                runs[-1] = i
            else:
                runs += [i, i]
        cves[cve_id] = runs
    return {"versions": versions, "cves": cves}


def cvelist_meta(cvelist_dir, cve_id):
    """Score, severity and summary from a CVE Project record (cvelistV5)."""
    _, year, num = cve_id.split("-")
    path = os.path.join(cvelist_dir, "cves", year, num[:-3] + "xxx", cve_id + ".json")
    try:
        with open(path) as f:
            rec = json.load(f)
    except OSError:
        return [None, "NONE", ""]
    score = None
    for c in [rec["containers"].get("cna", {})] + rec["containers"].get("adp", []):
        for m in c.get("metrics", []):
            for k in ("cvssV4_0", "cvssV3_1", "cvssV3_0", "cvssV2_0"):
                if k in m and score is None:
                    score = m[k].get("baseScore")
    desc = next((d["value"] for d in rec["containers"].get("cna", {}).get("descriptions", [])
                 if d.get("lang", "").startswith("en")), "")
    return [score, sev_of(score), short(desc)]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--work", default=os.path.join(DOCS, "vuln-finder-data"))
    parser.add_argument("--nvd", help="fkie-cad/nvd-json-data-feeds checkout (default: <work>/db/nvd-fkie)")
    parser.add_argument("--out", default=os.path.join(DOCS, "en", "_extra", "vuln-finder"))
    parser.add_argument("--kernels", help="kernel ratings folder (default: <work>/kernels)")
    args = parser.parse_args()
    nvd_dir = args.nvd or os.path.join(args.work, "db", "nvd-fkie")
    kernel_dir = args.kernels or os.path.join(args.work, "kernels")

    shutil.rmtree(args.out, ignore_errors=True)
    image_dirs = sorted(glob.glob(os.path.join(args.work, "images", "*", "report.json")))
    if not image_dirs:
        print(f"warning: no reports in {args.work}/images; /vuln-finder/ is not built", file=sys.stderr)
        return 0
    data_info = json.load(open(os.path.join(args.work, "data-info.json")))

    os.makedirs(os.path.join(args.out, "data", "images"))
    images, recipe_cves, products, cves, tool_ignored = [], {}, set(), {}, {}
    for report_path in image_dirs:
        folder = os.path.dirname(report_path)
        slug = os.path.basename(folder)
        info = json.load(open(os.path.join(folder, "info.json")))
        sbom, sbom_vex = read_sbom(os.path.join(folder, "sbom.spdx.json"))
        for version, cpes in sbom.values():
            products.update(p for _, p, _ in cpes if p not in NO_NVD_FALLBACK)
        rows, by_version = [], {"kernel": 0, "other": 0}
        for pkg in json.load(open(report_path)).get("package", []):
            name = pkg["name"]
            version = sbom.get(name, (pkg.get("version", ""),))[0]
            key = f"{name}@{version}"
            recipe_cves.setdefault(key, set())
            for issue in pkg.get("issue", []):
                status, detail = issue.get("status", ""), issue.get("detail", "")
                if status == "Patched" and detail.split(":")[0] in BY_VERSION:
                    by_version["kernel" if is_kernel(name) else "other"] += 1   # not affected; not listed
                    continue
                score = report_score(issue)
                rows.append([name, version, issue["id"], status, detail])
                if status == "Ignored" and (name, issue["id"]) not in sbom_vex:
                    tool_ignored[f"{key} {issue['id']}"] = detail   # the tool's own verdict
                recipe_cves[key].add(issue["id"])
                cves.setdefault(issue["id"], [score, sev_of(score), short(issue.get("summary") or issue.get("description"))])
        with open(os.path.join(args.out, "data", "images", slug + ".json"), "w") as f:
            json.dump({"rows": rows, "by_version": by_version}, f, separators=(",", ":"))
        unpatched = sum(1 for r in rows if r[3] == "Unpatched")
        kind = "development" if "-dev" in info["image"] else "product"
        images.append(dict(info, slug=slug, kind=kind, unpatched=unpatched, cves=len(rows)))
        print(f"  {slug}: {len(rows)} CVEs listed, {unpatched} unpatched, "
              f"{sum(by_version.values())} not affected by version")

    kernels = read_kernel_ratings(kernel_dir)
    kernel_cves = set(kernels["cves"]) if kernels else set()

    # NVD version ranges for every product seen in a nightly SBOM.
    by_product, seen, nvd_used = {}, set(), 0
    for path in glob.iglob(os.path.join(nvd_dir, "CVE-*", "*", "CVE-*.json")):
        with open(path) as f:
            cve = json.load(f)
        if cve.get("vulnStatus") == "Rejected":
            continue
        if cve["id"] in kernel_cves and cve["id"] not in cves:
            cves[cve["id"]] = nvd_meta(cve)
        hits = []
        for conf in cve.get("configurations", []):
            for m in walk_cpe_matches(conf.get("nodes", [])):
                if not m.get("vulnerable"):
                    continue
                c = m["criteria"].split(":")
                if c[4] in products:
                    # NVD keeps patch levels such as openssh's "p1" in the CPE update field.
                    exact = c[5] + (c[6] if c[5] not in ("*", "-") and c[6] not in ("*", "-") else "")
                    hits.append((c[4], [c[3], cve["id"], exact, m.get("versionStartIncluding", ""),
                                        m.get("versionStartExcluding", ""), m.get("versionEndIncluding", ""),
                                        m.get("versionEndExcluding", "")]))
        if hits:
            nvd_used += 1
            meta = nvd_meta(cve)
            if cve["id"] not in cves or cves[cve["id"]][0] is None:
                cves[cve["id"]] = meta
            elif len(meta) > 3:
                cves[cve["id"]] = cves[cve["id"]][:3] + [1]
            for product, entry in hits:
                if (product, *entry) not in seen:
                    seen.add((product, *entry))
                    by_product.setdefault(product, []).append(entry)

    # Kernel CVEs NVD has no record of yet: take what the CVE record says.
    for cve_id in kernel_cves - set(cves):
        cves[cve_id] = cvelist_meta(os.path.join(args.work, "db", "cvelist"), cve_id)
    if kernels:
        with open(os.path.join(args.out, "data", "kernels.json"), "w") as f:
            json.dump(kernels, f, separators=(",", ":"))
        print(f"  kernels: {len(kernels['versions'])} versions, {len(kernel_cves)} CVEs")

    index = {"data_date": data_info["data_date"],
             "recipes": {k: sorted(v) for k, v in sorted(recipe_cves.items())},
             "ignored": tool_ignored,
             "products": by_product,
             "cves": cves}
    with open(os.path.join(args.out, "data", "index.json"), "w") as f:
        json.dump(index, f, separators=(",", ":"))

    meta = {"data_date": data_info["data_date"], "images": images,
            "default": "wrynose-cargt-image-dev-imx93-cargt-00363-00365"}
    page = open(os.path.join(HERE, "vuln-finder", "template.html")).read()
    assert page.count("__META__") == 1
    page = (page.replace("__META__", json.dumps(meta).replace("</", "<\\/"))
                .replace("__DATA_DATE__", data_info["data_date"])
                .replace("__TOOL_VERSION__", data_info["tool_version"]))
    with open(os.path.join(args.out, "index.html"), "w") as f:
        f.write(page)
    size = os.path.getsize(os.path.join(args.out, "data", "index.json"))
    print(f"Vulnerability Finder: {len(images)} images, {len(recipe_cves)} recipe versions, "
          f"{len(by_product)} products from {nvd_used} NVD records, {len(cves)} CVEs, "
          f"index {size / 1e6:.1f} MB, written to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
