# Digi-Key wish list → design mapping

The cart in `hardware/DigikeyOrder.xlsx` is a **wish list**: it is the shopping
list for breadboarding/bench work, not a placement list. The PCB is the
integrated ("non-dev-board") version of it. Every line is accounted for below.

| # | Cart line | What the board actually uses | References |
|---|---|---|---|
| 1 | `497-NUCLEO-H753ZI-ND` NUCLEO-H753ZI (dev board) | Reference design only. The MCU is on the board: STM32H743ZIT6 (LQFP-144) with its own decoupling, reset, boot strap, SWD header and 25 MHz HSE. | U1, C101–C117, R101–R105, Y101, SW101, J101, D101, D102 |
| 2 | `497-B-CAMS-OMV-ND` B-CAMS-OMV (camera bundle) | Reference only. The board exposes the DCMI + I2C interface on a 30-pin 0.5 mm FPC connector, with 33 Ω series termination and I²C pull-ups. | J601, R601–R611, R612, R613, R614, C601, C602, F601 |
| 3 | `1528-5991-ND` Adafruit 5991 (HUSB238 PD breakout) | Reference only. Integrated USB-C PD sink around the STUSB4500 (same role: negotiate 5 V, enable VBUS). | U2, J201, U202, C201–C206, R201–R208, D201 |
| 4 | `1528-2346-ND` Adafruit Parts Pal kit | The kit's parts reappear in SMD where they are used: LD1117-3.3 → U301, LM358 → U302/U501, 5 mm LEDs → D101/D102/D201/D301, 6 mm button → SW101, jumper/header stock → J401/J402/J403. Values (560 R, 1 k, 10 k, 47 k, 1 µF, 0.1 µF, 10 µF, 100 µF) are reused with 0805/1206 packages. **Not used:** L7805 (no headroom on a 5 V rail), TLC555, PN2222/PN2907, 1N4001/1N4148. | U301, U302, U501, D101, D102, D201, D301, SW101, J401–J403 |
| 5 | `1528-1743-ND` hook-up wire | Bench wiring only – no PCB part. | – |
| 6 | `1528-5578-ND` mini PIR (BS612) ×5 | The sensors live on a **separate PIR PCB**; the main board carries the link and the "any motion" logic. | J501 (10-pin FPC), F501, C501, R501–R514, C502–C508, U501 |
| 7 | `1528-4699-ND` air pump / vacuum motor ×2 | Off-board loads on 2-pin JST-PH connectors, switched low-side by DPAK MOSFETs with Schottky freewheel diodes. | J402, J403, Q401, Q402, D401, D402, R402–R406 |
| 8 | `1738-1300-ND` SER0043 servo | Off-board, 3-pin SMD header with filtered PWM and bulk capacitance. | J401, R401, C401, C402 |
| 9 | `IRL540NPBF-ND` IRL540N ×10 (TO-220) | SMD equivalent **IRLR540N** (DPAK, same die/pinout) used for both pump switches. | Q401, Q402 |
| 10 | `BS170-ND` BS170 ×10 (TO-92) | SMD equivalent **BSS138** used as the 3V3→5V gate driver for each pump MOSFET. | Q403, Q404, R402, R404 |
| 11 | `LM741CNNS/NOPB-ND` LM741 ×10 (DIP-8) | SMD equivalent **LM358** (SOIC-8): ×20 pump current-sense amplifier + over-current comparator, and the PIR summing comparator. Spares remain. | U302 (units A/B/C), U501 |
| 12 | `1568-11363-ND` magnet wire | Not used (no hand-wound magnetics on this board). | – |
| 13 | `495-3872-ND` ferrite toroid | Not used (a 5 V USB-PD rail needs no switching inductor). | – |
| 14 | `4878-1N4007CT-ND` 1N4007 ×10 (DO-41) | SMD equivalent **SS34** Schottky (SMA) across the pump loads (better freewheel diode than a 1N4007). | D401, D402 |

## Power architecture

* USB-C PD sink (STUSB4500, auto-run, PDO1 = **5 V**) → `AO3401A` P-FET pass
  switch (reverse blocking + VBUS_EN_SNK control) → `+5V` rail.
* `+3V3` comes from the `LD1117S33` fed from **VBUS** (before the pass FET), so the
  PD controller is powered as soon as a cable is connected; the same rail feeds the
  MCU, camera, WiFi and PIR board.
* The pass FET is controlled by `PD_VBUS_EN` (STUSB4500 pin 16) with a 100 k
  pull-up to VBUS, so the rail stays off until the controller allows it.

## Cross-sheet nets

Inter-sheet connections are **global labels** (so the top level sheet you drew
stays untouched): `USB_DP/USB_DM`, `I2C1_SCL/SDA`, `PD_ALERT`, `PD_VBUS_EN`,
`PIR1..5_REL`, `PIR_MOTION`, `PAN_PWM`, `PUMP1/2_PWM`, `MOTOR_ISENSE(_P)`,
`MOTOR_FAULT`, `DCMI_D0..D7`, `DCMI_PIXCLK/HSYNC/VSYNC`, `CAM_RESET`,
`CAM_PWDN`, `I2C2_SCL/SDA`, `WIFI_TX/RX/EN/BOOT`, plus the `+5V`, `+3V3`,
`VBUS` and `GND` power symbols.

## Notes / assumptions to check

* **Camera FPC pinout** (camera sheet): 1 = 3V3, 2/18–30 = GND, 3–10 = D7…D0,
  11 = PIXCLK, 12 = HSYNC, 13 = VSYNC, 14 = RESET, 15 = PWDN, 16 = SCL,
  17 = SDA. Verify against the module/FFC you actually buy.
* **Pump drive polarity**: BSS138 pulls each IRLR540N gate up to 5 V, so
  `PUMPn_PWM` is **active low** (high = pump off).
* **PIR board** is a separate KiCad project (not part of this repository yet);
  the FPC pinout is documented on the PIR sheet.
* 0805 is the minimum passive size (1206 for the 10 µF/power parts, DPAK/SMA/
  SOT-23/SOIC for the semiconductors).
