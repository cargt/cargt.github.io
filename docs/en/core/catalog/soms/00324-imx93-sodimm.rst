.. _00324:

00324 — i.MX 93 SODIMM
=======================

.. list-table::
   :widths: 20 80

   * - Vendor
     - NXP
   * - Processor
     - i.MX 93
   * - Form Factor
     - SODIMM
   * - Wireless Module
     - None

.. thumbnail:: /_static/images/photos/soms/00324-1.png
   :group: 00324
   :width: 30%
   :title: 00324 i.MX 93 SODIMM - angled

.. thumbnail:: /_static/images/photos/soms/00324-2.png
   :group: 00324
   :width: 30%
   :title: 00324 i.MX 93 SODIMM - front

.. thumbnail:: /_static/images/photos/soms/00324-3.png
   :group: 00324
   :width: 30%
   :title: 00324 i.MX 93 SODIMM - back

.. thumbnail:: /_static/images/photos/soms/00324-on-00326.jpg
   :group: 00324
   :width: 30%
   :title: 00324 i.MX 93 SODIMM on the 00326 carrier

Software Releases
------------------

See :doc:`/core/releases` for every release and ``MACHINE`` side by side, and
`yocto.cargt.com <https://yocto.cargt.com>`__ for the images and packages.
**wrynose** is recommended for new designs; **scarthgap** remains available for existing designs already qualified on it.

.. grid:: 1 2 2 2
    :gutter: 2

    .. grid-item-card:: Yocto

        scarthgap (kernel 6.6.36)

        :bdg-secondary:`Existing designs`

    .. grid-item-card:: Yocto

        wrynose (kernel 6.18.20)

        :bdg-success:`New designs`

.. list-table::
   :header-rows: 1
   :widths: 25 25 25 25

   * - Release
     - Packages
     - Pre-built Images
     - Status
   * - scarthgap (kernel 6.6.36) :bdg-secondary:`Existing designs`
     - `Packages <https://yocto.cargt.com/linux-imx/scarthgap/imx93_cargt_00324_00326/>`__
     - `Images <https://yocto.cargt.com/images/scarthgap/imx93-cargt-00324-00326/>`__
     - Available
   * - wrynose (kernel 6.18.20) :bdg-success:`New designs`
     - `Packages <https://yocto.cargt.com/linux-imx/wrynose/imx93_cargt_00324_00326/>`__
     - `Images <https://yocto.cargt.com/images/wrynose/imx93-cargt-00324-00326/>`__
     - Available

**Tested:** with wrynose on the 00326 carrier: flashing eMMC, booting, networking,
and a full SWUpdate update (October 2026).

Source Code
------------

- `imx_manifest <https://github.com/cargt/imx_manifest>`__ - Yocto repo manifest
- `meta-imx-cargt <https://github.com/cargt/meta-imx-cargt>`__ - Cargt BSP layer


Compatible Carrier Boards
--------------------------

- :doc:`/core/catalog/carrier-boards/00326-sodimm-carrier`
