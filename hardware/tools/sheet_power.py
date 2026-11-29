#!/usr/bin/env python3
"""USB-C power delivery and 5V/3V3 supply sheets."""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from design import (FP_C, FP_CP, FP_LED, FP_SMA, FP_SOIC8, FP_SOT223, FP_SOT23,
                    FP_SOT23_6, FP_USBC, capacitor, bulk_cap, led, nk, new_sheet,
                    note_block, part, resistor)


def build_usbc():
    s = new_sheet("usbc")
    j201 = part(s, "Connector:USB_C_Receptacle_USB2.0_16P", "J201", "USB-C", FP_USBC,
                (55, 100), 0, [
                    ("A4", "VBUS"), ("A5", "CC1"), ("B5", "CC2"),
                    ("A6", "USB_DP_CONN"), ("B6", "USB_DP_CONN"),
                    ("A7", "USB_DM_CONN"), ("B7", "USB_DM_CONN"),
                    ("A1", "GND"), ("SH", "GND"),
                ], mpn="TYPE-C-31-M-12",
                desc="USB-C receptacle, 16 pin, USB 2.0 + PD (HRO TYPE-C-31-M-12)")
    s.no_connect(j201.pin("A8"))
    s.no_connect(j201.pin("B8"))

    u2 = s.add_embedded("Interface_USB:STUSB4500QTR", os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "main-board", "usbc.kicad_sch"),
        (142.24, 82.55), "U2", "STUSB4500QTR",
        "Package_DFN_QFN:QFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm",
        mpn="STUSB4500QTR", dk="497-STUSB4500QTR-ND",
        description="Stand-alone USB PD sink controller, QFN-24")

    u2_nets = {
        "2": "CC1", "4": "CC2", "6": "PD_RESET", "7": "I2C1_SCL", "8": "I2C1_SDA",
        "9": "PD_DISCH", "10": "GND", "12": "GND", "13": "GND",
        "14": "PD_POWER_OK", "16": "PD_VBUS_EN", "18": "VBUS_SENSE",
        "19": "PD_ALERT", "21": "VREG_1V2", "22": "+5V", "23": "VREG_2V7",
        "24": "+3V3",
    }
    handled = set()
    for number in sorted(u2_nets, key=int):
        pos = u2.pin(number)
        if pos in handled:
            continue
        handled.add(pos)
        s.stub(u2, number, u2_nets[number], 5.08, nk(u2_nets[number]))
    for number in ("1", "5", "11", "15", "17", "20"):
        s.no_connect(u2.pin(number))
        handled.add(u2.pin(number))

    # CC lines, VBUS divider, LDO caps, I2C pull-ups, status LED
    capacitor(s, "C201", "1uF", (100, 40), "VREG_1V2", "GND")
    capacitor(s, "C202", "1uF", (115, 40), "VREG_2V7", "GND")
    capacitor(s, "C203", "1uF", (130, 40), "+3V3", "GND")
    capacitor(s, "C204", "100nF", (145, 40), "PD_RESET", "GND")
    resistor(s, "R201", "910k", (160, 40), "VBUS", "VBUS_SENSE")
    resistor(s, "R202", "100k", (175, 40), "VBUS_SENSE", "GND")
    resistor(s, "R203", "10k", (190, 40), "+3V3", "PD_ALERT")
    resistor(s, "R204", "10k", (205, 40), "+3V3", "PD_RESET")
    resistor(s, "R205", "2.2k", (220, 40), "+3V3", "I2C1_SCL")
    resistor(s, "R206", "2.2k", (235, 40), "+3V3", "I2C1_SDA")
    resistor(s, "R207", "100R", (250, 40), "PD_DISCH", "VBUS", rot=90)
    resistor(s, "R208", "1k", (30, 40), "+3V3", "PD_LED_A")
    led(s, "D201", (45, 40), "PD_LED_A", "PD_POWER_OK", "GREEN", "LTST-C171KGKT")

    u202 = part(s, "Power_Protection:USBLC6-2SC6", "U202", "USBLC6-2SC6", FP_SOT23_6,
                (110, 160), 0, [
                    ("1", "USB_DP_CONN"), ("6", "USB_DP"),
                    ("3", "USB_DM_CONN"), ("4", "USB_DM"),
                    ("5", "VBUS"), ("2", "GND"),
                ], mpn="USBLC6-2SC6", dk="497-USBLC6-2SC6CT-ND",
                desc="USB 2.0 ESD protection array, SOT-23-6")

    capacitor(s, "C205", "10uF", (60, 160), "VBUS", "GND", bulk=True)
    capacitor(s, "C206", "100nF", (75, 160), "VBUS", "GND")
    bulk_cap(s, "C207", "100uF/16V", (200, 130), "+5V", "GND")
    capacitor(s, "C208", "10uF", (215, 130), "+5V", "GND", bulk=True)

    s.power("PWR_FLAG", (90, 185), 0)
    s.power("PWR_FLAG", (105, 185), 180)
    s.wire((90, 175), (90, 185))
    s.wire((105, 175), (105, 185))
    s.power("VBUS", (90, 175), 0)
    s.power("GND", (105, 175), 0)

    note_block(s, [
        "USB-C PD sink: STUSB4500 negotiates PDO1 (5 V) and controls the P-FET on the 5V sheet.",
        "VDD is fed from +3V3 (LD1117 on the 5V sheet, supplied from VBUS) so the controller",
        "starts before the pass FET is enabled. VBUS is sensed through R201/R202 (910k/100k).",
        "USB 2.0 D+/D- go to the MCU through U202; CC1/CC2 connect directly to the STUSB4500.",
        "Wish-list reference: Adafruit 5991 (HUSB238 breakout) - replaced by the integrated sink.",
    ], (25, 200), 1.3)
    return s


def build_power():
    s = new_sheet("pwr")
    q301 = part(s, "Transistor_FET:AO3401A", "Q301", "AO3401A", FP_SOT23, (60, 60), 0, [
        ("2", "VBUS"),        # source
        ("3", "+5V"),         # drain
        ("1", "PD_FET_G"),    # gate
    ], mpn="AO3401A", dk="785-AO3401A-ND",
        desc="P-channel MOSFET, -30V/-4A, VBUS pass switch")

    resistor(s, "R301", "100k", (80, 45), "VBUS", "PD_FET_G")
    resistor(s, "R302", "100R", (95, 45), "PD_VBUS_EN", "PD_FET_G")
    bulk_cap(s, "C301", "100uF/16V", (112, 45), "+5V", "GND")
    capacitor(s, "C302", "10uF", (127, 45), "+5V", "GND", bulk=True)
    capacitor(s, "C303", "100nF", (142, 45), "+5V", "GND")

    u301 = part(s, "Regulator_Linear:LD1117S33TR_SOT223", "U301", "LD1117S33", FP_SOT223,
                (175, 60), 0, [("3", "VBUS"), ("2", "+3V3"), ("1", "GND")],
                mpn="LD1117S33TR", dk="497-1226-1-ND",
                desc="3.3V 800mA low-dropout regulator, SOT-223")
    capacitor(s, "C304", "10uF", (200, 60), "+3V3", "GND", bulk=True)
    capacitor(s, "C305", "100nF", (215, 60), "+3V3", "GND")

    resistor(s, "R303", "1k", (240, 45), "+5V", "LED5V_A")
    led(s, "D301", (255, 45), "LED5V_A", "GND", "GREEN", "LTST-C171KGKT")

    # pump current sense amplifier (LM358 unit A) and over-current comparator (unit B)
    u302a = part(s, "Amplifier_Operational:LM358", "U302", "LM358", FP_SOIC8, (60, 130),
                 0, [("3", "SENSE_P_F"), ("2", "SENSE_N_F")],
                 mpn="LM358DR", dk="296-12704-1-ND",
                 desc="Dual operational amplifier, SOIC-8 (BOM addition, SMD replacement "
                      "for the LM741 in the wish list)")
    resistor(s, "R304", "1k", (30, 115), "MOTOR_ISENSE_P", "SENSE_P_F")
    resistor(s, "R305", "20k", (45, 115), "SENSE_P_F", "GND")
    resistor(s, "R306", "1k", (30, 150), "GND", "SENSE_N_F")
    resistor(s, "R307", "20k", (75, 150), "SENSE_N_F", "MOTOR_ISENSE")
    s.stub(u302a, "1", "MOTOR_ISENSE", 5.08, nk("MOTOR_ISENSE"))
    capacitor(s, "C306", "100nF", (90, 115), "MOTOR_ISENSE", "GND")

    u302b = part(s, "Amplifier_Operational:LM358", "U302", "LM358", FP_SOIC8, (150, 130),
                 0, [("5", "OCP_IN"), ("6", "OCP_REF")], unit=2,
                 mpn="LM358DR", dk="296-12704-1-ND",
                 desc="Dual operational amplifier, SOIC-8")
    resistor(s, "R308", "10k", (120, 115), "MOTOR_ISENSE", "OCP_IN")
    resistor(s, "R309", "10k", (135, 115), "+3V3", "OCP_REF")
    resistor(s, "R310", "10k", (150, 115), "OCP_REF", "GND")
    capacitor(s, "C307", "100nF", (165, 115), "OCP_REF", "GND")
    resistor(s, "R311", "10k", (180, 130), "+3V3", "MOTOR_FAULT")
    resistor(s, "R312", "1M", (195, 145), "MOTOR_FAULT", "OCP_IN", rot=90)
    s.stub(u302b, "7", "MOTOR_FAULT", 5.08, nk("MOTOR_FAULT"))

    u302c = part(s, "Amplifier_Operational:LM358", "U302", "LM358", FP_SOIC8, (240, 130),
                 0, [("8", "+3V3"), ("4", "GND")], unit=3,
                 mpn="LM358DR", dk="296-12704-1-ND",
                 desc="Dual operational amplifier, SOIC-8 (power unit)")
    capacitor(s, "C308", "100nF", (255, 145), "+3V3", "GND")

    s.power("+5V", (40, 185), 0)
    s.power("PWR_FLAG", (40, 192), 180)
    s.wire((40, 185), (40, 192))
    s.power("+3V3", (60, 185), 0)
    s.power("PWR_FLAG", (60, 192), 180)
    s.wire((60, 185), (60, 192))
    s.power("VBUS", (80, 185), 0)
    s.power("PWR_FLAG", (80, 192), 180)
    s.wire((80, 185), (80, 192))
    s.power("GND", (100, 185), 0)
    s.power("PWR_FLAG", (100, 192), 0)
    s.wire((100, 185), (100, 192))

    note_block(s, [
        "5V rail: USB-C PD negotiates 5 V (PDO1); Q301 is the reverse-blocking / enable FET",
        "driven by STUSB4500 VBUS_EN_SNK (R301 keeps it off until the controller allows it).",
        "3V3: LD1117S33 fed from VBUS (before the pass FET) so the PD controller is alive as",
        "soon as a cable is plugged in; 800 mA for the MCU, WiFi, camera and PIR board.",
        "LM358 A: x20 differential amp on the pump shunt R405 (Pan sheet) -> MOTOR_ISENSE.",
        "LM358 B: over-current comparator (MOTOR_ISENSE vs 1.65 V) -> MOTOR_FAULT.",
        "Wish list parts not placed: L7805 (no headroom at 5 V), TLC555, toroid/magnet wire.",
    ], (25, 200), 1.3)
    return s

