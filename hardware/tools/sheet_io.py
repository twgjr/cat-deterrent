#!/usr/bin/env python3
"""Actuator, PIR interface, camera FPC and WiFi sheets."""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from design import (FP_DPAK, FP_ESP32, FP_FPC10, FP_FPC30, FP_FUSE, FP_JST2,
                    FP_SERVO, FP_SMA, FP_SOIC8, FP_SOT23, capacitor, bulk_cap, led,
                    new_sheet, nk, note_block, part, resistor)


def build_pan():
    s = new_sheet("pan")
    part(s, "Connector_Generic:Conn_01x03", "J401", "SERVO", FP_SERVO, (45, 60), 0,
         [("1", "SERVO_PWM"), ("2", "+5V"), ("3", "GND")],
         mpn="PinHeader_1x03_2.54mm_SMD", desc="Pan servo connector (SER0043, 3-wire)")
    resistor(s, "R401", "330R", (25, 45), "PAN_PWM", "SERVO_PWM", rot=90)
    capacitor(s, "C401", "100nF", (25, 70), "SERVO_PWM", "GND")
    bulk_cap(s, "C402", "100uF/16V", (65, 60), "+5V", "GND")

    q401 = part(s, "cat_deterrent:IRLR540N", "Q401", "IRLR540N", FP_DPAK, (70, 110), 0,
                [("2", "PUMP1_D"), ("1", "PUMP1_G")],
                mpn="IRLR540N", dk="IRLR540NPBF-ND",
                desc="Logic-level N-channel MOSFET 100V/36A, DPAK - pump 1 low-side switch")
    q402 = part(s, "cat_deterrent:IRLR540N", "Q402", "IRLR540N", FP_DPAK, (210, 110), 0,
                [("2", "PUMP2_D"), ("1", "PUMP2_G")],
                mpn="IRLR540N", dk="IRLR540NPBF-ND",
                desc="Logic-level N-channel MOSFET 100V/36A, DPAK - pump 2 low-side switch")

    part(s, "Transistor_FET:BSS138", "Q403", "BSS138", FP_SOT23, (30, 110), 0,
         [("1", "PUMP1_PWM"), ("2", "GND"), ("3", "PUMP1_G")],
         mpn="BSS138", desc="Pump 1 gate level shifter / driver, SOT-23")
    part(s, "Transistor_FET:BSS138", "Q404", "BSS138", FP_SOT23, (170, 110), 0,
         [("1", "PUMP2_PWM"), ("2", "GND"), ("3", "PUMP2_G")],
         mpn="BSS138", desc="Pump 2 gate level shifter / driver, SOT-23")
    resistor(s, "R402", "1k", (30, 95), "+5V", "PUMP1_G")
    resistor(s, "R403", "10k", (50, 95), "PUMP1_G", "GND")
    resistor(s, "R404", "1k", (170, 95), "+5V", "PUMP2_G")
    resistor(s, "R405", "10k", (190, 95), "PUMP2_G", "GND")

    for pump, conn, diode, x in (("1", "J402", "D401", 110), ("2", "J403", "D402", 250)):
        part(s, "Connector_Generic:Conn_01x02", conn, "PUMP%s" % pump, FP_JST2,
             (x, 75), 0, [("1", "PUMP%s_D" % pump), ("2", "+5V")],
             mpn="JST-PH-S2B", desc="Air pump connector, JST PH 2-pin")
        part(s, "Diode:SS34", diode, "SS34", FP_SMA, (x, 90), 270,
             [("1", "+5V"), ("2", "PUMP%s_D" % pump)],
             mpn="SS34", desc="40V/3A Schottky freewheel diode, SMA")

    # pump return rail with the current-sense shunt
    s1 = q401.pin("3")
    s2 = q402.pin("3")
    s.wire(s1, (s1[0], 140))
    s.wire(s2, (s2[0], 140))
    s.wire((s1[0], 140), (s2[0], 140))
    mid = round((s1[0] + s2[0]) / 2.0, 2)
    s.wire((mid, 140), (mid, 148))
    s.junction((mid, 140))
    s.label("MOTOR_ISENSE_P", (mid, 144), 90, "left bottom")
    resistor(s, "R406", "0.05R", (mid, 155), "MOTOR_ISENSE_P", "GND", power=True)

    note_block(s, [
        "Servo (SER0043): +5V, 3V3 PWM filtered by R401/C401, bulk C402.",
        "Pumps (ZR370-02PM, ~500 mA each): Q401/Q402 low-side switches, SS34 freewheel diodes.",
        "BSS138 (Q403/Q404) level shift each gate to 5 V through 1k (R402/R404), so the",
        "MCU PUMPn_PWM signals are ACTIVE LOW (PWM high = pump off). Match the firmware.",
        "R406 (50 mOhm, 1206) in the pump return feeds the LM358 sense amp on the 5V sheet.",
        "IRLR540N is the DPAK version of the IRL540NPBF in the wish list.",
    ], (20, 175), 1.3)
    return s

def build_pir():
    s = new_sheet("pir")
    fpc_nets = [
        ("1", "PIR_3V3"), ("2", "GND"), ("3", "GND"),
        ("4", "PIR1_REL"), ("5", "PIR2_REL"), ("6", "PIR3_REL"),
        ("7", "PIR4_REL"), ("8", "PIR5_REL"), ("9", "GND"),
    ]
    j501 = part(s, "Connector_Generic:Conn_01x10", "J501", "PIR_BOARD", FP_FPC10,
                (60, 100), 0, fpc_nets, mpn="FH12-10S-0.5SH",
                desc="FPC link to the PIR sensor board (3V3, GND, REL1..REL5)")
    s.no_connect(j501.pin("10"))
    part(s, "Device:Polyfuse_Small", "F501", "500mA", FP_FUSE, (30, 80), 0,
         [("1", "+3V3"), ("2", "PIR_3V3")],
         mpn="0805L050", desc="Resettable fuse for the remote PIR board")
    capacitor(s, "C501", "10uF", (45, 80), "PIR_3V3", "GND", bulk=True)

    for index in range(5):
        y = 95 + index * 14
        resistor(s, "R%d" % (501 + index), "100R", (100, y),
                 "PIR%d_REL" % (index + 1), "PIR%d_F" % (index + 1), rot=90)
        capacitor(s, "C%d" % (502 + index), "100nF", (130, y),
                  "PIR%d_F" % (index + 1), "GND")

    u501 = part(s, "Amplifier_Operational:LM358", "U501", "LM358", FP_SOIC8, (215, 115),
                0, [("3", "PIR_SUM"), ("2", "PIR_REF")],
                mpn="LM358DR", desc="PIR 'any motion' summing comparator, SOIC-8")
    s.stub(u501, "1", "PIR_MOTION", 5.08, nk("PIR_MOTION"))
    for index in range(5):
        resistor(s, "R%d" % (506 + index), "10k", (170, 90 + index * 14),
                 "PIR%d_F" % (index + 1), "PIR_SUM")
    resistor(s, "R511", "10k", (245, 90), "PIR_SUM", "GND")
    resistor(s, "R512", "10k", (190, 140), "+3V3", "PIR_REF")
    resistor(s, "R513", "10k", (205, 140), "PIR_REF", "GND")
    capacitor(s, "C507", "100nF", (220, 140), "PIR_REF", "GND")
    resistor(s, "R514", "10k", (260, 115), "+3V3", "PIR_MOTION")
    part(s, "Amplifier_Operational:LM358", "U501", "LM358", FP_SOIC8, (255, 150), 0,
         [("8", "+3V3"), ("4", "GND")], unit=3, mpn="LM358DR",
         desc="PIR comparator - power unit")
    capacitor(s, "C508", "100nF", (270, 165), "+3V3", "GND")

    note_block(s, [
        "The BS612 PIR sensors are on a SEPARATE PCB (second KiCad project) connected here",
        "through a 10-pin 0.5 mm FPC: 1=3V3, 2/3/9=GND, 4..8=REL1..REL5 (3.3 V digital out).",
        "Each return line has a 100R/100nF filter; U501 sums the five filtered outputs and",
        "compares them against a 1.65 V reference, giving a single PIR_MOTION interrupt.",
        "F501 protects the remote board; C501/C508 are the local bulk decoupling.",
    ], (25, 185), 1.3)
    return s


def build_camera():
    s = new_sheet("cam")
    nets = [("1", "CAM_3V3"), ("2", "GND"),
            ("3", "CAM_D7"), ("4", "CAM_D6"), ("5", "CAM_D5"), ("6", "CAM_D4"),
            ("7", "CAM_D3"), ("8", "CAM_D2"), ("9", "CAM_D1"), ("10", "CAM_D0"),
            ("11", "CAM_PIXCLK"), ("12", "CAM_HSYNC"), ("13", "CAM_VSYNC"),
            ("14", "CAM_RESET"), ("15", "CAM_PWDN"),
            ("16", "I2C2_SCL"), ("17", "I2C2_SDA")]
    nets += [(str(n), "GND") for n in range(18, 31)]
    part(s, "Connector_Generic:Conn_01x30", "J601", "CAMERA_FPC", FP_FPC30, (60, 150),
         0, nets, mpn="FH12-30S-0.5SH",
         desc="30-pin 0.5 mm FPC for the camera module (DCMI + I2C + 3V3)")

    part(s, "Device:Polyfuse_Small", "F601", "500mA", FP_FUSE, (100, 60), 0,
         [("1", "+3V3"), ("2", "CAM_3V3")],
         mpn="0805L050", desc="Resettable fuse for the camera module")
    capacitor(s, "C601", "10uF", (115, 60), "CAM_3V3", "GND", bulk=True)
    capacitor(s, "C602", "100nF", (130, 60), "CAM_3V3", "GND")
    resistor(s, "R612", "2.2k", (145, 60), "+3V3", "I2C2_SCL")
    resistor(s, "R613", "2.2k", (160, 60), "+3V3", "I2C2_SDA")
    resistor(s, "R614", "10k", (175, 60), "CAM_RESET", "GND")

    pairs = [("D%d" % n, "DCMI_D%d" % n) for n in range(7, -1, -1)]
    pairs += [("PIXCLK", "DCMI_PIXCLK"), ("HSYNC", "DCMI_HSYNC"), ("VSYNC", "DCMI_VSYNC")]
    for index, (left, right) in enumerate(pairs):
        y = 95 + index * 14
        resistor(s, "R%d" % (601 + index), "33R", (200, y), "CAM_" + left, right, rot=90)

    note_block(s, [
        "Camera module connects through a 30-pin 0.5 mm FPC (Hirose FH12-30S).",
        "Pinout assumed: 1=3V3, 2/18..30=GND, 3..10=D7..D0, 11=PIXCLK, 12=HSYNC, 13=VSYNC,",
        "14=RESET, 15=PWDN, 16=SCL, 17=SDA. Check against the camera/FFC pinout before ordering.",
        "Every DCMI line has a 33R series termination at the connector; I2C2 is pulled up here.",
        "Wish-list reference: B-CAMS-OMV bundle - replaced by an on-board FPC interface.",
    ], (25, 250), 1.3)
    return s


def build_wifi():
    s = new_sheet("wifi")
    u701 = part(s, "RF_Module:ESP32-C6-MINI-1", "U701", "ESP32-C6-MINI-1", FP_ESP32,
                (130, 110), 0, [
                    ("8", "WIFI_EN"), ("12", "WIFI_BOOT"),
                    ("30", "WIFI_TX"), ("31", "WIFI_RX"),
                    ("3", "+3V3"), ("1", "GND"),
                ], mpn="ESP32-C6-MINI-1-N4", desc="WiFi 6 / BLE module, 4 MB flash")
    for number in u701.pins_of():
        if number in ("8", "12", "30", "31", "3", "1", "2", "11", "14"):
            continue
        if number.startswith("36") or int(number) >= 36:
            continue
        s.no_connect(u701.pin(number))

    resistor(s, "R701", "10k", (95, 80), "+3V3", "WIFI_EN")
    capacitor(s, "C701", "1uF", (110, 80), "WIFI_EN", "GND")
    resistor(s, "R702", "10k", (160, 80), "+3V3", "WIFI_BOOT")
    capacitor(s, "C702", "10uF", (175, 80), "+3V3", "GND", bulk=True)
    capacitor(s, "C703", "100nF", (190, 80), "+3V3", "GND")

    note_block(s, [
        "WiFi: ESP32-C6-MINI-1 (module kept - RF layout is not hand-routable on a carrier).",
        "UART: module RXD0 <- WIFI_TX (MCU PA9), module TXD0 -> WIFI_RX (MCU PA10).",
        "EN (pin 8) has R701 + C701 power-on reset delay; IO0 (pin 12) = download boot strap.",
        "Not in the Digi-Key cart - add ESP32-C6-MINI-1-N4 (or a pin-compatible sibling).",
    ], (25, 165), 1.3)
    return s

