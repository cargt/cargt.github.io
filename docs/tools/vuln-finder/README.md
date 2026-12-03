# Open Source SBOM Vulnerability Finder: data and page

The Open Source SBOM Vulnerability Finder at `dev.cargt.com/vuln-finder/` shows the known CVEs
in any Yocto image from its SPDX 3.0 SBOM, with example reports for Cargt
reference images. It is a prototype: the data job below is not in CI yet.

- **Nightly images**: reports from
  [sbom-cve-check](https://github.com/bootlin/sbom-cve-check) (Bootlin,
  GPL-2.0-or-later) run on each image's `*.rootfs.spdx.json` from
  yocto.cargt.com, with fresh NVD (fkie-cad/nvd-json-data-feeds) and
  cvelistV5 data.
- **Your build's SBOM**: the page reads an SPDX 3.0 image SBOM in the browser,
  without uploading it, and checks it against `data/index.json`: the CVEs
  sbom-cve-check found for each recipe and version in the nightly reports, then
  NVD version ranges for every CPE product in the nightly SBOMs. Patched and
  ignored statuses come from the opened SBOM's VEX statements. It also opens
  a report written by sbom-cve-check (`--export-type yocto-cve-check-manifest`).

## Pieces

| File | What it does |
|---|---|
| `refresh.sh` | Downloads SBOMs and BUILD-INFO.txt from yocto.cargt.com and runs sbom-cve-check on each, into a work folder. The CVE databases (two git clones, about 10 GB) are kept in `<work>/db` |
| `template.html` | The page. Styles follow `../image-maps/template.html` |
| `../build_vuln_finder.py` | Builds `docs/en/_extra/vuln-finder/` (page, per-image reports, `data/index.json`) from the work folder |

## Build it locally

```bash
python3 -m venv ~/sbom-venv && . ~/sbom-venv/bin/activate
pip install 'sbom-cve-check[extra]'
bash docs/tools/vuln-finder/refresh.sh docs/vuln-finder-data \
    wrynose/imx93-cargt-00363-00365/cargt-image-dev
python3 docs/tools/build_vuln_finder.py
python3 -m http.server -d docs/en/_extra 8000   # then open /vuln-finder/
```

The first `refresh.sh` run clones the databases and takes a while; later runs
update them with a shallow fetch.
