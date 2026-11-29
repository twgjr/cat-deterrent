# BOM gaps – parts to add to the Digi-Key order

Everything below is needed by the schematics but is **not** in
`hardware/DigikeyOrder.xlsx`. Quantities come from `docs/bom.md`.

## Surface-mount passives (new – 0805 unless noted, 1 % resistors)

| Qty | Value | Notes |
|---|---|---|
| 1 | 0 Ω | VDDA filter (R101) |
| 7 | 100 Ω | gate / discharge / series (R207, R302, R501–R505) |
| 2 | 100 k | PD divider + pass-FET pull-up (R202, R301) |
| 22 | 10 k | straps, dividers, filters |
| 1 | 1 M | comparator hysteresis (R312) |
| 7 | 1 k | LED, gate, amp resistors |
| 4 | 2.2 k | I²C pull-ups (PD + camera) |
| 2 | 20 k | current-sense gain |
| 1 | 330 R | servo PWM series |
| 11 | 33 Ω | DCMI series termination |
| 1 | 560 R | status LED |
| 1 | 910 k | VBUS sense divider |
| 1 | 0.05 Ω **1206** | pump current shunt (2 W) |
| 29 | 100 nF 0805 | decoupling/filters |
| 2 | 18 pF 0805 | HSE load caps |
| 5 | 1 µF 0805 | LDO/PD/reference caps |
| 1 | 2.2 µF 0805 | VCAP |
| 8 | 10 µF **1206** | bulk ceramics |
| 3 | 100 µF/16 V **SMD electrolytic 6.3×7.7** | bulk on 5 V / servo |
| 2 | 500 mA polyfuse 0805 | PIR + camera 3V3 |

## Semiconductors / ICs (SMD replacements for the wish-list THT parts)

| Qty | Part | Package | Replaces |
|---|---|---|---|
| 1 | STM32H743ZIT6 | LQFP-144 | NUCLEO-H753ZI |
| 1 | STUSB4500QTR | QFN-24 | Adafruit 5991 / HUSB238 breakout |
| 1 | LD1117S33TR | SOT-223 | Parts-Pal LD1117-3.3 (TO-220) |
| 1 | AO3401A | SOT-23 | (new) VBUS pass PFET |
| 2 | IRLR540N | DPAK (TO-252) | IRL540NPBF (TO-220) |
| 2 | BSS138 | SOT-23 | BS170 (TO-92) |
| 2 | LM358DR | SOIC-8 | LM741 (DIP-8) |
| 2 | SS34 | SMA | 1N4007 (DO-41) |
| 1 | USBLC6-2SC6 | SOT-23-6 | (new) USB ESD |
| 1 | ESP32-C6-MINI-1-N4 | module | (new) WiFi |
| 3 | green LED 0805 | 0805 | Parts-Pal 5 mm LEDs |
| 1 | red LED 0805 | 0805 | Parts-Pal 5 mm LED |
| 1 | SMD tactile switch (PTS125SM43SMTR) | SMD | Parts-Pal 6 mm button |
| 1 | 25 MHz crystal, 5032 2-pin | SMD | (new) HSE |

## Connectors / cables

| Qty | Part | Notes |
|---|---|---|
| 1 | USB-C receptacle HRO TYPE-C-31-M-12 | 16-pin, USB 2.0 + PD |
| 1 | Hirose FH12-10S-0.5SH | 10-pin FPC to the PIR board |
| 1 | Hirose FH12-30S-0.5SH | 30-pin FPC to the camera |
| 2 | JST PH S2B-PH-SM4-TB | air pumps |
| 1 | 2×03 1.27 mm SMD header | SWD (or a Tag-Connect TC2030-NL cable footprint is *not* used – it has no 3D model) |
| 1 | 1×03 2.54 mm SMD header | pan servo |
| 2 | 0.5 mm FFC cables (10-pin, 30-pin, contacts on the correct side) | PIR board / camera |

## Second PCB: the PIR sensor board

The BS612 sensors (already in the cart, qty 5) go on their own PCB. That board
needs its own 10-pin 0.5 mm FPC connector (mating with `J501`), 5× 100 nF
decoupling capacitors, the SENS/ONTIME resistor options and the mounting for
the five sensors. It is a separate KiCad project; the pinout is documented on
the `PIR1` sheet.

## Deliberately not used from the wish list

* L7805 (TO-220) – a 5 V → 5 V linear regulator has no headroom; the PD sink
  provides the 5 V rail directly.
* TLC555 – the pump timing is done in firmware; the LM358 does the analogue
  work.
* PN2222/PN2907, 1N4001/1N4148 – not needed in this topology.
* Magnet wire and the ferrite toroid – no hand-wound magnetics.
* Hook-up wire – bench use only.
