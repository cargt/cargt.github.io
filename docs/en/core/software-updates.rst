.. _software-updates:

Software Updates
================

.. rst-class:: cargt-applies-to

**Applies to:** :bdg-primary:`i.MX` :bdg-primary:`STM32MP2`

Cargt i.MX designs use SWUpdate. Cargt STM32MP2 00395 designs use RAUC A/B updates.

.. _Cargt Package Repository Images: https://yocto.cargt.com/images

.. _swupdate:

SWUpdate
--------

How It Works
~~~~~~~~~~~~

Cargt i.MX images use the A/B root partition layout described in
:doc:`storage`: two identical root partitions and a ``data`` partition. The
board runs from one root partition while an update is written to the other.

A ``.swu`` file is a CPIO archive with four parts:

- ``sw-description``, which names the machine the update is for, lists
  its contents and gives the SHA-256 checksum of each file
- the root file system as ``<image>-<machine>.rootfs.tar.zst``
- ``update.sh``, a post-install script
- ``update-machine.sh``, a step for one machine that ``update.sh`` runs; on
  most machines it does nothing

SWUpdate checks that the ``.swu`` matches the board's machine name and
hardware revision, then writes the root file system archive to
``/data/swupdate/update.tar.zst``. ``update.sh`` then:

1. Reads the running root partition from ``root=`` in ``/proc/cmdline``.
2. Checks what the U-Boot environment alone can rule out (see
   `Checks Before the Switch`_), before touching the other root partition.
3. Unmounts the other root partition (``1`` becomes ``2``, ``2`` becomes
   ``1``) everywhere it is mounted, and formats it as ext4.
4. Extracts the archive into it.
5. Runs ``update-machine.sh``.
6. Checks that the new root file system has the kernel and device tree that
   U-Boot will load.
7. Sets ``mmcpart`` to the new partition and starts a trial boot of it
   (see :ref:`swupdate-rollback`), in one write to the U-Boot environment.

On the i.MX 93 00363 on the 00428 carrier, ``update-machine.sh`` moves
``fdtfile`` from the device tree without a display to the 5.5" display's
device tree, if the board was still using the former.

The new root file system runs after the next reboot. The script logs each
step to ``/data/swupdate/log.txt``. If any step fails, the update is
reported as failed and the U-Boot environment is not changed.

On the wrynose branch, SWUpdate keeps its temporary files and its sockets in
``/run/swupdate`` instead of ``/tmp``. Any user can write to ``/tmp``, so
another user could plant a file or symbolic link there before SWUpdate
extracts ``sw-description`` and ``update.sh``; ``/run/swupdate`` belongs to
root and no other user can write to it. The control and progress sockets
are ``/run/swupdate/sockinstctrl`` and ``/run/swupdate/swupdateprog``, and
``swupdate.socket`` listens on the same paths, so the web interface,
``swupdate-client`` and ``swupdate-progress`` need no change. systemd
creates the directory at boot. Only ``update.sh`` and ``update-machine.sh``
are extracted there, because the root file system archive goes straight to
``/data/swupdate``. The log in `An Update, Step by Step`_ shows
``update.sh`` running from ``/tmp/scripts``; on this branch it runs from
``/run/swupdate`` instead.

An image without systemd has to create ``/run/swupdate`` another way, or
SWUpdate exits at start because it cannot create its sockets.

Checks Before the Switch
~~~~~~~~~~~~~~~~~~~~~~~~

``update.sh`` refuses an update that the board could not boot, and says why
in the SWUpdate output and in ``/data/swupdate/log.txt``. It changes the
U-Boot environment only after these checks pass.

- **The new root file system must have the kernel and device tree.** U-Boot
  loads the file named by ``image`` and the one named by ``fdtfile`` from
  the root partition it boots. If either is missing from the new root file
  system, for example because ``fdtfile`` names a device tree variant the
  new image doesn't build, the update fails with ``no kernel ... in the new
  rootfs`` or ``no devicetree ... in the new rootfs``. The message lists a
  few of the device trees the new image does have. Without this check the
  trial boot would fall back at once, or, on an image without the trial boot
  script, the board would have nothing to boot.
- **The device tree can change with the update.** To move a board to
  another device tree, set ``CARGT_FDTFILE=<name>`` in the environment of a
  ``swupdate`` run from a shell. It has the same form as ``fdtfile`` (for
  example ``boot/imx91-cargt-00363-00365.dtb``) and must exist in both root
  partitions, so the board can still fall back to the running one. Surrounding
  double quotes, as in the default U-Boot environment of NXP's i.MX 95
  boards, are accepted. A ``.swu`` installed from the web interface, hawkBit
  or ``swupdate.service`` can't set it. On a machine whose
  ``update-machine.sh`` asks for a device tree, as on the 00428 carrier, the
  request is used only if the running root file system also has that file.
- **The other root partition must not be in use.** It is unmounted in every
  mount namespace that holds it, using ``nsenter`` for mounts in other
  namespaces. If it is still busy, the update fails and names the mount or
  the process that holds it.
- **The update is refused while the running partition is on trial.** See the
  note under :ref:`swupdate-rollback`.
- **The boot partition number is only ever written as 1 or 2.** ``update.sh``
  refuses to set ``mmcpart``, or the variable that U-Boot copies into it
  after a failed trial, to anything else, including an empty value. See the
  warning in :ref:`u-boot-environment`.

A board with ``sec_boot=yes`` boots a signed container, not these files, so
the kernel and device tree checks do not apply to it.

The A/B root partitions are not automounted. ``cargt-ab-no-automount.service``
lists both partitions of the boot disk, when they hold ext4 file systems, in
the ignore list of udev's automount rule at the start of each boot. The data
partition, partition 3, is listed too, when it is ext4 with the label
``data``, so it is mounted only at ``/data``. A process in its own mount
namespace therefore no longer ends up holding a copy of a second mount of
the same files. A USB stick, or an SD card in an eMMC-booted board, is still
automounted. This applies only when ``root=`` names partition 1 or 2 of the
boot disk; with any other root, as on an NFS boot, the rule is left as it is.

.. _swupdate-rollback:

Trial Boot and Automatic Rollback
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A new root file system runs on trial until it has booted properly. If it
doesn't get there, the board goes back to the previous root partition by
itself, without a console.

- **U-Boot counts the trial boots.** ``update.sh`` sets
  ``upgrade_available=1``, ``bootcount=0`` and ``bootlimit=3``, and points
  ``bootcmd`` at a short script, ``cargt_ab_bootcmd``. On each boot with
  ``upgrade_available=1`` the script adds 1 to ``bootcount``. Once
  ``bootcount`` passes ``bootlimit``, it switches ``mmcpart`` back to the
  previous partition (``cargt_ab_good``) and boots that. If the new
  partition has no kernel or device tree, it switches back at once. The
  variable names are the ones U-Boot's own boot counter uses.
- **Linux marks a good boot.** ``cargt-ab-commit.service`` runs after
  ``multi-user.target``. If ``swupdate.service`` is active, it sets
  ``upgrade_available=0`` and ``bootcount=0``. From then on, the new
  partition is the one the board keeps.
- **A trial boot that doesn't finish is restarted.**
  ``cargt-ab-deadline.timer`` reboots a trial boot that isn't marked good
  10 minutes after boot, so a hung boot counts as a failed one. A kernel
  panic reboots after 10 s, and the watchdog (``RuntimeWatchdogSec=30s``)
  resets a board whose kernel or systemd stops. Each of these counts as a
  failed trial boot.

With ``bootlimit=3``, a new root file system that never boots properly
falls back on the fourth boot. Outside a trial, U-Boot never writes its
environment.

If the environment has no ``script`` variable, ``update.sh`` also sets
``script=boot.scr``. Without it, U-Boot looks for the boot script under the
name in ``bootfile``, which a network boot sets and ``saveenv`` keeps. The
board then fails to run that file as a script and stops at the U-Boot
prompt on every boot. The serial console shows:

.. code-block:: text

   Running BSP bootcmd ...
   71919 bytes read in 2 ms (34.3 MiB/s)
   Running bootscript from mmc ...
   ## Executing script at 90400000
   Bad FIT image format
   u-boot=>

To recover such a board at the U-Boot prompt, clear ``bootfile`` and set
``script``:

.. code-block:: text

   setenv bootfile
   setenv script boot.scr
   saveenv
   boot

This was tested on each of these boards. Each one recovered by itself from
a root file system with no init (a kernel panic), from one that hung before
``multi-user.target``, and from one with no kernel. Each also marked a good
update as good:

.. list-table::
   :header-rows: 1

   * - SOM
     - Carrier
   * - i.MX 93 00363
     - 00428 and 00365
   * - i.MX 91 00363
     - 00365
   * - i.MX 93 00359
     - 00406
   * - i.MX 95 00414
     - 00365
   * - i.MX 8M Plus 00377
     - 00365

The script lives in the U-Boot environment, so it works with the U-Boot
already on a board: SWUpdate updates only the root file system. A root
file system without ``cargt-ab-boot`` (an image built before it was added)
is switched to outright, as before, because nothing in it would mark the
trial boot good.

To check the state, run ``cargt-ab-boot status``. This is an i.MX 93 00363
on the 00428 carrier, after an update to partition 2 was marked good:

.. code-block:: text

   root@imx93-cargt-00363-00428:~# /usr/libexec/cargt-ab-boot status
   booted slot:       2
   mmcpart:           2
   upgrade_available: 0
   bootcount:         0/3
   fallback slot:     1
   last result:       committed-2

``cargt_ab_status`` is one of ``trial-<partition>``,
``committed-<partition>`` or ``rolled-back-from-<partition>``.

To add your own checks before a trial boot is marked good, put executables
in ``/etc/cargt-ab-boot/commit.d/``. A check that exits non-zero leaves the
trial uncommitted. Units that must be active are listed in
``CARGT_AB_REQUIRED_UNITS`` in ``/etc/default/cargt-ab-boot``. To change
the 10-minute deadline, add a drop-in for ``cargt-ab-deadline.timer`` with
a new ``OnBootSec=``.

.. note::

   ``update.sh`` refuses to install while the running partition is still
   on trial (``upgrade_available=1``). Otherwise it would overwrite the
   partition the board falls back to. Wait until the boot is marked good.

Four limits remain:

- **The environment has one copy.** A power cut while it is being written
  (at the end of an update, once per trial boot, and when the boot is
  marked good) can corrupt it. U-Boot then starts from its built-in
  defaults, which boot partition 1 with no trial. Outside an update the
  environment is not written.
- **U-Boot doesn't start the watchdog.** A hang after U-Boot and before
  systemd starts (a kernel that stops without a panic) waits for a power
  cycle. The power cycle still counts as a failed trial boot.
- **A new U-Boot doesn't replace a saved environment.** ``update.sh``
  saves the board's original boot command once, in
  ``cargt_ab_bootcmd_orig``. If you flash a new U-Boot but keep the
  environment, the board keeps running the saved commands, not the new
  U-Boot's defaults. That's true of every variable in a kept environment,
  not only these. Clear the environment when you flash a new U-Boot.
- **root= must name partition 1 or 2.** ``update.sh`` and ``cargt-ab-boot``
  find the running partition from a ``root=/dev/<disk>p1`` or ``p2``
  kernel argument, which is what every Cargt i.MX U-Boot passes. A
  ``root=PARTUUID=`` or ``PARTLABEL=`` is resolved to its device, but only
  if U-Boot works it out for the slot in ``mmcpart``; a fixed value boots
  the new kernel on the old root file system, and the trial is never marked
  good. ``root=UUID=`` and ``root=LABEL=`` don't work, because the update
  formats the other partition with a new UUID and no label. A board with
  any other ``root=`` refuses updates.

Four more limits apply to the published i.MX updates and to the ``-swu``
recipes they come from:

- **Updates are not signed.** The ``.swu`` files have no
  ``sw-description.sig``, and ``public-key-file`` is commented out in the
  ``swupdate.cfg`` that Cargt images install. The checksums in
  ``sw-description`` catch a damaged file, but a board installs any
  ``.swu`` made for its machine, whoever built it. For a product, sign your
  updates and make SWUpdate check them; see `Update images from verified
  source <https://sbabic.github.io/swupdate/signed_images.html>`__ in the
  SWUpdate documentation.
- **The bootloader is not updated.** A ``.swu`` writes only the root file
  system, which holds the kernel and device trees in ``/boot``.
  ``imx-boot`` (U-Boot and the firmware it is packed with) stays as it was
  flashed; to change it, flash the board again (see :doc:`getting-started`).
- **The hardware revision is 1.0 on every board.** ``sw-description`` lists
  ``hardware-compatibility`` ``"1.0"``, and ``/etc/hwrevision`` is
  ``<machine> 1.0`` on every machine. The check keeps an update off the
  wrong machine, but it does not tell board revisions of one machine apart.
  To do that, set your own revision in both from your layer.
- **Images from before the checksum check reject a ``.swu`` with
  checksums.** On the wrynose branch, SWUpdate checks every SHA-256 in
  ``sw-description`` and still accepts a file that has none. An image built
  before that change refuses a ``.swu`` that carries checksums, with
  ``hash verification not enabled but hash supplied``. A board running such
  an image needs one ``.swu`` without checksums first. Build it by setting
  this in ``local.conf`` for that one build:

  .. code-block:: bash

     SWUGENERATOR_EXTRA_ARGS:pn-<image>-swu = "--no-hash"

  After that update, the board accepts files with checksums. A file with a
  wrong checksum fails with ``HASH mismatch`` and leaves both root
  partitions and the U-Boot environment as they were. The checksums sit in
  an unsigned ``sw-description``, so they give integrity, not authenticity.

Getting an Update File
~~~~~~~~~~~~~~~~~~~~~~

Pre-built ``.swu`` files are in the `Cargt Package Repository Images`_, next to
the disk images. Each Cargt image has a matching ``-swu`` recipe:

.. code-block:: bash

   bitbake cargt-image-dev-swu

The output is
``tmp/deploy/images/<machine>/cargt-image-dev-swu-<machine>.rootfs.swu``.
The same applies to ``cargt-image-core-swu``, ``cargt-image-chrome-swu``,
``cargt-image-demo-swu``, ``cargt-image-stress-test-swu`` and, in the
real-time build, ``cargt-image-rt-swu``.

To customize an update, copy the ``-swu`` recipe and its per-machine
``sw-description`` and ``update.sh`` files from
``meta-imx-cargt/recipes-support/swupdate`` into your own layer.

An Update, Step by Step
~~~~~~~~~~~~~~~~~~~~~~~

This example is from an i.MX 93 00363 on the 00428 carrier, installing the
published ``cargt-image-dev`` update from a file in ``/data``.

Before the update, the board runs from partition 1:

.. code-block:: text

   root@imx93-cargt-00363-00428:~# cat /proc/cmdline
   console=ttyLP0,115200 earlycon root=/dev/mmcblk0p1 rootwait rw
   root@imx93-cargt-00363-00428:~# fw_printenv mmcpart
   mmcpart=1

Install the update. The end of the output:

.. code-block:: text

   root@imx93-cargt-00363-00428:~# swupdate -v -i /data/cargt-image-dev-swu-imx93-cargt-00363-00428.rootfs.swu
   ...
   [TRACE] : SWUPDATE running :  [check_hw_compatibility] : Hardware compatibility verified
   ...
   [TRACE] : SWUPDATE running :  [install_raw_file] : Installing file cargt-image-dev-imx93-cargt-00363-00428.rootfs.tar.zst on /data/swupdate/update.tar.zst
   ...
   [INFO ] : SWUPDATE running :  Installation in progress
   [TRACE] : SWUPDATE running :  [__run_cmd] : /tmp/scripts/update.sh   command returned 0
   [INFO ] : SWUPDATE successful ! SWUPDATE successful !

``update.sh`` logged each step:

.. code-block:: text

   root@imx93-cargt-00363-00428:~# cat /data/swupdate/log.txt
   ******Update started*********
   get_current_root_device=/dev/mmcblk0p1
   get_current_part=1
   get_update_part=2
   get_update_device=/dev/mmcblk0p2
   format_update_device=/dev/mmcblk0p2
   tar --zstd -xf /data/swupdate/update.tar.zst -C /data/swupdate/mnt
   running /data/swupdate/update-machine.sh
   cargt_ab_bootcmd_orig=run distro_bootcmd;run bsp_bootcmd
   cargt_ab_bootcmd=if test "${upgrade_available}" = 1; then ...
   cargt_ab_fallback=echo "A/B: falling back to slot ${cargt_ab_good}"; ...
   bootcmd=run cargt_ab_bootcmd
   bootlimit=3
   bootcount=0
   upgrade_available=1
   cargt_ab_good=1
   cargt_ab_status=trial-2
   mmcpart=2
   ******Update complete*********

The last lines are the U-Boot environment that ``update.sh`` wrote for the
trial boot (shortened here).

After a reboot, the board runs from partition 2, and partition 1 is mounted
under ``/run/media``:

.. code-block:: text

   root@imx93-cargt-00363-00428:~# cat /proc/cmdline
   console=ttyLP0,115200 earlycon root=/dev/mmcblk0p2 rootwait rw
   root@imx93-cargt-00363-00428:~# lsblk | grep mmcblk0p
   |-mmcblk0p1  179:1    0    6G  0 part /run/media/mmcblk0p1
   |-mmcblk0p2  179:2    0    6G  0 part /
   `-mmcblk0p3  179:3    0    2G  0 part /data

To go back to the previous root file system by hand, select it and reboot.
Clearing ``upgrade_available`` too ends a trial that is still running:

.. code-block:: bash

   fw_setenv upgrade_available 0
   fw_setenv mmcpart 1
   reboot

Things to know after an update:

- **SSH host keys change.** The board's SSH host keys are part of the root
  file system, so each root partition has its own. SSH clients warn that
  the host key has changed after an update (and after going back). To
  keep the same keys, store them in ``/data`` from your own layer.
- **The update archive stays in /data.** ``update.sh`` leaves the root file
  system archive in ``/data/swupdate/update.tar.zst`` (about 440 MB for
  ``cargt-image-dev``). Delete it once the new root file system works:

  .. code-block:: bash

     rm -rf /data/swupdate

SWUpdate Methods
~~~~~~~~~~~~~~~~

Web Server
^^^^^^^^^^

Cargt images include the SWUpdate web interface (``swupdate-www``). On a
connected host computer, open ``http://<target_ip>:8080/`` in a web browser,
and drag the ``.swu`` file onto the page. When the update succeeds, the board
reboots into the new root file system by itself: ``swupdate-progress``,
which Cargt images run as a service (``swupdate-progress -r -w``), reboots
it.

.. image:: /_static/images/screenshots/img-swu-web-pic1.png
   :alt: SWUpdate web interface drag and drop - picture 1

.. image:: /_static/images/screenshots/img-swu-web-pic2.png
   :alt: SWUpdate web interface drag and drop - picture 2

.. image:: /_static/images/screenshots/img-swu-web-pic3.png
   :alt: SWUpdate web interface drag and drop - picture 3

.. image:: /_static/images/screenshots/img-swu-web-pic4.png
   :alt: SWUpdate web interface drag and drop - picture 4

.. image:: /_static/images/screenshots/img-swu-web-pic5.png
   :alt: SWUpdate web interface drag and drop - picture 5

The ``swupdate`` service starts the web server at boot. To run it by hand,
for example on a different port, stop the service first:

.. code-block:: bash

   systemctl stop swupdate.socket swupdate.service
   swupdate -w "-r /www -p 8081"

USB Drive, microSD or Local File
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Install a ``.swu`` file that is already on the board, for example on a USB
drive or microSD card (mounted under ``/run/media``) or copied with ``scp``.
This also works before networking is set up:

.. code-block:: bash

   swupdate -v -i /run/media/<device>/cargt-image-dev-swu-<machine>.rootfs.swu
   reboot

To install updates automatically when a USB drive is inserted, add the
``swupdate-usb`` package to your image. It installs every ``.swu`` file in
the root directory of the drive.

Downloading from a Server or hawkBit
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Cargt images build SWUpdate without its downloader (``-d``) and without
suricatta, its hawkBit client. To add them, put a configuration fragment
in a ``swupdate`` bbappend in your own layer, the same way
``meta-imx-cargt`` adds ``cargt-swupdate-mods.cfg``.

.. warning::

   The ``swupdate.cfg`` that Cargt images install already has a
   ``suricatta`` section with ``enable = true``, pointing at a Cargt test
   server. It does nothing while suricatta is not built in, but as soon as
   you enable ``CONFIG_SURICATTA``, the board starts polling that server.
   Install your own ``swupdate.cfg`` from your layer, with a ``suricatta``
   section for your own hawkBit server (``url``, ``tenant``, ``id`` and
   your token), or with ``enable = false``.

The configuration fragment:

.. code-block:: text

   CONFIG_CURL=y
   CONFIG_DOWNLOAD=y
   CONFIG_SURICATTA=y

With the downloader enabled, SWUpdate can download and install in one step:

.. code-block:: bash

   swupdate -v -d "-u http://<host_ip>:8000/<update_file>.swu"

RAUC A/B Updates (STM32MP2)
---------------------------

STM32MP2 00395 designs use RAUC with a dual-bank (A/B) partition layout
instead of SWUpdate. Updates install to the inactive bank, and a bank that
fails to boot falls back to the previous one automatically. See
:doc:`rauc-ota-updates`.
