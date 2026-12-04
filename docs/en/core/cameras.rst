.. _cameras:

Cameras
=======

.. rst-class:: cargt-applies-to

**Applies to:** :bdg-primary:`i.MX 95` :bdg-primary:`i.MX 93` :bdg-primary:`i.MX 8M Plus` :bdg-primary:`STM32MP2`

This page shows how to use a MIPI CSI-2 camera on a Cargt i.MX board with
libcamera and GStreamer, and how to capture HDMI input on an STM32MP2 board
(see :ref:`stm32mp2-hdmi-input`).

The examples are from an i.MX 95 00414 SOM on the 00365 carrier with an
OmniVision OS08A20 camera module on CSI-1 and the 10.1" LVDS display,
running ``cargt-image-dev`` (wrynose).

.. contents:: On this page
   :local:
   :depth: 1

.. _cameras-supported:

Supported and Planned Cameras
-----------------------------

The status column means:

- **Supported:** tested on a Cargt board running a published Cargt image.
- **Tested on hardware:** captures images on a Cargt board, but isn't in
  the published images or public layers yet. Image tuning may not be
  calibrated. `Contact Cargt <https://www.cargt.com/cargt-about/contact-us>`__
  for the layer.
- **In development:** work on the driver or device tree has started.
- **Planned:** chosen for support; work hasn't started.

Cargt makes its own camera modules, the :ref:`00429 <cam-00429>`
(OS08A20) and the :ref:`00447 <cam-00447>` (VB1943 and VB5943). Their
pages have photos, specifications and the connector pinout. Where a row
below names ST's evaluation board instead, the result was measured with
that board, not the Cargt module.

.. list-table::
   :class: wrap-cells
   :header-rows: 1
   :widths: 12 18 26 18 26

   * - Photo
     - Camera
     - Description
     - Board
     - Status
   * - .. thumbnail:: /_static/images/photos/camera-modules/00429-os08a20-front.jpg
          :width: 100%
          :title: Cargt 00429 OS08A20 module
     - OmniVision OS08A20 (Cargt :ref:`00429 <cam-00429>`)
     - 8 MP (3840 x 2160), color, rolling shutter, HDR
     - i.MX 95 00414 on the 00365
     - **Supported** on CSI-1, CSI-2, or both at once. One camera
       streamed 1920 x 1080 at 60 fps for 10 hours, and two cameras
       together streamed 1920 x 1080 at 60 fps each for
       17 hours 49 minutes on the published image, with no dropped
       frames or receiver errors. With two cameras, one process must open both (for
       example ``cam -c 1 -c 2``); a second process can't open the other
       camera.
   * -
     - OmniVision OS08A20
     - See above
     - i.MX 8M Plus 00377 on the 00365
     - **Tested on hardware:** streams through the i.MX 8M Plus ISP and
       dewarp engine with GStreamer's ``v4l2src`` (not libcamera).
   * - .. thumbnail:: /_static/images/photos/camera-modules/vendor-st-steval-56g3mai.jpg
          :width: 100%
          :title: ST STEVAL-56G3MAI module (photo: STMicroelectronics)
     - ST VD56G3
     - 1.5 MP (1124 x 1364), monochrome, global shutter
     - STM32MP2 00395 on the 00365
     - **Tested on hardware** (00395-02, scarthgap). On wrynose there are
       no frames yet; see :ref:`cameras-known-issues`.
   * - .. thumbnail:: /_static/images/photos/camera-modules/00447-vbx943-front.jpg
          :width: 100%
          :title: Cargt 00447 VB5943 module
     - ST VD5943 (Cargt :ref:`00447 <cam-00447>` VB5943, and ST's
       evaluation board)
     - 5.1 MP (2560 x 1984), monochrome, global and rolling shutter
     - STM32MP2 00395 on the 00365
     - **Tested on hardware.** With scarthgap on the 00395-02, both
       modules: the 00447 ran at 30 fps in camweb with no errors, with
       the Cargt ``-cargt`` device tree. With wrynose on the 00395-01,
       ST's evaluation board: 2560 x 1984 and 1280 x 720 at 30 fps with no
       errors, and camweb works, with a kernel built from the Cargt layer;
       the published wrynose image gives no frames yet (see
       :ref:`cameras-known-issues`).
   * - .. thumbnail:: /_static/images/photos/camera-modules/vendor-st-b-cams-imx.jpg
          :width: 100%
          :title: ST B-CAMS-IMX module (photo: STMicroelectronics)
     - Sony IMX335 (ST B-CAMS-IMX module)
     - 5 MP (2592 x 1944), color, rolling shutter
     - STM32MP2 00395 on the 00365
     - **Tested on hardware** (00395-01 and 00395-02). In the published
       images; see
       :ref:`stm32mp2-imx335`.
   * -
     - Toshiba TC358743 HDMI to CSI-2 bridge
     - HDMI input, tested up to 1080p at 30 frames per second
     - STM32MP2 00395 on the 00365
     - **Tested on hardware** (00395-02). See
       :ref:`stm32mp2-hdmi-input`.
   * - .. thumbnail:: /_static/images/photos/camera-modules/00447-vbx943-front.jpg
          :width: 100%
          :title: Cargt 00447 VB1943 module
     - ST VD1943 (Cargt :ref:`00447 <cam-00447>` VB1943, and ST's
       evaluation board)
     - 5.1 MP (2560 x 1984), color and near-infrared (RGB-IR)
     - STM32MP2 00395 on the 00365
     - **Tested on hardware.** The 00447 with wrynose on the 00395-01:
       2560 x 1984 and 1280 x 720 at 30 fps with no dropped frames, color
       through the ISP, and the infrared and RGB-IR modes at 30 fps. The
       Cargt layer's VD1943 tuning file needs a fix, not merged yet,
       before libcamera finds the camera. ST's evaluation board with
       scarthgap on the 00395-02: color at 1280 x 720 and 30 fps
       through the STM32MP2 ISP with libcamera 6.2.1, and raw frames at
       2560 x 1984. Image tuning is not calibrated yet.
   * -
     - ST VD66GY
     - 1.5 MP (1124 x 1364), color, global shutter
     - STM32MP2 00395 on the 00365
     - **Tested on hardware** (00395-01, wrynose): 1120 x 1360 NV12 at
       60 fps through the ISP, with no dropped frames. It uses the
       kernel's own ``vd56g3`` driver and the VD66GY tuning file that
       comes with ST's libcamera 0.7. The meta-st-cargt wrynose layer
       builds the driver (``CONFIG_VIDEO_VD56G3=m``) as of Nov 30, 2026,
       but the published wrynose image is older and doesn't have it yet.
       The camera also needs a device tree overlay, which is not in a
       Cargt layer. Image tuning is not calibrated.
   * -
     - ST VD56G3 and VD66GY
     - See above
     - i.MX 95 00414 on the 00365
     - **In development**
   * -
     - ST VD1943 (Cargt :ref:`00447 <cam-00447>` VB1943, and ST's
       evaluation board)
     - 5.1 MP (2560 x 1984), color and near-infrared (RGB-IR): color,
       infrared, or both from the same frame
     - i.MX 95 00414 on the 00365, and NXP's FRDM-IMX95 board
     - **Tested on hardware:** on the 00365, the 00447 ran 2560 x 1984 at
       30 frames per second through the ISP on CSI-1, alone or alongside
       the VL53L9CX, with the ``-cargt`` device tree. On the FRDM-IMX95,
       with ST's evaluation board, color, infrared, and color plus
       infrared run at 30 frames per second. Image tuning is not
       calibrated. See
       :ref:`the notes below the table <cameras-vd1943-imx95>`.
   * - .. thumbnail:: /_static/images/photos/camera-modules/vendor-st-steval-vl53l9.jpg
          :width: 100%
          :title: ST STEVAL-VL53L9 module (photo: STMicroelectronics)
     - ST VL53L9CX (STEVAL-VL53L9 module)
     - Time-of-flight 3D depth sensor, 2.3k zones, CSI-2 output
     - i.MX 95 00414 on the 00365
     - **Tested on hardware:** depth frames at 30 fps on CSI-2 (J22),
       alongside a VD1943 on CSI-1.
   * -
     - ST VL53L9CX (STEVAL-VL53L9 module)
     - See above
     - i.MX 93 00363 on the 00365
     - **Tested on hardware:** depth frames at 30 fps on CSI-1 (J21).
       See :ref:`cameras-vl53l9cx`.
   * - .. thumbnail:: /_static/images/photos/camera-modules/vendor-nxp-rpi-cam-mipi.jpg
          :width: 100%
          :title: NXP RPI-CAM-MIPI module (photo: NXP)
     - onsemi AP1302 ISP with AR0144 sensor (NXP RPI-CAM-MIPI module)
     - 1 MP (1280 x 800), color, global shutter; the AP1302 sends
       processed YUV
     - i.MX 93 00363 on the 00365
     - **Tested on hardware:** 1280 x 800 at 60 fps on CSI-1
       (J21), full frames. The module plugs straight into J21. camweb
       shows 14 of the AP1302's controls; Scene Mode is hidden because it
       leaves the AP1302 stuck until a reboot. The AP1302 firmware is
       onsemi's, under onsemi's license.
   * -
     - OmniVision OS08A20
     - See above
     - i.MX 93 00363 on the 00365
     - **In development.** The i.MX 93 has one 2-lane CSI-2 receiver, so
       the OS08A20 runs on 2 lanes. At 800 Mbit/s per lane that carries
       1920 x 1080 RAW10 at 60 fps, but not 3840 x 2160.
   * -
     - Sony IMX335 (ST B-CAMS-IMX module)
     - See above
     - i.MX 93 00363 on the 00365
     - **In development, known issue:** streams 2592 x 1944 at about
       13.6 fps, but only the first row of each frame has image data. See
       :ref:`cameras-known-issues`.
   * -
     - Sony IMX335 (ST B-CAMS-IMX module)
     - See above
     - i.MX 95 00414 on the 00365
     - **In development, known issue:** with a test device tree that isn't
       in the image yet, it is detected on CSI-2 (J22) and listed by
       libcamera, but doesn't stream. The i.MX 95 CSI-2 receiver driver
       expects the clock lane to go idle when streaming starts, and the
       IMX335 keeps its clock running, so the start fails. The fix is in
       the receiver driver or the IMX335's clock setting.
   * -
     - ST VL53L9CX (STEVAL-VL53L9 module)
     - See above
     - STM32MP2 00395 on the 00365
     - **In development**
   * -
     - ST VD5943
     - See above
     - i.MX 95 00414 on the 00365
     - **In development**
   * -
     - Toshiba TC358743 HDMI to CSI-2 bridge
     - See above
     - i.MX 8M Plus 00377 on the 00365
     - **Tested on hardware:** 1920 x 1080 at 30 fps and 800 x 600 at
       60 fps on 2 CSI-2 lanes, with no receiver errors. 1920 x 1080 at
       60 fps hasn't been tested.
   * -
     - OmniVision OX03C10 (GMSL module)
     - 2.5 MP (1920 x 1280), color, 140 dB HDR, LED flicker mitigation
     - i.MX 95 00414
     - **Planned**
   * -
     - OmniVision OS05B10
     - 5 MP (2592 x 1944), color with improved near-infrared
       sensitivity, HDR
     - i.MX 95 00414
     - **Planned**

Photos of ST and NXP modules are from STMicroelectronics and NXP.

.. _cameras-vd1943-imx95:

The VD1943 on the i.MX 95 has three output modes, chosen while it runs:

- **Color:** the sensor removes the infrared and sends a Bayer image.
- **Infrared:** the sensor sends a gray near-infrared image (global shutter
  only).
- **Color plus infrared:** the sensor sends its native RGB-IR pattern, and
  the i.MX 95's NEO ISP splits each frame into a color stream and an
  infrared stream. libcamera shows this as one camera with two streams.

On an FRDM-IMX95 with two CSI-2 lanes at 1.5 Gbit/s each, the link ran
with no receiver errors. Each size reached the frame rate the sensor
timing predicts: up to 50 frames per second at 2560 x 1984 (10-bit raw)
and 111 at 1920 x 1080. All three modes ran at 30 frames per second
through the ISP, color plus infrared included at the full 2560 x 1984. The
VD1943's 4 x 4 RGB-IR pattern, measured on the sensor, is
``G I G I / B G R G / G I G I / R G B G``.

The STM32MP2 and the i.MX 93 each have one CSI-2 receiver, so these boards
take one camera at a time, in the 00365's CSI_A connector (J21). The
i.MX 91 has no MIPI CSI-2 receiver.

The OS08A20 device trees, in ``/boot``, are
``imx95-cargt-00414-00365-os08a20-csi1.dtb`` (CSI-1, J21),
``imx95-cargt-00414-00365-os08a20-csi2.dtb`` (CSI-2, J22) and
``imx95-cargt-00414-00365-os08a20-csi-dual.dtb`` (both).

The OS08A20 uses the ``ox05b1s`` kernel driver. On the i.MX 95, frames
from the camera pass through the image sensing interface (ISI) and, for
processed images, the NEO image signal processor (ISP), which handles
demosaicing, auto exposure and white balance.

.. _cameras-known-issues:

Known Issues
~~~~~~~~~~~~

- **Monochrome sensors on STM32MP2 wrynose images give no frames.** The
  wrynose kernel's ``stm32-csi`` receiver driver has no entries for the
  monochrome formats (``MEDIA_BUS_FMT_Y8_1X8`` and ``Y10_1X10``). With a
  VD56G3 or VD5943, the kernel logs ``stm32-csi: Unsupported code 8193,
  use default``, and the receiver drops every frame. Color sensors, such
  as the IMX335 and the VD66GY, are not affected. The meta-st-cargt
  wrynose layer adds the formats (Y8, Y10, Y12 and Y14) with a kernel
  patch as of Nov 30, 2026, and the next published wrynose image will
  include it. Until then, build the kernel from the layer. With that
  kernel, a VD5943 streams at 30 fps with no errors.
- **Raw sensors on the i.MX 93 give only one row per frame.** With an
  IMX335, frames arrive at the right size and rate with no receiver
  errors, but only row 0 of each frame has image data. The likely cause
  is in the ``dwc-mipi-csi2`` driver: it sets up the receiver's line
  events (in its IPI interface to the ISI) only for its test pattern
  generator, not for a sensor. A sensor that sends no line-start
  packets then gives the ISI one line per frame. The AR0144 camera
  works because its AP1302 ISP sends processed YUV with line packets.
  Cargt has a test patch for the driver. It hasn't been run on a board
  yet.

Selecting the Camera Device Tree
--------------------------------

Select the device tree for the connector the camera is plugged into with
the ``fdtfile`` U-Boot variable (see :doc:`displays`), then reboot. For a
camera on CSI-1:

.. code-block:: bash

   fw_setenv fdtfile boot/imx95-cargt-00414-00365-os08a20-csi1.dtb
   reboot

.. note::

   The OS08A20 device trees also enable the 10.1" LVDS display. Without the
   display connected, the i.MX 95 display controller does not finish
   probing: there is no ``/dev/dri``, so Weston, the G2D engine (which uses
   the display controller on the i.MX 95) and the GPU's OpenGL elements in
   GStreamer are not available. Capturing, encoding and streaming still
   work.

After the reboot, the kernel log shows the sensor:

.. code-block:: text

   root@imx95-cargt-00414-00365:~# dmesg | grep os08a20
   [   11.302388] ox05b1s 1-0036: Camera os08a20 detected, chip_id=530841

libcamera: Raw or Processed Images
----------------------------------

libcamera has two pipeline handlers for this camera:

- ``imx8-isi`` gives raw Bayer frames straight from the sensor, with no
  processing.
- ``nxp/neo`` passes the frames through the NEO ISP, with the tuning file
  ``/usr/share/libcamera/ipa/nxp/neo/os08a20.yaml``, and gives processed
  YUV and RGB images.

libcamera uses the first handler that matches, which is ``imx8-isi``. For
processed images, select the NEO pipeline with
``LIBCAMERA_PIPELINES_MATCH_LIST``:

.. code-block:: bash

   export LIBCAMERA_PIPELINES_MATCH_LIST=nxp/neo

This applies to every libcamera program, including ``cam`` and GStreamer's
``libcamerasrc``. All examples below use it. Without it, ``cam -I`` lists
only raw formats:

.. code-block:: text

   root@imx95-cargt-00414-00365:~# cam -c 1 -I
   Using camera /base/soc/bus@44000000/i2c@44350000/camera@36 as cam0
   0: 3840x2160-SBGGR10/Unset
    * Pixelformat: SBGGR10 (3840x2160)-(3840x2160)/(+1,+1)
     - 3840x2160
    * Pixelformat: SBGGR12 (3840x2160)-(3840x2160)/(+1,+1)
     - 3840x2160

With the NEO pipeline:

.. code-block:: text

   root@imx95-cargt-00414-00365:~# export LIBCAMERA_PIPELINES_MATCH_LIST=nxp/neo
   root@imx95-cargt-00414-00365:~# cam -l
   ...
   INFO IPAProxy ipa_proxy.cpp:184 Using tuning file /usr/share/libcamera/ipa/nxp/neo/os08a20.yaml
   ...
   INFO Camera camera_manager.cpp:223 Adding camera '/base/soc/bus@44000000/i2c@44350000/camera@36' for pipeline handler nxp/neo
   Available cameras:
   1: External camera 'os08a20' (/base/soc/bus@44000000/i2c@44350000/camera@36)
   root@imx95-cargt-00414-00365:~# cam -c 1 -I
   Using camera /base/soc/bus@44000000/i2c@44350000/camera@36 as cam0
   0: 3840x2160-YUYV/sYCC
    * Pixelformat: R8 (1920x1080)-(3840x2160)/(+0,+0)
   ...
    * Pixelformat: NV12 (1920x1080)-(3840x2160)/(+0,+0)
     - 1920x1080
     - 3840x2160
   ...
    * Pixelformat: BGR888 (1920x1080)-(3840x2160)/(+0,+0)
     - 1920x1080
     - 3840x2160
   ...

The processed formats include NV12, NV16, NV21, YUYV, RGB888, BGR888 and
XRGB8888, at 1920x1080 and 3840x2160.

Capturing Frames with cam
~~~~~~~~~~~~~~~~~~~~~~~~~

``cam`` captures frames to files. Give the number of frames as
``--capture=20``; ``-C 20`` with a space is not accepted:

.. code-block:: text

   root@imx95-cargt-00414-00365:/tmp/cam# cam -c 1 --capture=20 --stream width=1920,height=1080,pixelformat=BGR888 --file=frame-#.ppm
   ...
   117.407390 (12.00 fps) cam0-stream0 seq: 000018 bytesused: 6220800
   117.490811 (11.99 fps) cam0-stream0 seq: 000019 bytesused: 6220800
   root@imx95-cargt-00414-00365:/tmp/cam# ls
   frame-cam0-stream0-000000.ppm  ...  frame-cam0-stream0-000019.ppm

``#`` in the file name is replaced with the camera, stream and frame
number. Writing a 6 MB PPM file per frame limited the rate to about 12 fps;
the camera itself delivers 60 fps at 1920x1080 (see the preview below).

Orientation
~~~~~~~~~~~

If the camera is mounted upside down, rotate the image after capture. The
``ox05b1s`` driver has no flip controls, so libcamera cannot rotate in the
sensor: ``cam -o rot180`` only prints ``Camera configuration adjusted`` and
leaves the image as it is. In GStreamer, rotate with the G2D engine (see
below).

GStreamer
---------

``libcamerasrc`` brings the camera into GStreamer. Hardware-accelerated
elements in the image include ``v4l2jpegenc`` (JPEG encoder),
``v4l2h264enc`` and ``v4l2h265enc`` (video encoders),
``imxvideoconvert_g2d`` (scaling, rotation and color conversion on the G2D
engine) and ``waylandsink`` (display through Weston).

.. note::

   - Do not set a ``framerate`` in the caps right after ``libcamerasrc``.
     At 1920x1080 the OS08A20 driver supports only about 49 to 69 fps, so
     ``framerate=30/1`` cannot be negotiated: the pipeline stalls without
     an error and writes nothing. For a lower rate, drop frames with
     ``videorate`` (see `Recording H.264 Video`_).
   - ``libcamerasrc`` has no ``num-buffers`` property. To stop after a
     number of frames, add ``identity eos-after=<frames>``; to stop a
     running pipeline cleanly, run ``gst-launch-1.0`` with ``-e`` and press
     :kbd:`Ctrl+C`.

Preview on the Display
~~~~~~~~~~~~~~~~~~~~~~

From a shell on the board (over SSH or the serial console), point
``WAYLAND_DISPLAY`` at Weston and show the camera in a window:

.. code-block:: bash

   export LIBCAMERA_PIPELINES_MATCH_LIST=nxp/neo WAYLAND_DISPLAY=/run/wayland-0
   gst-launch-1.0 libcamerasrc ! video/x-raw,width=1920,height=1080,format=NV12 ! waylandsink

.. figure:: /_static/images/cameras/img-camera-weston-preview.jpg
   :width: 90%
   :alt: Weston screenshot of the 10.1-inch panel showing the camera preview of a Cargt cap on baseballs, letterboxed below the panel bar

   The preview on the 10.1" LVDS panel (a Weston screenshot). The 16:9 video
   is letterboxed on the 1280x800 panel.

To see the frame rate, use ``fpsdisplaysink`` around the sink:

.. code-block:: text

   root@imx95-cargt-00414-00365:~# gst-launch-1.0 -v libcamerasrc ! video/x-raw,width=1920,height=1080,format=NV12 ! \
       fpsdisplaysink video-sink=waylandsink text-overlay=false sync=false
   ...
   /GstPipeline:pipeline0/GstFPSDisplaySink:fpsdisplaysink0: last-message = rendered: 852, dropped: 0, current: 59.92, average: 60.06

The preview runs at 60 fps with no dropped frames. While it ran, the board
was over 90% idle: ``gst-launch-1.0`` used about 18% of one core and Weston
about 9%.

To scale the image on the G2D engine before display, add
``imxvideoconvert_g2d`` with the output size in the caps after it:

.. code-block:: bash

   gst-launch-1.0 libcamerasrc ! video/x-raw,width=1920,height=1080,format=NV12 ! \
       imxvideoconvert_g2d ! video/x-raw,width=1280,height=720 ! waylandsink

The GPU's OpenGL elements work too, for example ``glimagesink``:

.. code-block:: bash

   gst-launch-1.0 libcamerasrc ! video/x-raw,width=1920,height=1080,format=NV12 ! \
       glupload ! glcolorconvert ! glimagesink

Both also ran at 60 fps. ``glvideoflip`` and ``gltransformation`` are not in
Cargt images, so rotate with G2D rather than the GPU.

JPEG Snapshots
~~~~~~~~~~~~~~

Encode frames with the hardware JPEG encoder and write one file per frame.
This saves 30 frames:

.. code-block:: bash

   gst-launch-1.0 libcamerasrc ! video/x-raw,width=1920,height=1080,format=NV12 ! \
       identity eos-after=30 ! v4l2jpegenc ! multifilesink location=snap-%02d.jpg

Each 1920x1080 JPEG is about 115 KB. The JPEG encoder does not keep up with
all 60 frames per second, so libcamera logs ``frame loss!`` warnings; this
does not matter for snapshots.

.. figure:: /_static/images/cameras/img-camera-jpeg-snapshot.jpg
   :width: 90%
   :alt: JPEG snapshot from the OS08A20 through the NEO ISP, showing a Cargt cap on baseballs in a blue bucket

   One of the snapshots, processed by the NEO ISP (scaled down for this
   page).

To rotate an upside-down image, add ``imxvideoconvert_g2d
rotation=rotate-180`` before the encoder. With G2D, 120 rotated frames were
encoded in 2.2 seconds, about 56 fps; rotating with ``videoflip`` on the CPU
instead managed only about 2.3 fps:

.. code-block:: bash

   gst-launch-1.0 libcamerasrc ! video/x-raw,width=1920,height=1080,format=NV12 ! \
       identity eos-after=120 ! imxvideoconvert_g2d rotation=rotate-180 ! \
       v4l2jpegenc ! multifilesink location=snap-%03d.jpg

``imxvideoconvert_g2d`` also accepts ``rotate-90``, ``rotate-270``,
``horizontal-flip`` and ``vertical-flip``.

Recording H.264 Video
~~~~~~~~~~~~~~~~~~~~~

Record to an MP4 file with the hardware H.264 encoder. ``-e`` makes
:kbd:`Ctrl+C` finish the file properly:

.. code-block:: bash

   gst-launch-1.0 -e libcamerasrc ! video/x-raw,width=1920,height=1080,format=NV12 ! \
       v4l2h264enc ! h264parse ! mp4mux ! filesink location=video.mp4

An 11-second recording gave a 14.7 MB file:

.. code-block:: text

   root@imx95-cargt-00414-00365:/tmp/cam# gst-discoverer-1.0 video.mp4
   ...
     Duration: 0:00:11.438163000
         Width: 1920
         Height: 1080
         Frame rate: 4900/81

``4900/81`` is about 60.5 fps, the camera's rate. To record at 30 fps, let
the camera run at its own rate and drop frames with ``videorate``:

.. code-block:: bash

   gst-launch-1.0 -e libcamerasrc ! video/x-raw,format=NV12,width=1920,height=1080 ! \
       videorate ! video/x-raw,framerate=30/1 ! queue ! \
       v4l2h264enc ! h264parse ! mp4mux ! filesink location=video.mp4

The recorded file reports ``framerate=(fraction)30/1``. For H.265, use
``v4l2h265enc ! h265parse`` instead; a 7.4-second H.265 recording was
10.1 MB.

Streaming to a Computer
~~~~~~~~~~~~~~~~~~~~~~~

Send H.264 over RTP to a computer on the network. On the board, with the
computer's IP address:

.. code-block:: bash

   gst-launch-1.0 -e libcamerasrc ! video/x-raw,width=1920,height=1080,format=NV12 ! \
       v4l2h264enc ! h264parse config-interval=1 ! rtph264pay pt=96 ! \
       udpsink host=<computer-ip> port=5000

On a Linux computer with GStreamer, save the stream to a file:

.. code-block:: bash

   gst-launch-1.0 -e udpsrc port=5000 \
       caps="application/x-rtp,media=video,encoding-name=H264,payload=96,clock-rate=90000" ! \
       rtph264depay ! h264parse ! mp4mux ! filesink location=rtp.mp4

``config-interval=1`` repeats the stream headers with every key frame, so a
receiver can join at any time. Frames received before the first key frame
decode as a green, smeared picture.

.. _stm32mp2-imx335:

IMX335 on STM32MP2 (B-CAMS-IMX)
-------------------------------

The published STM32MP2 00395 images support ST's B-CAMS-IMX camera module
(Sony IMX335) with no changes. The camera is in the base device tree of
both the 00395-01 and the 00395-02 on the 00365, so it works with every
``fdtfile`` choice, including the panel device trees. Cargt has tested it
on the 00395-01 and the 00395-02. Plug the module into the 00365's CSI_A
connector (J21). The STM32MP25 has one CSI-2 receiver, and only CSI_A is wired to it, so a
camera in CSI_B (J22) is not seen.

Frames go from the CSI-2 receiver into the DCMIPP (the camera interface).
Its main pipe has an ISP that demosaics the IMX335's raw Bayer frames and
converts them to RGB or YUV. The DCMIPP is a media controller device, named
``platform:48030000.dcmipp``. To see the sensor, the receiver and the
pipes, and how they are linked:

.. code-block:: bash

   dmesg | grep -iE "imx335|stm32-csi|dcmipp"
   cat /sys/bus/i2c/devices/*-001a/name
   media-ctl -d platform:48030000.dcmipp -p

The IMX335 driver prints nothing when it probes. On a working board,
``dmesg`` shows the CSI-2 receiver ("Probed CSI with 2 lanes") and the
DCMIPP ("Probe done"), and the I²C ``name`` file reads ``imx335``. In the
``media-ctl`` output, the ``imx335`` entity links to ``48020000.csi``.

Capturing with libcamera
~~~~~~~~~~~~~~~~~~~~~~~~

The image includes ST's libcamera build (``libcamera-stm32mp``), with its
``cam`` tool and the ``libcamerasrc`` GStreamer element. libcamera sets up
the DCMIPP pipeline itself:

.. code-block:: bash

   cam -l                          # list cameras
   cam -c 1 --capture=60           # capture 60 frames, print the frame rate

On a 00395-01 and a 00395-02 on the 00365, ``cam`` captured 1024 x 600
RGB888 frames at 30 frames per second with no dropped frames. ``cam``
may warn about sensor controls that libcamera can't find. The warnings
are harmless.

To show the camera on the display, run GStreamer as the ``weston`` user, or
with ``WAYLAND_DISPLAY`` and ``XDG_RUNTIME_DIR`` set for Weston's socket,
after Weston has finished starting:

.. code-block:: bash

   gst-launch-1.0 libcamerasrc ! video/x-raw,width=1024,height=600 ! \
       queue ! waylandsink

The 1024 x 600 size works with any panel, because ``waylandsink`` scales
the window to fit. When the pipeline stops, the DCMIPP may log "Frame #N
unknown in frameInfo list". It is harmless.

ST's Camera Demo
~~~~~~~~~~~~~~~~

The image also has ST's camera demo, which also needs Weston to be running:

.. code-block:: bash

   /usr/local/demo/application/camera/bin/launch_camera.sh

On Cargt boards the demo doesn't use libcamera. It sets up the DCMIPP
pipeline with ``media-ctl`` (raw 10-bit Bayer from the IMX335, debayered
by the main pipe's ISP to 640 x 480), reads frames with GStreamer's
``v4l2src``, and runs ST's ``dcmipp-isp-ctrl`` in the background for
exposure. Its ``media-ctl`` commands, which it prints, are a starting
point for setting up the pipeline by hand.

The other STM32MP2 cameras in the table above need Cargt's camera layer,
which is not public yet. `Contact Cargt
<https://www.cargt.com/cargt-about/contact-us>`__ for it.

.. _stm32mp2-hdmi-input:

Browser Preview with camweb
---------------------------

camweb shows a camera's live picture in a web browser, with its controls
beside it. It is in ``cargt-image-camera-demo``, built from Cargt's camera
layer, which isn't public yet (`contact Cargt
<https://www.cargt.com/cargt-about/contact-us>`__ for it). camweb starts
at boot. Open ``http://<board>:8081/``.

Options go in ``/etc/default/camweb``, for example:

.. code-block:: bash

   CAMWEB_ARGS=--camera 1 --max-fps 30

Restart it after a change with ``systemctl restart camweb``, and read its
log with ``journalctl -u camweb -f``.

.. _cameras-camweb-usb:

camweb over USB to a Laptop
~~~~~~~~~~~~~~~~~~~~~~~~~~~

``camweb-usb-gadget`` lets you plug a laptop into the board's USB-C port
and open camweb, with no network setup on either side. It is installed in
``cargt-image-camera-demo`` but off by default. Turn it on once:

.. code-block:: bash

   systemctl enable --now camweb-usb-gadget

Then plug the laptop into a USB-C port and open ``http://camweb.local/``
or ``http://192.168.7.1:8081/``.

The laptop sees two things:

- **A USB network adapter** (CDC NCM). Windows 10 and 11, macOS and Linux
  have the driver built in. The board is 192.168.7.1, and the laptop gets
  an address from the board by DHCP, with no gateway and no DNS server, so
  the laptop's own network keeps working.
- **A small read-only drive** named ``CAMWEB``. Open ``Open camweb.html``
  on it: the page waits until the board answers and then opens camweb.

The board answers ``camweb.local`` on the USB link only. On Windows, use
``camweb.local`` or the IP address.

**Captive-portal mode.** A board can't start a browser on the laptop, but
it can look like a network that needs a sign-in page. Set
``CAMWEB_USB_CAPTIVE=1`` in ``/etc/default/camweb-usb-gadget`` and restart
the service. Windows then opens camweb in the browser by itself. Linux
with NetworkManager should show a "sign in to network" notice, and macOS
only does this on Wi-Fi, so use the drive there. While it is plugged in,
the laptop may send its internet traffic to the board, which doesn't
forward it, so leave this mode off unless you need it.

Settings in ``/etc/default/camweb-usb-gadget``:

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - Variable
     - Default
     - Meaning
   * - ``CAMWEB_USB_CAPTIVE``
     - ``0``
     - ``1`` turns on captive-portal mode
   * - ``CAMWEB_USB_DRIVE``
     - ``1``
     - ``0`` leaves out the drive
   * - ``CAMWEB_USB_UDCS``
     - all free
     - USB device controllers to use, from ``ls /sys/class/udc``
   * - ``CAMWEB_PORT``
     - ``8081``
     - camweb's port, for the redirect from port 80

The service only uses USB device controllers that no other gadget uses,
so it leaves adb or a serial console gadget alone. Run
``camweb-usb-gadget status`` on the board to see the gadgets, links and
USB speed.

.. note::

   This was tested on an i.MX 95 00414 on the 00365, from USB-C(A) to a
   Windows laptop, in both modes. It has not been tested with macOS or
   Linux laptops, or on the USB-C(C) port, which only becomes a USB device
   when a laptop is plugged in.

.. _cameras-vl53l9cx:

Time-of-Flight Depth Sensor (VL53L9CX)
--------------------------------------

The ST VL53L9CX is a 3D time-of-flight sensor with 54 x 42 zones. ST's
STEVAL-VL53L9 module connects to the 00365's J21 (CSI-1) or J22 (CSI-2)
with a Raspberry Pi 5 style 22-pin to 22-pin camera cable. Each frame is
the sensor's result buffer, not an image: the distance, amplitude and
ambient light for every zone, at 30 frames per second.

Before you connect it:

- **Remove R25 on the STEVAL-VL53L9.** As shipped, the module expects a
  12 MHz clock from its host on the cable, and the 00365 doesn't send one.
  Without R25 the module uses its own 12 MHz oscillator. If R25 is still
  fitted, the sensor never answers on I2C.
- Fit only one VL53L9CX per carrier. J21 and J22 share its I2C address and
  its shutdown line.
- On the i.MX 93, only J21 works: the i.MX 93 has one CSI-2 receiver.

Select its device tree with ``fw_setenv fdtfile`` and reboot (see
`Selecting the Camera Device Tree`_):

.. list-table::
   :header-rows: 1
   :widths: 55 15 30

   * - Device tree (in ``/boot``)
     - Connector
     - Notes
   * - ``imx93-cargt-00363-00365-vl53l9cx.dtb``
     - J21
     - Tested
   * - ``imx95-cargt-00414-00365-headless-vl53l9cx-csi2.dtb``
     - J22
     - No display. Tested
   * - ``imx95-cargt-00414-00365-vl53l9cx-csi2.dtb``
     - J22
     - With the 10.1" LVDS display
   * - ``imx95-cargt-00414-00365-vl53l9cx-csi1.dtb``
     - J21
     - With the 10.1" LVDS display. Built, not tested

The device trees are in ``meta-imx-cargt`` (wrynose). The kernel module
and the tool that sets up the sensor (``vl53l9-ctl``) are in Cargt's
camera layer. On the i.MX 95, the device tree must not declare a
camera that isn't fitted: the ISI only shows its devices once every sensor
in the device tree has been found, so a missing camera hides the
VL53L9CX too.

To see the depth map, run camweb with the ToF view. In
``/etc/default/camweb``:

.. code-block:: bash

   CAMWEB_ARGS=--camera tof --size 540x420

Then open ``http://<board>:8081/``. The page shows the depth map in
color at 30 frames per second, with controls for the distance range,
the color map and the orientation. It also shows the frame counter, the
distance at the center, the nearest distance and the number of valid
zones. Without camweb, ``vl53l9-web`` shows a simpler depth view on port
8082.

HDMI Input on STM32MP2 (TC358743)
---------------------------------

.. note::

   HDMI input support is not in the published STM32MP2 images or the
   public layers yet. `Contact Cargt <https://www.cargt.com/cargt-about/contact-us>`__ for
   the layer that adds it.

An STM32MP257F 00395-01 or 00395-02 SOM on the 00365 carrier can capture
HDMI through a Toshiba TC358743 HDMI to CSI-2 bridge. Cargt uses the
Raspberry Pi TC358743XBG board (with a 27 MHz crystal) in the 00365's
CSI_A camera connector (J21). The bridge is at I²C address 0x0f on the
camera bus: ``i2c1`` on the 00395-01 and ``i2c3`` on the 00395-02.

The support adds:

- the ``tc358743`` kernel module (``kernel-module-tc358743``), with
  patches for the STM32MP2 CSI-2 receiver;
- a device tree per board;
- ``cargt-hdmi-in.sh``, which sets up the capture pipeline, and a 1080p30
  EDID (both in ``cargt-camera-raw``).

.. list-table::
   :class: wrap-cells
   :header-rows: 1
   :widths: 35 65

   * - Board
     - Device tree
   * - 00395-01 on the 00365
     - ``stm32mp257f-cargt-00395-01-00365-tc358743.dtb``
   * - 00395-02 on the 00365
     - ``stm32mp257f-cargt-00395-02-00365-tc358743.dtb``
   * - 00395-02 on the 00365, with the 10.1" LVDS display
     - ``stm32mp257f-cargt-00395-02-00365-glt1011280800is1-tc358743.dtb``

Select it with ``fdtfile``, as for a display (see :doc:`displays`), and
reboot:

.. code-block:: bash

   fw_setenv fdtfile stm32mp257f-cargt-00395-02-00365-tc358743.dtb
   reboot

The kernel log then shows the board model and the CSI-2 receiver, and the
module finds the bridge:

.. code-block:: text

   [    0.000000] Machine model: Cargt STM32MP257F SOM (00395-02) on 00365 with TC358743 HDMI input
   [   10.020936] stm32-csi 48020000.csi: Probed CSI with 2 lanes
   ...
   [   78.814136] tc358743 2-000f: tc358743 found @ 0x1e (STM32F7 I2C(0x0000000040140000))

The two device trees without a display don't enable the display
controller, so there is no ``/dev/dri`` and Weston does not start, as with
the 00395's default device tree. Capturing still works. Use the
``glt1011280800is1`` device tree to have the 10.1" display as well.

What the Bridge Can Take
~~~~~~~~~~~~~~~~~~~~~~~~

The bridge sends on two CSI-2 lanes at 972 Mbit/s each. That is enough for
1920x1080 at 30 frames per second, but not at 60: 1080p60 needs three
lanes, and its frames come out corrupt. The EDID that
``cargt-hdmi-in.sh`` loads offers 1080p30 as the preferred mode and
nothing faster, so a source picks a mode the bridge can take. Interlaced
modes and pixel clocks over 165 MHz are not supported.

Frames go from the bridge through the STM32MP2 CSI-2 receiver to the
DCMIPP's auxiliary pipe, the one that accepts YUV, which writes YUYV (or
NV12) frames at the input's size to a V4L2 device. libcamera is not used.

Capturing
~~~~~~~~~

``cargt-hdmi-in.sh`` loads the EDID if the bridge has none, waits for the
source, reads the timings the bridge detects, sets up the pipeline for
them and streams 120 frames, printing the frame rate:

.. code-block:: bash

   cargt-hdmi-in.sh                       # stream 120 frames, print the frame rate
   cargt-hdmi-in.sh -n 300 -o hdmi.yuv    # save 300 frames, after skipping 10
   cargt-hdmi-in.sh -p NV12               # NV12 instead of YUYV
   cargt-hdmi-in.sh status                # the bridge and CSI-2 receiver state

``status`` logs the bridge's state (whether it sees a signal, the timings,
the lanes in use) and the CSI-2 receiver's error counts to the kernel log,
and prints them. Use it first if no picture arrives: a source that is off,
a loose cable or a mode the bridge can't take all show there. Sources can
take several seconds to read a new EDID and start sending. With a cable
from a source whose HDMI output is off:

.. code-block:: text

   root@cargt-00395-02-00365-xxxxxxxxxxxx:~# cargt-hdmi-in.sh
   EDID 1080p30 loaded; waiting for the source
   no HDMI input the bridge can take (cable, source on, or a mode it can't: interlaced, or over 165 MHz); cargt-hdmi-in.sh status says more
   root@cargt-00395-02-00365-xxxxxxxxxxxx:~# cargt-hdmi-in.sh status
   ...
   tc358743 2-000f: Cable detected (+5V power): yes
   ...
   tc358743 2-000f: TMDS signal detected: no
   tc358743 2-000f: Stable sync signal: no
   ...
   tc358743 2-000f: No video detected

``Cable detected`` shows the source's 5 V on the cable; ``TMDS signal
detected`` shows whether it is sending video.

If frames come out with broken lines, raise the FIFO level the bridge waits
for before sending each line (default 374, at most 511):

.. code-block:: bash

   echo 450 > /sys/module/tc358743/parameters/fifo_level

Measured by Cargt on an STM32MP257F 00395-02 on the 00365, with an i.MX
8M Plus board's HDMI output as the source, capturing YUYV:

.. list-table::
   :class: wrap-cells
   :header-rows: 1
   :widths: 50 50

   * - Input mode
     - Frames per second captured
   * - 1920x1080, 30 Hz
     - 30.00
   * - 1280x720, 60 Hz
     - 60.00
   * - 720x480, 60 Hz
     - 59.94
   * - 640x480, 60 Hz
     - 59.93

There were no CSI-2 errors in any mode. A 24-hour run at 1080p30 captured
2.81 million frames with none dropped, no CSI-2 errors and no stalls, with
the SoC at 36 to 39 °C.

The STM32MP25's hardware video encoder garbled these YUYV frames in
Cargt's tests, so encode on the CPU. JPEG encoding on the two Cortex-A35
cores keeps up with about 5 frames per second at 1080p and about 28 at
640x480.

The 00395-01 device tree has been built but not yet tested on a board.
