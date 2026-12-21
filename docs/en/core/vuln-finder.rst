.. _vuln-finder:

Open Source SBOM Vulnerability Finder
=====================================

.. rst-class:: cargt-applies-to

**Applies to:** :bdg-primary:`i.MX` :bdg-primary:`STM32MP2` :bdg-primary:`Any Yocto image`

The Open Source SBOM Vulnerability Finder lists the known vulnerabilities
(CVEs) in a Yocto Linux image from its SPDX 3.0 SBOM. It isn't limited to Cargt
images: it checks the SBOM of any Yocto build, from any vendor's BSP or your
own. It works in two ways:

- **Check an SBOM.** Open the SPDX 3.0 SBOM of an image
  (``tmp/deploy/images/<machine>/<image>-<machine>.rootfs.spdx.json``). The
  page reads it in your browser and does not upload it. It matches each recipe
  and version against the CVEs found in the example reports and against NVD
  version ranges, and takes the patched and ignored status from the SBOM.
- **Example reports.** Pick one of the reference images published on
  `yocto.cargt.com <https://yocto.cargt.com/images/>`__ to see the report that
  `sbom-cve-check <https://github.com/bootlin/sbom-cve-check>`__ wrote for it:
  each CVE, its CVSS score, and whether the build leaves it unpatched, patches
  it or marks it as not applying.

The results come from sbom-cve-check, an open source tool (GPL-2.0-or-later)
written by Bootlin and used by the Yocto Project as its CVE checker, and from
public CVE databases (NVD and the CVE Project). They are automated and
unreviewed, and they are not Cargt's assessment of any product.

.. button-link:: ../vuln-finder/index.html
   :color: primary

   Open the SBOM Vulnerability Finder

What the Results Mean
---------------------

- **Unpatched** means the recipe's version is in a CVE's affected range and
  the build has no fix or exception for it. It does not mean the flaw can be
  reached on your product: many kernel CVEs are in drivers your board does not
  build.
- **Patched** means the build applies a patch for the CVE (a patch file with a
  ``CVE:`` tag) or the version already contains the fix.
- **Ignored** means a recipe sets ``CVE_STATUS`` for the CVE, for example
  because it applies to another product with the same name.
- **The page's CVE list is refreshed on a schedule.** For a release you ship,
  run sbom-cve-check on the release's SBOM yourself with fresh data, and again
  later to catch CVEs published after the release. You do not need to rebuild
  the image to do this.

Run sbom-cve-check on Your Build
--------------------------------

sbom-cve-check reads the SBOM that Yocto writes with each image, so a check
takes a minute or two and needs no rebuild:

.. code-block:: bash

   python3 -m venv ~/sbom-venv && . ~/sbom-venv/bin/activate
   pip install 'sbom-cve-check[extra]'
   cd tmp/deploy/images/<machine>
   sbom-cve-check --sbom-path <image>-<machine>.rootfs.spdx.json \
       --export-type yocto-cve-check-manifest --export-path cve-report.json

The first run downloads the NVD and CVE Project databases, a few GB. Open
``cve-report.json`` in the SBOM Vulnerability Finder to sort and filter it.

On Wrynose, add ``OE_FRAGMENTS += "core/yocto/sbom-cve-check"`` to your build
configuration to run the check at the end of every image build. The report is
written next to the image as ``*.rootfs.sbom-cve-check.yocto.json``. That check
uses the CVE databases as of the date pinned in OE-Core, so it does not see
newer CVEs; the standalone command above downloads current data.

The SBOM records which CVEs your recipes patch or ignore when
``SPDX_INCLUDE_VEX`` is ``"current"``, the default on Wrynose. Scarthgap writes
SPDX 2.2 by default; to get an SPDX 3.0 SBOM there, inherit
``create-spdx-3.0`` instead of ``create-spdx``.
To mark a CVE as patched or not applicable, add a patch with a ``CVE:`` tag to
the recipe, or set ``CVE_STATUS[CVE-YYYY-NNNNN] = "<status>: <reason>"``.
