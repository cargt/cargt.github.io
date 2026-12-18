.. _signed-application-images:

Signed Application Images
=========================

.. rst-class:: cargt-applies-to

**Applies to:** :bdg-primary:`i.MX 93`

A signed application image lets you ship and update an application separately
from the operating system. The application is a read-only system extension
image that is signed and protected with dm-verity. Installing, updating or
removing it takes effect without a reboot, and each OS release merges only
the application images built for it.

This page explains how Cargt builds this on the i.MX 93 and what the device
checks. The recipes are not part of the standard Cargt BSP layers: Cargt has
built them into a product layer. `Contact Cargt
<https://www.cargt.com/cargt-about/contact-us>`__ if you want the same on
your product. The page describes behavior that Cargt has built and tested
on a development board. Treat the limits at the end as part of the design.

Requirements
------------

- A verified root file system (dm-verity), so that root cannot change the
  trust anchors on the device. Without it, application images are not
  supported.
- systemd with ``sysext`` and ``cryptsetup`` support, built without OpenSSL.
  The missing OpenSSL keeps systemd from checking signatures in user space
  against certificates in ``/etc``, so only the kernel decides.
- A kernel with dm-verity root hash signature checking and a secondary
  trusted keyring that accepts only certificates signed by a built-in key.
- A data partition shared by both A/B slots, which holds the application
  images (see :doc:`software-updates`).

What an Image Contains
----------------------

An application image is a Discoverable Disk Image that ``systemd-repart``
builds. systemd's ``systemd-sysext`` and ``systemd-dissect`` read it
natively. It has three GPT partitions:

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Partition
     - Content
   * - root (arm64)
     - A zstd squashfs with the application's ``/usr`` and ``/opt``
   * - root-verity
     - The dm-verity hash tree
   * - root-verity-sig
     - JSON with the root hash, the fingerprint of the signing certificate,
       and a PKCS#7 signature of the root hash

Only ``/usr`` and ``/opt`` are merged. The build refuses an image that has
files anywhere else. Default configuration goes under ``/usr``, and
device-specific state goes on the data partition or in ``/etc``.

Each image carries an extension-release file in
``/usr/lib/extension-release.d/``. Its ``ID``, ``SYSEXT_LEVEL`` and
``ARCHITECTURE`` fields have to match the running OS, or systemd refuses
to merge the image. An example:

.. code-block:: ini

   ID=<the OS ID from /etc/os-release>
   SYSEXT_LEVEL=1
   ARCHITECTURE=arm64
   IMAGE_ID=my-app
   IMAGE_VERSION=1.0.0
   EXTENSION_RELOAD_MANAGER=1

An image must not ship systemd image policy drop-ins, the trust anchor
files, the application manager, or ``/usr/lib/os-release``. The build and
the install step both refuse such an image.

How the Device Checks a Signature
---------------------------------

The kernel decides whether to trust an application image, using two keyrings:

1. The kernel's built-in trusted keyring holds only the root file system key.
   The kernel itself is in the signed boot image.
2. The verified root file system carries the application certificates. Early
   in boot they are added to the kernel's secondary trusted keyring. The
   kernel accepts a certificate there only if the built-in key issued it.
3. ``systemd-sysext`` opens the image through libcryptsetup with the
   signature. The kernel checks the signature against both keyrings when it
   loads the dm-verity table. It refuses a missing, wrong or foreign
   signature, and any changed data block.

Application certificates are not built into the kernel on purpose. dm-verity
checks every signed root hash against the same keyrings, including the one
for the root file system. If an application key were built in, it could sign
a root file system that the initramfs would then accept. Loaded from the
verified root file system after the initramfs has opened it, an application
key cannot vouch for a root file system. Only the holder of the root file
system key can authorize application keys, by issuing their certificates. A
new application key needs a new OS image with the certificate in it, not a
new kernel.

For production, the owner of the root file system key issues each
application signing certificate. The application key holder sends a
certificate signing request, so the private key never leaves them:

.. code-block:: bash

   openssl x509 -req -in app.csr -CA verity-cert.pem -CAkey verity-key.pem \
     -days 3650 -sha256 -set_serial 0x$(openssl rand -hex 8) -extfile ext.cnf

The ``ext.cnf`` file holds these lines. The kernel needs the authority key
identifier to find the issuing key:

.. code-block:: ini

   basicConstraints=critical,CA:FALSE
   keyUsage=critical,digitalSignature
   subjectKeyIdentifier=hash
   authorityKeyIdentifier=keyid:always,issuer:always

Do not use the development keys in a product. Cargt's build refuses them when
the production flag is set.

Image Policy
------------

The OS sets the systemd-sysext image policy to
``root=signed+absent:usr=signed+absent:=ignore``. Only images with a signed
verity root hash are merged. systemd's default policy would also accept
unsigned images. The application manager passes the same policy on its
command line.

An application signing key is effectively root. Application units run as root
by default, and an image can ship any unit, udev rule, tmpfiles entry or
sysctl drop-in under ``/usr``. Whoever holds an application key can run
anything on the device, but cannot sign an OS image. A later OS release can
drop the certificate. Give each signer its own key and certificate.

Compatibility With OS Updates
-----------------------------

The tie between an application and the OS is ``SYSEXT_LEVEL``. Every OS image
has ``SYSEXT_LEVEL`` in ``/usr/lib/os-release``, and every application image
has the same field in its extension-release file. The level is an application
ABI version, not the OS release number. Most OS releases keep the level, so
applications do not have to be rebuilt for each update. Raise it when a
release changes what applications link against or rely on, such as libraries,
paths, services or the D-Bus interfaces of platform daemons.

The device stores images by level on the shared data partition, in
``/data/sysext/<level>/``. At boot it links only the running OS's level into
``/run/extensions``. Images for other levels stay on disk and are not merged.

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Case
     - Result
   * - OS update, same level
     - Applications stay as they are. A rollback gives the same applications.
   * - OS update that raises the level
     - Install the applications built for the new level before or with the
       update. They are stored but not merged until the new OS boots.
   * - The new OS rolls back
     - The old OS boots with its old level and merges the old applications,
       which were never touched.
   * - An application is not rebuilt for the new level
     - It is not merged on the new OS. The device lists it, and systemd
       refuses it, instead of running it against the wrong ABI.
   * - Application update
     - It is independent of the OS slots. The install replaces the image for
       the current level and restarts its units.

Installing and Updating
-----------------------

The application manager on the device installs, lists, updates and removes
images. An install:

1. Copies the image to the data partition and checks the copy, so the file
   that was checked is the file that is kept.
2. Opens it with ``systemd-dissect`` and the strict policy, so the kernel
   checks the root hash signature.
3. Reads every file once. dm-verity checks a block only when it is read, so
   a changed block anywhere in the image is refused at install, not later when
   the application reads it.
4. Refuses forbidden paths, then checks ``ID``, ``ARCHITECTURE`` and
   ``SYSEXT_LEVEL``.
5. Keeps the previous image until the new one is merged and its units have
   restarted and stayed up for a few seconds. If either fails, the previous
   image is put back and its units start again, and the command exits with an
   error.

An update that a power loss or ``kill -9`` cuts off after the swap leaves the
previous image beside the new one. The next install, remove, refresh or boot
puts it back before doing anything else, which gives the same result as a
failed update.

On a boot where the data partition is degraded and held in RAM, the install
is refused, because the image would be gone after the reboot.

Checking an Image on the Device
-------------------------------

These standard commands show what is merged and how the kernel treats it:

.. code-block:: bash

   systemd-sysext status
   keyctl show %:.secondary_trusted_keys
   dmsetup table

The ``dmsetup table`` output for an application image shows a verity table
with ``root_hash_sig_key_desc``, which means the kernel checks a signature.
``keyctl`` lists the application certificates the device loaded at boot.

Limits
------

- Root on a running device can do anything, including unmerging an image or
  mounting one without verity. This design protects against images that were
  changed or not signed, not against root.
- ``/etc`` is writable state on the data partition. Someone who edits it
  offline can override the image policy drop-in. Closing that needs integrity
  protection for ``/etc``.
- A new OS release without a certificate stops loading it, but root can add
  any certificate that the built-in key issued to the secondary keyring. A
  hard revocation needs the kernel's revocation list, which Cargt has not
  built.
- Nothing refuses an older, validly signed application image, so there is no
  downgrade protection.
- A bad update that merges and misbehaves is not rolled back automatically.
  Install the previous image again.
- Keys in the secondary keyring are also trusted for kernel module and kexec
  signatures. Both checks are off today. If you turn either on, review which
  keys may sign modules first.
