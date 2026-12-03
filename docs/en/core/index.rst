Product Catalog
=================

SOMs
----

.. grid:: 1 2 2 2
    :gutter: 3

    .. grid-item-card:: By Processor
        :link: catalog/by-processor
        :link-type: doc

        Browse SOMs grouped by processor (i.MX 8M Plus, i.MX 91, i.MX 93, i.MX 95,
        STM32MP2).

    .. grid-item-card:: By Form Factor
        :link: catalog/by-form-factor
        :link-type: doc

        Browse SOMs grouped by form factor (OSM-L, SODIMM, LGA).

.. toctree::
    :maxdepth: 1

    catalog/by-processor
    catalog/by-form-factor
    catalog/soms/index

Carrier Boards
--------------

.. grid:: 1 2 2 3
    :gutter: 3

    .. grid-item-card:: 00326 – SODIMM Carrier Board
        :link: /core/catalog/carrier-boards/00326-sodimm-carrier
        :link-type: doc

        Supports 1 SOM

    .. grid-item-card:: 00406 – LGA Carrier Board
        :link: /core/catalog/carrier-boards/00406-lga-carrier
        :link-type: doc

        Supports 1 SOM

    .. grid-item-card:: 00365 – OSM-L Carrier Board
        :link: /core/catalog/carrier-boards/00365-osml-carrier
        :link-type: doc

        Supports 5 SOMs

    .. grid-item-card:: 00428 – OSM-L Carrier Board
        :link: /core/catalog/carrier-boards/00428-osml-carrier
        :link-type: doc

        Supports 2 SOMs

.. toctree::
    :maxdepth: 1

    catalog/carrier-boards/index

Camera Modules
--------------

Cargt camera modules are 25 x 25 mm boards with an M12 lens mount and a
30-pin board-to-board connector carrying 4-lane MIPI CSI-2. For other
cameras tested on Cargt boards, see :doc:`cameras`.

.. grid:: 1 2 2 3
    :gutter: 3

    .. grid-item-card:: 00429 – OS08A20 8 MP Camera
        :link: /core/catalog/camera-modules/00429-os08a20
        :link-type: doc

        Color, 3840 x 2160, near-infrared boost

    .. grid-item-card:: 00447 – VB1943 5 MP RGB-IR Camera
        :link: /core/catalog/camera-modules/00447-vb1943-vb5943
        :link-type: doc

        Color and near-infrared, global shutter

    .. grid-item-card:: 00447 – VB5943 5 MP Mono Camera
        :link: /core/catalog/camera-modules/00447-vb1943-vb5943
        :link-type: doc

        Monochrome to 940 nm, global shutter

.. toctree::
    :maxdepth: 1

    catalog/camera-modules/index

Displays
--------

Cargt sells LVDS, MIPI-DSI and SPI touchscreen displays for its carrier boards. See
:doc:`displays` for photos, wiring and device tree selection.

Other Supported Boards
----------------------

The Cargt i.MX BSP also builds for the NXP FRDM i.MX 95
development board (machine ``imx95-15x15-lpddr4x-frdm``), which is useful for
evaluating software before Cargt hardware is available:
`wrynose images <https://yocto.cargt.com/images/wrynose/imx95-15x15-lpddr4x-frdm/>`__,
`real-time images <https://yocto.cargt.com/images/wrynose-rt/imx95-15x15-lpddr4x-frdm/>`__.

.. tip::

   The FRDM-IMX95's debug USB-C port (a WCH CH344 USB serial chip) has no
   Rd pull-down resistors, so it does not connect through a USB-C to USB-C
   cable on any host. Use a USB-A to USB-C cable, or a USB-C to USB-A
   adapter on the PC side. The Linux console is the first port, interface
   00 (usually ``/dev/ttyACM0`` on a Linux PC), at 115200 baud.

Thermal Characterization
------------------------

Will your product need a heatsink? :doc:`thermal-characterization` gives the
warmest air each Cargt SOM can run in for a range of loads, CPU frequency caps
and cooling options, in open air and in a sealed enclosure. Results are
available for the 00414 i.MX 95, the 00377 i.MX 8M Plus, the 00363
i.MX 93 and i.MX 91 and the 00395 STM32MP257F.
