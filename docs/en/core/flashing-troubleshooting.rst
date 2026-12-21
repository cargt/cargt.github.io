.. _flashing-troubleshooting:

Flashing Troubleshooting and Recovery
=====================================

.. rst-class:: cargt-applies-to

**Applies to:** :bdg-primary:`i.MX` :bdg-primary:`STM32MP2`

This page helps when flashing a board does not work, and explains how to
recover a board that no longer boots. For the normal flashing steps, see
:ref:`running-linux`.

.. contents:: On this page
   :local:
   :depth: 1

Serial Download Mode
--------------------

Every Cargt SOM can be flashed over USB, even with an empty or damaged eMMC,
because the processor's boot ROM can load the boot loader over USB into RAM
(serial download mode on i.MX, USB DFU on STM32MP2). The flashing tool then
writes the eMMC from that RAM copy. Nothing on the eMMC needs to work, so a
board without a microSD slot can always be recovered this way.

The boot switches (SW1) on Cargt carriers select the boot mode. From the
SOM quick start guides, for the 00365 carrier:

.. list-table::
   :class: wrap-cells
   :header-rows: 1
   :widths: 40 30 30

   * - Mode
     - i.MX (BOOT1, BOOT0)
     - STM32MP2 (BOOT0, BOOT1)
   * - Flash over USB
     - 0, 1 (USB / serial download)
     - 0, 0 (UART and USB)
   * - Boot from eMMC (default)
     - 1, 0
     - 1, 0
   * - Boot from microSD
     - 1, 1
     - 0, 1

Note that the i.MX and STM32MP2 guides list the two switches in opposite
order. Change the switches with the power off, and set them back to eMMC
after flashing. The quick start guides are linked from each SOM's page in
the :doc:`index`.

On a custom carrier, bring the SOM's boot-mode pins (``BOOT_SEL`` on OSM
SOMs) out to switches, jumpers or test points, so that you can always reach
serial download mode. A board whose boot loader still runs can also enter
UUU's fastboot mode from U-Boot; see :ref:`uuu-from-environment`. That
does not help when the boot loader itself is damaged.

i.MX: UUU
---------

Use a Recent UUU
~~~~~~~~~~~~~~~~

UUU only talks to processors it knows. An older version waits forever for a
board it does not recognise. The first version that knows each processor's
boot ROM:

.. list-table::
   :class: wrap-cells
   :header-rows: 1
   :widths: 30 25 45

   * - Processor
     - Minimum UUU
     - USB ID in serial download mode
   * - i.MX 8M Plus
     - any 1.4 or later
     - ``1fc9:0146``
   * - i.MX 93
     - 1.4.243
     - ``1fc9:014e``
   * - i.MX 91
     - 1.5.177
     - ``1fc9:0159``
   * - i.MX 95
     - 1.5.141
     - ``1fc9:015d`` (``1fc9:015c`` needs 1.5.181)

Use the newest release from the
`UUU releases page <https://github.com/nxp-imx/mfgtools/releases>`__. The
first line UUU prints is its version:

.. code-block:: text

   $ uuu -lsusb
   uuu (Universal Update Utility) for nxp imx chips -- libuuu_1.5.233-0-g79ce7d2

   Connected Known USB Devices
           Path     Chip    Pro     Vid     Pid     BcdVersion      Serial_no
           ====================================================================

With nothing listed, as here, UUU sees no board it can flash.

.. _uuu-wait-for-device:

"Wait for Known USB Device Appear..."
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

UUU prints this and waits when it cannot find a board it knows:

.. code-block:: text

   $ uuu -b emmc_all imx-boot.tagged <image>.wic.zst
   uuu (Universal Update Utility) for nxp imx chips -- libuuu_1.5.233-0-g79ce7d2
   Wait for Known USB Device Appear...

Work through these checks in order:

1. **Is the board in serial download mode?** Check the boot switches (see
   above), and power the board off and on after changing them.

2. **Does the host see the board on USB?** On Linux, run ``lsusb`` and look
   for vendor ``1fc9`` (NXP):

   .. code-block:: text

      $ lsusb | grep 1fc9
      Bus 001 Device 099: ID 1fc9:0159 NXP Semiconductors OO Blank 91

   This is an i.MX 91 00363 on the 00365 carrier in serial download mode;
   the USB ID tells you which processor it is (see the table above). If
   nothing with ``1fc9`` appears, the problem is the connection: use a
   USB cable that carries data (some charging cables do not), connect it to
   the carrier's USB download port as shown in the quick start guide, and
   try another port on the host, without a hub.

3. **Is UUU new enough?** If ``lsusb`` shows the board but ``uuu -lsusb``
   does not list it, the processor's USB ID is missing from your UUU (see
   the table above). Install a newer UUU.

4. **Linux permissions.** If ``uuu -lsusb`` lists the board only when run
   with ``sudo``, install UUU's udev rules, then unplug and reconnect the
   board:

   .. code-block:: bash

      sudo sh -c "uuu -udev > /etc/udev/rules.d/70-uuu.rules"
      sudo udevadm control --reload

   The rules list the USB IDs that this version of UUU knows, so run these
   commands again after updating UUU.

Once the board is found, ``uuu -lsusb`` lists it with its processor and the
protocol it is using. The same i.MX 91 board, in the boot ROM (``SDPS:``):

.. code-block:: text

   $ uuu -lsusb
   uuu (Universal Update Utility) for nxp imx chips -- libuuu_1.5.233-0-g79ce7d2

   Connected Known USB Devices
           Path     Chip    Pro     Vid     Pid     BcdVersion      Serial_no
           ====================================================================
           1:5      MX91    SDPS:   0x1FC9  0x0159   0x0001         <serial>

Once U-Boot's fastboot is running, the board is listed as ``FB:``
(``1fc9:0152``) instead, as in the example in :ref:`running-linux`.

.. _uuu-imx95:

The i.MX 95
~~~~~~~~~~~

On the i.MX 95, ``uuu imx-boot`` and the built-in ``-b`` scripts stop after
the boot ROM stage. Load the boot loader into RAM with the explicit script
in :ref:`running-linux` instead. A complete procedure for flashing the eMMC
of an i.MX 95 00414 over USB is not documented yet; contact Cargt if you
need to recover one.

.. _uuu-stops-partway:

Flashing Stops Partway
~~~~~~~~~~~~~~~~~~~~~~

If UUU stops with an error partway through, power the board off and on with
the boot switches still on serial download, and run the same command again:
UUU starts again from the boot ROM and rewrites everything. ``-v`` prints each step, and ``-l <file>`` saves a log to send to
Cargt.

When flashing several boards at once from a host with little memory, UUU
can run out of memory; flash one board at a time with ``-m``, as described
in :ref:`running-linux`.

.. _stm32cubeprog-troubleshooting:

STM32MP2: STM32CubeProgrammer
-----------------------------

STM32MP2 SOMs are flashed with ST's
`STM32CubeProgrammer <https://www.st.com/en/development-tools/stm32cubeprog.html>`__
over USB, using a flash layout (``.tsv``) file that lists the partitions and
the file for each.

1. **Install STM32CubeProgrammer** from ST. On Linux, also install its udev
   rules so it can use the USB port without ``sudo``:

   .. code-block:: bash

      sudo apt-get install libusb-1.0-0
      cd <STM32CubeProgrammer install directory>/Drivers/rules
      sudo cp *.* /etc/udev/rules.d/

   On Windows, run ``STM32 Bootloader.bat`` from the ``Drivers/DFU_Driver``
   folder of the installation to install the USB DFU driver.

2. **Download the image directory** for your machine from the
   `Cargt image repository <https://yocto.cargt.com/images>`__, for example
   ``scarthgap/stm32mp25-cargt-00395-02-00365/``. The flash layout refers to
   files in the ``arm-trusted-firmware/``, ``fip/`` and other directories
   next to it, so keep the directory structure.

3. **Put the board in USB mode:** with the power off, set the boot switches
   to UART and USB (see `Serial Download Mode`_), connect the carrier's USB
   port to the host, and power on.

4. **Check the connection:**

   .. code-block:: bash

      STM32_Programmer_CLI -l usb

   The board appears under ``DFU Interface``. From an STM32MP257F 00395-02
   on the 00365 carrier:

   .. code-block:: text

      $ STM32_Programmer_CLI -l usb
      ...
      =====  DFU Interface   =====
      Total number of available STM32 device in DFU mode: 1
        Device Index           : USB1
        USB Bus Number         : 005
        USB Address Number     : 001
        Product ID             : DFU in HS Mode @Device ID /0x505, @Revision ID /0x2000
        Serial number          : <serial>
        Firmware version       : 0x0110
        Device ID              : 0x0505

   ``lsusb`` shows it as ``0483:df11 STMicroelectronics STM Device in DFU
   Mode``. With no board in USB mode, the tool prints ``No STM32 device in
   DFU mode connected``.

5. **Flash the eMMC.** From the image directory, pass the path to the flash
   layout:

   .. code-block:: bash

      cd stm32mp25-cargt-00395-02-00365
      STM32_Programmer_CLI -c port=usb1 \
          -w flashlayout_cargt-image-dev/optee/FlashLayout_emmc_stm32mp257f-cargt-00395-02-00365-optee.tsv

   Use this ``optee`` layout without a display suffix: it is the only one
   with the A/B partitions that RAUC updates need (see
   :ref:`running-linux`).

   The tool first loads TF-A and U-Boot into RAM, waits for U-Boot's
   programming service to connect over USB, and then writes each partition.
   On a 00395-02 it took about 16 minutes, 14 of them for the root file
   system. It ends with:

   .. code-block:: text

      Flashing service completed successfully

   .. note::

      On the first attempt, the 00395-02 took about 35 seconds to reconnect
      after loading U-Boot, longer than the tool waits, and the tool stopped
      with:

      .. code-block:: text

         Error: Unable to reconnect the target device: time out expired
         Error: Start Operation failed at Flashlayout partition
         Error: TSV flashing service failed

      The board was still running the programming service, so running the
      same command again, without power-cycling, continued and completed
      the flash.

6. **Boot from eMMC:** power off, set the boot switches back to eMMC, and
   power on.

If ``STM32_Programmer_CLI -l usb`` does not list the board, check the boot
switches, the cable and the udev rules or Windows driver, as for UUU above.

On our lab hosts DFU wrote between about 60 KB/s and 2 MB/s. To write the
large file systems much faster over fastboot, see :ref:`stm32-fastboot` for
the scripted method and :ref:`stm32mp2-fastboot` to flash partitions by hand.

.. _stm32-fastboot:

STM32MP2: Faster Flashing with PRG-TOOLBOX
------------------------------------------

STM32CubeProgrammer writes every partition over USB DFU, which takes about
16 minutes for a 00395-02 (see above). ST's PRG-TOOLBOX tools use the same
flash layout files but write the large file systems over the fastboot
protocol, which is much faster. Cargt's production line flashes the
file systems in about a minute this way. This is the method for programming
many boards.

It works in two stages:

1. ``PRG-TOOLBOX-DFU`` loads TF-A and a U-Boot built for fastboot into the
   board's RAM over DFU. The board then restarts as a fastboot device.
2. ``PRG-TOOLBOX-FB`` writes the partitions from the flash layout over
   fastboot.

Each image directory has a layout for each stage. For the 00395-02:

- ``flashlayout_cargt-image-dev/fastboot/FlashLayout_emmc_stm32mp257f-cargt-00395-02-00365-fastboot.tsv``
  for stage 1
- ``flashlayout_cargt-image-dev/optee/FlashLayout_emmc_stm32mp257f-cargt-00395-02-00365-optee.tsv``
  for stage 2, the same A/B layout as for STM32CubeProgrammer

Install the Tools
~~~~~~~~~~~~~~~~~

On a Linux host, install the build dependencies and ``dfu-util``, then build
both tools from ST's repositories
(`STM32PRG-TOOLBOX-FB <https://github.com/STMicroelectronics/STM32PRG-TOOLBOX-FB>`__
and `STM32PRG-TOOLBOX-DFU <https://github.com/STMicroelectronics/STM32PRG-TOOLBOX-DFU>`__):

.. code-block:: bash

   sudo apt update
   sudo apt install qtbase5-dev qt5-qmake qttools5-dev-tools build-essential dfu-util

   git clone https://github.com/STMicroelectronics/STM32PRG-TOOLBOX-FB.git
   cd STM32PRG-TOOLBOX-FB
   make
   sudo cp rules/* /etc/udev/rules.d/
   cd ..

   git clone https://github.com/STMicroelectronics/STM32PRG-TOOLBOX-DFU.git
   cd STM32PRG-TOOLBOX-DFU
   make
   cd ..

Flash a Board
~~~~~~~~~~~~~

1. Put the board in USB mode, as for STM32CubeProgrammer above.
2. From the image directory, add both tools to ``PATH`` and copy the
   ``fastboot`` program that comes with PRG-TOOLBOX-FB next to the layouts:

   .. code-block:: bash

      export PATH="<path>/STM32PRG-TOOLBOX-FB:<path>/STM32PRG-TOOLBOX-DFU:$PATH"
      cd stm32mp25-cargt-00395-02-00365
      cp <path>/STM32PRG-TOOLBOX-FB/fastboot/Linux/fastboot .

3. Run both stages:

   .. code-block:: bash

      PRG-TOOLBOX-DFU -d flashlayout_cargt-image-dev/fastboot/FlashLayout_emmc_stm32mp257f-cargt-00395-02-00365-fastboot.tsv
      PRG-TOOLBOX-FB -d flashlayout_cargt-image-dev/optee/FlashLayout_emmc_stm32mp257f-cargt-00395-02-00365-optee.tsv

   With several boards connected, add ``--serial <serial>`` to both commands
   (``PRG-TOOLBOX-DFU --list`` shows the serial numbers).

4. Before you power off, restore the eMMC boot configuration (see the next
   section). Then set the boot switches back to eMMC and power on.

.. _stm32-fastboot-bootconfig:

A Blank Board Doesn't Boot Unless You Restore the Boot Configuration
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

On a board that has never been programmed with STM32CubeProgrammer, the two
commands above write every partition without an error, and the board still
does not boot from the eMMC or the SD card. If you program the same board with
STM32CubeProgrammer once, it boots, and later PRG-TOOLBOX updates keep it
booting.

Cargt traced this to the eMMC boot configuration. PRG-TOOLBOX-FB lays down
the partition table with U-Boot's ``gpt write``, and Cargt found that this
leaves the eMMC's boot partition registers wrong. The board must boot from
eMMC boot partition 2, which holds a copy of TF-A (``fsbla2`` in the layout).
The value that works is ``PARTITION_CONFIG`` = ``0x50`` (boot acknowledge
on, boot from boot partition 2, user area accessed) with the default boot bus
conditions.

Set it while the board is still in fastboot, right after
``PRG-TOOLBOX-FB`` finishes:

.. code-block:: bash

   ./fastboot -s <serial> oem partconf:1 2
   ./fastboot -s <serial> oem bootbus:0 0 0

These are U-Boot's fastboot ``oem`` commands for ``mmc partconf 1 1 2 0`` and
``mmc bootbus 1 0 0 0``. To set or check the value from the U-Boot prompt
instead, for example on a board that is already flashed, run those two
commands there. ``mmc partconf 1`` prints the current settings, which should
show ``BOOT_PARTITION_ENABLE: 0x2``. The setting persists, so you only need
it once per board; later PRG-TOOLBOX updates that don't recreate the
partition table leave it alone.

.. note::

   Fastboot sessions with the bundled ``fastboot`` program can fail when
   several boards flash at once, because they race while the USB devices
   enumerate. When you script production flashing, run the stage 2 commands
   for one board at a time. Stage 1 can run for several boards in
   parallel. After stage 1, wait for the board to show up as USB device
   ``0483:0afb`` (``lsusb``) before you start stage 2.

Cargt uses this method for the 00395 boards. The commands above were not
re-run on a board for this page.

.. _stm32mp2-fastboot:

STM32MP2: Flashing Partitions by Hand with U-Boot Fastboot
----------------------------------------------------------

:ref:`stm32-fastboot` writes the whole flash layout with two commands. This
section runs the same fastboot transfer by hand, partition by partition,
which helps when you only need to rewrite some partitions or want to see
each step.

STM32CubeProgrammer writes every partition over USB DFU, and DFU is slow for
large partitions. On our lab hosts it ran between about 60 KB/s and 2 MB/s,
depending on the host and the USB setup. On a 00395-02 the root file system
alone took 14 minutes (see :ref:`stm32cubeprog-troubleshooting`), and a
larger image can take hours.

U-Boot on the STM32MP2 can also act as a fastboot device, which is much
faster. The Cargt lab uses both: DFU for the small boot partitions, and
fastboot for the large file systems. On a 00395-01, fastboot wrote a 1.7 GB
root file system, the vendor file system and the user file system in 72
seconds.

What goes over which interface:

.. list-table::
   :class: wrap-cells
   :header-rows: 1
   :widths: 30 25 45

   * - Partition (name in the flash layout)
     - Interface
     - Why
   * - TF-A BL2 in the eMMC boot partitions (``fsbla1``, ``fsbla2``)
     - DFU, or fastboot as ``mmc1boot0`` and ``mmc1boot1``
     - Small. A new board needs it before it can boot from eMMC.
   * - FWU metadata (``metadata1``, ``metadata2``) and the FIP
       (``fip-a``)
     - DFU or fastboot
     - Small. The FIP holds U-Boot and OP-TEE.
   * - ``bootfs-a``, ``vendorfs-a``, ``rootfs-a``, ``userfs``
     - Fastboot
     - Large. This is where the time goes.

The ``-b`` partitions of the A/B layout stay empty; RAUC fills them with the
first update (see :doc:`rauc-ota-updates`).

Release and Board Status
~~~~~~~~~~~~~~~~~~~~~~~~

The steps below were checked on these releases. The partition names and file
names come from the flash layout of the image you flash, so open that file
and use its names.

.. list-table::
   :class: wrap-cells
   :header-rows: 1
   :widths: 25 25 50

   * - Release and board
     - Date
     - Checked
   * - scarthgap, 00395-01 on the 00365
     - Nov 11, 2026
     - DFU stage, ``fastboot usb 0`` at the U-Boot prompt, then
       ``vendorfs-a``, ``rootfs-a`` and ``userfs``; the board booted RAUC
       slot A.
   * - wrynose, 00395-01 on the 00365
     - Nov 24, 2026
     - ``rootfs-a`` and ``userfs`` over fastboot.
   * - wrynose, 00395-01 on the 00365
     - Dec 11, 2026
     - The whole of Route 2: ``PRG-TOOLBOX-DFU`` started fastboot in 13
       seconds, then the boot partitions and ``bootfs-a``, ``vendorfs-a``,
       ``rootfs-a`` (1.6 GB) and ``userfs`` were written in 68 seconds. The
       board booted RAUC slot A with the new image.
   * - wrynose, 00395-02 on the 00365
     - Dec 11, 2026
     - Loading U-Boot in fastboot mode with ``PRG-TOOLBOX-DFU``, then
       ``fip-a``, ``metadata1``, ``metadata2``, ``mmc1boot0`` and
       ``mmc1boot1``; the board booted from eMMC.

Not checked: Route 1 on wrynose, SD card layouts, and a board whose eMMC has
no partition table yet. These steps start from a board that
already ran a Cargt A/B image, so the partition table exists. For a blank
board, see :ref:`stm32-fastboot-bootconfig`.

Before You Start
~~~~~~~~~~~~~~~~

- Install ``fastboot``. On Debian and Ubuntu, the ``fastboot`` package.
- Use the image directory and flash layout for your ``MACHINE``, as in
  :ref:`stm32cubeprog-troubleshooting`. The A/B ``optee`` layout and the
  ``fastboot`` layout list the same partitions; the ``fastboot`` layout's
  first rows load a U-Boot built with fastboot support.
- Always pass the board's serial number to ``fastboot`` with ``-s``.
  Other fastboot devices on the same host, such as Android boards, answer
  ``fastboot`` commands too. The serial number is the same one that
  ``STM32_Programmer_CLI -l usb`` shows.
- A serial console on the board's debug UART is needed for the first route
  below, and is useful for both.

Route 1: DFU for the Boot Partitions, Then Fastboot
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

1. **Write the boot partitions over DFU.** Put the board in USB mode and
   run ``STM32_Programmer_CLI`` as in steps 3 to 5 of
   :ref:`stm32cubeprog-troubleshooting`, but with a layout that only
   writes the boot partitions: the first three rows (TF-A and FIP for the
   programmer) plus the ``fsbla1``, ``fsbla2``, ``metadata1``,
   ``metadata2`` and ``fip-a`` rows. Leave the file-system rows out, or
   mark them ``PE`` with binary ``none``.

   The tool loads TF-A and U-Boot into RAM first, and that U-Boot writes
   the partitions.

   .. note::

      We checked the console prompt in the next step on a 00395-01 after
      stopping a full-layout run (``Ctrl+C`` on the tool) once it had
      written the boot partitions and ``bootfs-a``. We did not check it
      after a boot-only layout finishes by itself; if the prompt does not
      appear, use Route 2.

2. **Get a U-Boot prompt.** The RAM U-Boot is running its DFU programming
   service. On the serial console, press :kbd:`Ctrl+C`. The prompt is
   ``STM32MP>``:

   .. code-block:: text

      Download done
      STM32MP>

3. **Start fastboot** at that prompt:

   .. code-block:: text

      STM32MP> fastboot usb 0

   The console stays quiet while fastboot runs; it does not accept input
   until you reset the board.

4. **Check that the host sees it.** From the host:

   .. code-block:: bash

      fastboot devices

   A board in fastboot mode appears with its serial number and
   ``fastboot``, and ``lsusb`` shows it as ``0483:0afb``:

   .. code-block:: text

      $ fastboot devices
      <serial>	fastboot

   If the list is empty, check that the carrier's USB port is connected
   and that the console showed no U-Boot error after ``fastboot usb 0``.

5. **Flash the file systems.** From the image directory, use the file
   names from the ``Binary`` column of the flash layout. For example,
   on a 00395-01 (scarthgap):

   .. code-block:: bash

      S=<serial>
      fastboot -s $S flash vendorfs-a <vendorfs image>.ext4
      fastboot -s $S flash rootfs-a   <rootfs image>.ext4
      fastboot -s $S flash userfs     <userfs image>.ext4

   On wrynose, also flash ``bootfs-a`` the same way (checked on Dec 11). Each command prints
   ``OKAY`` for every 32 MB chunk it sends and writes (the buffer is
   ``max-download-size`` 0x02000000), then ``Finished``. A message
   ``Invalid sparse file format at header magic`` before the chunks is
   fastboot's note that the image is a raw file, not an error.

6. **Boot from eMMC.** Power off, set the boot switches back to eMMC (see
   `Serial Download Mode`_), and power on. ``fastboot -s <serial> reboot``
   also resets the board, but we always power-cycled with the switches
   already on eMMC.

Route 2: Load Fastboot U-Boot Over DFU, No Console
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``STM32_Programmer_CLI`` leaves the RAM U-Boot in its DFU programming
service, which is why Route 1 needs the console. ST's ``PRG-TOOLBOX-DFU``
tool loads the same files and then starts fastboot by itself; to install it,
see :ref:`stm32-fastboot`. This is how we flashed a 00395-02 on wrynose on
December 11, 2026.

1. **Make a layout that only loads U-Boot.** It has only the ``-`` rows (the
   RAM-only ones). In the image's ``flashlayout_*/fastboot/`` layout those
   are the first three rows: the ``programmer-usb`` TF-A and the two
   ``fastboot-emmc`` FIPs. Copy them to a new file, for example
   ``FlashLayout_dfu_load_fastboot.tsv``:

   .. code-block:: text

      #Opt	Id	Name	Type	IP	Offset	Binary
      -	0x01	fsbl-boot	Binary	none	0x0	arm-trusted-firmware/tf-a-stm32mp257f-cargt-00395-02-00365-optee-programmer-usb.stm32
      -	0x02	fip-ddr	FIP	none	0x0	fip/fip-stm32mp257f-cargt-00395-02-00365-ddr-fastboot-emmc.bin
      -	0x03	fip-boot	FIP	none	0x0	fip/fip-stm32mp257f-cargt-00395-02-00365-fastboot-emmc.bin

   The columns are separated by tabs.

2. **Put the board in USB mode** (switches as in `Serial Download Mode`_),
   connect the USB cable, and load U-Boot:

   .. code-block:: bash

      PRG-TOOLBOX-DFU --serial <serial> -d FlashLayout_dfu_load_fastboot.tsv

   It ends with ``U-Boot in Fastboot mode is running !``. Nothing was
   written to the eMMC.

3. **Check it:** ``fastboot devices`` lists ``<serial>	fastboot``.
   ``fastboot -s <serial> getvar all`` reports ``product: stm32mp2`` and
   the U-Boot version.

4. **Flash with the names in the layout.** The boot partitions work here
   too; the BL2 goes to both eMMC boot partitions, named ``mmc1boot0`` and
   ``mmc1boot1`` in U-Boot's fastboot configuration:

   .. code-block:: bash

      F="fastboot -s <serial>"
      $F flash fip-a      fip/fip-stm32mp257f-cargt-00395-02-00365-optee-emmc.bin
      $F flash metadata1  metadata/metadata.bin
      $F flash metadata2  metadata/metadata.bin
      $F flash mmc1boot0  arm-trusted-firmware/tf-a-stm32mp257f-cargt-00395-02-00365-optee-emmc.stm32
      $F flash mmc1boot1  arm-trusted-firmware/tf-a-stm32mp257f-cargt-00395-02-00365-optee-emmc.stm32

   Then flash the file systems as in step 5 of Route 1. The U-Boot log
   prints ``configured EMMC_BOOT2 for boot`` after the last boot-partition
   write, so the board still boots from the same eMMC boot partition as
   before.

   ``fastboot getvar partition-size:mmc1boot0`` answers
   ``invalid partition or device``, but ``fastboot flash mmc1boot0`` works.
   Use ``getvar partition-size:<name>`` for the GPT partitions only.

5. **Boot from eMMC:** power off, set the switches to eMMC, and power on.

Troubleshooting
~~~~~~~~~~~~~~~

``fastboot devices`` is empty
   The board is not in fastboot. Check the console for a U-Boot error after
   ``fastboot usb 0``, and repeat the DFU stage.

``fastboot flash`` answers ``invalid partition or device``
   The name is not in the partition table. Use the ``Name`` column of the
   flash layout, and run ``fastboot -s <serial> getvar partition-size:<name>``
   to check a GPT partition. The eMMC boot partitions are the exception
   described in Route 2.

The board does not boot after the file systems are written
   Check that the switches are on eMMC and that the boot partitions were
   written (``fip-a``, the metadata, and both BL2 copies). On a board that
   was never programmed with STM32CubeProgrammer, also set the eMMC boot
   configuration; see :ref:`stm32-fastboot-bootconfig`.
