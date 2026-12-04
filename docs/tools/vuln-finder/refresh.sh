#!/bin/bash
# Check nightly images on yocto.cargt.com with sbom-cve-check, for the
# Vulnerability Finder (docs/tools/vuln-finder/README.md).
#
# Usage: refresh.sh WORK RELEASE/MACHINE/IMAGE...
#   e.g. refresh.sh work wrynose/imx93-cargt-00363-00365/cargt-image-dev
#
# For each image: downloads its .rootfs.spdx.json and BUILD-INFO.txt into
# WORK/images/<release>-<image>-<machine>/, runs sbom-cve-check on it with all
# statuses, and writes info.json. The CVE databases are kept in WORK/db and
# updated by sbom-cve-check on each run. Needs sbom-cve-check on PATH
# (pip install 'sbom-cve-check[extra]').
set -euo pipefail

BASE=https://yocto.cargt.com/images
WORK=$(realpath -m "$1"); shift
mkdir -p "$WORK/images" "$WORK/db"

for spec in "$@"; do
    IFS=/ read -r release machine image <<<"$spec"
    slug="$release-$image-$machine"
    dir="$WORK/images/$slug"
    url="$BASE/$release/$machine/$image-$machine.rootfs.spdx.json"
    mkdir -p "$dir"
    echo "== $slug"
    curl -fsS -o "$dir/sbom.spdx.json" "$url"
    curl -fsS -o "$dir/BUILD-INFO.txt" "$BASE/$release/$machine/BUILD-INFO.txt" || : >"$dir/BUILD-INFO.txt"
    sbom-cve-check --databases-dir "$WORK/db" \
        --sbom-path "$dir/sbom.spdx.json" \
        --export-type yocto-cve-check-manifest --export-path "$dir/report.json"
    python3 - "$dir" "$release" "$machine" "$image" "$url" <<'EOF'
import json, re, sys
d, release, machine, image, url = sys.argv[1:]
info = open(f"{d}/BUILD-INFO.txt").read()
field = lambda k: (re.search(rf"^{k}:\s*(\S.*?)\s*$", info, re.M) or [None, ""])[1]
json.dump({"release": release, "machine": machine, "image": image, "sbom": url,
           "built": field("built"), "build_id": field("build-id")},
          open(f"{d}/info.json", "w"), indent=1)
EOF
done

python3 - "$WORK" <<'EOF'
import datetime, json, subprocess, sys
work = sys.argv[1]
version = subprocess.run(["sbom-cve-check", "--version"], capture_output=True, text=True).stdout.split()[-1]
json.dump({"data_date": datetime.date.today().isoformat(), "tool_version": version},
          open(f"{work}/data-info.json", "w"), indent=1)
EOF
