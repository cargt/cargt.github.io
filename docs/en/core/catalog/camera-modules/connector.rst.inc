The module connects to the host through J1, a 30-pin, 0.5 mm pitch
board-to-board connector on the back of the module.

.. list-table::
   :class: wrap-cells
   :widths: 30 70

   * - On the module (J1)
     - Amphenol 10132798-032100LF, BergStak receptacle, 2.70 mm tall
   * - Mating plug
     - Amphenol 10132797-035100LF, BergStak plug, 4.30 mm tall
   * - Stack height
     - 5.0 mm, board to board

.. list-table::
   :class: wrap-cells
   :header-rows: 1
   :widths: 10 40 10 40

   * - Pin
     - Signal
     - Pin
     - Signal
   * - 1
     - GND
     - 30
     - VDD_1V8 (the module's 1.8 V rail)
   * - 2
     - CSI_D0_P
     - 29
     - GND
   * - 3
     - CSI_D0_N
     - 28
     - NC
   * - 4
     - GND
     - 27
     - NC on the 00429; MARK on the 00447
   * - 5
     - CSI_D1_P
     - 26
     - GND
   * - 6
     - CSI_D1_N
     - 25
     - LEDEN_CAM
   * - 7
     - GND
     - 24
     - NC
   * - 8
     - CSI_CLK_P
     - 23
     - PWREN_CAM
   * - 9
     - CSI_CLK_N
     - 22
     - GND
   * - 10
     - GND
     - 21
     - CAM_SCL
   * - 11
     - CSI_D2_P
     - 20
     - CAM_SDA
   * - 12
     - CSI_D2_N
     - 19
     - GND
   * - 13
     - GND
     - 18
     - GND
   * - 14
     - CSI_D3_P
     - 17
     - VDD_3V3 (3.3 V input)
   * - 15
     - CSI_D3_N
     - 16
     - VDD_3V3 (3.3 V input)

The shield pins are grounded. Pin numbers follow the Cargt schematic.
