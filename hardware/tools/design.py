#!/usr/bin/env python3
"""Design definition for the cat-deterrent main board (schematic only).

The board is the integrated (non-dev-board) version of the Digi-Key wish list:
STM32H743ZI and STUSB4500 are on-board, the PIR sensors live on a separate
board reached through an FPC, the camera is an FPC connector, and everything
else is surface mount.
"""

from __future__ import annotations

import os

PROJECT = "main-board"
TOP_UUID = "100ebe8f-9903-41f4-8650-4a6d55748e85"
HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.normpath(os.path.join(HERE, "..", "main-board"))
MCU_SOURCE = os.path.join(BOARD, "microntroller.kicad_sch")

POWER_NETS = {"GND", "+3V3", "+5V", "VBUS"}

GLOBAL_NETS = {
    "USB_DP", "USB_DM", "I2C1_SCL", "I2C1_SDA",
    "PD_ALERT", "PD_VBUS_EN",
    "PIR1_REL", "PIR2_REL", "PIR3_REL", "PIR4_REL", "PIR5_REL", "PIR_MOTION",
    "PAN_PWM", "PUMP1_PWM", "PUMP2_PWM", "MOTOR_ISENSE", "MOTOR_ISENSE_P",
    "MOTOR_FAULT",
    "DCMI_D0", "DCMI_D1", "DCMI_D2", "DCMI_D3", "DCMI_D4", "DCMI_D5",
    "DCMI_D6", "DCMI_D7", "DCMI_PIXCLK", "DCMI_HSYNC", "DCMI_VSYNC",
    "CAM_RESET", "CAM_PWDN", "I2C2_SCL", "I2C2_SDA",
    "WIFI_TX", "WIFI_RX", "WIFI_EN", "WIFI_BOOT",
}

SHEETS = {
    "mcu": dict(file="microntroller.kicad_sch",
                uuid="ab3d6ede-69b3-4863-9a6e-b7540cd26c46",
                path="14b14a21-7a4c-4a91-a429-6364d9c5f435",
                paper="A3", title="Microcontroller - STM32H743ZIT6"),
    "usbc": dict(file="usbc.kicad_sch",
                 uuid="eab24952-0606-4682-afdf-8ce9880b5e7f",
                 path="84a0b107-b14a-4173-ab72-3d3123e6799f",
                 paper="A4", title="USB-C power delivery - STUSB4500"),
    "pwr": dict(file="5v-supply.kicad_sch",
                uuid="7f712e87-a59a-400d-932f-94539ce0320f",
                path="b179956a-e1b7-4905-9113-be2777e66e51",
                paper="A4", title="5V rail and 3V3 regulator"),
    "pan": dict(file="pan.kicad_sch",
                uuid="eef73e15-a1bb-4e11-bece-7e218078ae0c",
                path="6205c81b-9a1d-43dc-927c-bd790a5920f5",
                paper="A4", title="Pan servo and air pumps"),
    "pir": dict(file="pir.kicad_sch",
                uuid="7b4530d6-ccbc-4fd0-87fa-537601aa1939",
                path="de757f6e-99ff-4ec6-8f1b-978e1033a297",
                paper="A4", title="PIR sensor board interface"),
    "cam": dict(file="camera.kicad_sch",
                uuid="a0f9d6c1-d562-4678-bfce-3b2771aed7eb",
                path="c3eb7585-1917-4a38-81bc-66ebd6758111",
                paper="A3", title="Camera DCMI FPC interface"),
    "wifi": dict(file="wifi.kicad_sch",
                 uuid="218d3142-592c-407a-a6d6-0b5e8fda31df",
                 path="e789906e-90ad-409a-bd24-e504331b3f19",
                 paper="A4", title="WiFi - ESP32-C6-MINI-1"),
}

# footprints (all verified to exist in the KiCad 10 libraries with a 3D model)
FP_R = "Resistor_SMD:R_0805_2012Metric"
FP_R_PWR = "Resistor_SMD:R_1206_3216Metric"
FP_C = "Capacitor_SMD:C_0805_2012Metric"
FP_C_BULK = "Capacitor_SMD:C_1206_3216Metric"
FP_CP = "Capacitor_SMD:CP_Elec_6.3x7.7"
FP_LED = "LED_SMD:LED_0805_2012Metric"
FP_XTAL = "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm"
FP_SW = "Button_Switch_SMD:SW_Push_1P1T_NO_CK_PTS125Sx43SMTR"
FP_SWD = "Connector_PinHeader_1.27mm:PinHeader_2x03_P1.27mm_Vertical_SMD"
FP_SERVO = "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical_SMD_Pin1Left"
FP_JST2 = "Connector_JST:JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal"
FP_FPC10 = "Connector_FFC-FPC:Hirose_FH12-10S-0.5SH_1x10-1MP_P0.50mm_Horizontal"
FP_FPC30 = "Connector_FFC-FPC:Hirose_FH12-30S-0.5SH_1x30-1MP_P0.50mm_Horizontal"
FP_FUSE = "Fuse:Fuse_0805_2012Metric"
FP_USBC = "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12"
FP_SOT23 = "Package_TO_SOT_SMD:SOT-23"
FP_SOT23_6 = "Package_TO_SOT_SMD:SOT-23-6"
FP_DPAK = "Package_TO_SOT_SMD:TO-252-2"
FP_SMA = "Diode_SMD:D_SMA"
FP_SOT223 = "Package_TO_SOT_SMD:SOT-223-3_TabPin2"
FP_SOIC8 = "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"
FP_ESP32 = "RF_Module:ESP32-C6-MINI-1"
FP_QFP144 = "Package_QFP:LQFP-144_20x20mm_P0.5mm"
FP_QFN24 = "Package_DFN_QFN:QFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm"


def nk(net):
    """How a net is terminated: power symbol, global label or local label."""
    if net in POWER_NETS:
        return "power"
    if net in GLOBAL_NETS:
        return "global"
    return "label"


def part(s, lib, ref, value, footprint, at, rot=0, nets=(), mpn="", dk="",
         desc="", unit=1, length=2.54, fields=None, hide_value=False):
    sym = s.add(lib, ref, value, footprint, at, rot, unit=unit, mpn=mpn, dk=dk,
                description=desc, fields=fields, hide_value=hide_value)
    seen = set()
    for pin_no, net in nets:
        pos = sym.pin(pin_no)
        if pos in seen:                      # stacked pins share one connection
            continue
        seen.add(pos)
        s.stub(sym, pin_no, net, length, nk(net))
    return sym


def resistor(s, ref, value, at, net1, net2, rot=0, power=False, length=2.54):
    return part(s, "Device:R", ref, value, FP_R_PWR if power else FP_R, at, rot,
                [("1", net1), ("2", net2)],
                desc="Resistor %s 1%% %s" % (value, "1206" if power else "0805"),
                length=length)


def capacitor(s, ref, value, at, net1, net2, rot=0, bulk=False, length=2.54):
    fp = FP_C_BULK if bulk else FP_C
    return part(s, "Device:C", ref, value, fp, at, rot,
                [("1", net1), ("2", net2)],
                desc="Ceramic capacitor %s %s" % (value, "1206" if bulk else "0805"),
                length=length)


def bulk_cap(s, ref, value, at, net1, net2, rot=0):
    return part(s, "Device:C_Polarized", ref, value, FP_CP, at, rot,
                [("1", net1), ("2", net2)],
                desc="Aluminium electrolytic %s" % value)


def led(s, ref, at, net_anode, net_cathode, value="GREEN", mpn="", rot=0):
    return part(s, "Device:LED", ref, value, FP_LED, at, rot,
                [("2", net_anode), ("1", net_cathode)], mpn=mpn,
                desc="LED 0805 %s" % value.lower())


def note_block(s, lines, at, size=1.27):
    x, y = at
    for index, line in enumerate(lines):
        s.text(line, (x, y + index * size * 1.9), size)

from ksch import Sheet


def new_sheet(key):
    spec = SHEETS[key]
    return Sheet(os.path.join(BOARD, spec["file"]), spec["uuid"], PROJECT,
                 "/%s/%s" % (TOP_UUID, spec["path"]), spec["paper"], spec["title"])


def left_rail(s, pl, pin_numbers, net, x):
    """Tie a column of (left-pointing) pins to one vertical rail + one symbol."""
    ys = []
    for number in pin_numbers:
        px, py = pl.pin(number)
        s.wire((px, py), (x, py))
        ys.append(py)
    top, bottom = min(ys), max(ys)
    s.wire((x, top), (x, bottom))
    for py in ys:
        if top < py < bottom:
            s.junction((x, py))
    s.power(net, (x, top), 0)
    return (x, top), (x, bottom)


def build_mcu():
    s = new_sheet("mcu")
    u1 = s.add_embedded("MCU_ST_STM32H7:STM32H743ZITx", MCU_SOURCE,
                        (151.13, 92.71), "U1", "STM32H743ZITx", FP_QFP144, rot=90,
                        mpn="STM32H743ZIT6",
                        description="Arm Cortex-M7 MCU, 2MB flash, 1MB RAM, 480 MHz, LQFP-144")

    nets = {
        "1": "PIR1_REL", "2": "PIR2_REL", "3": "PIR3_REL", "4": "DCMI_D6",
        "5": "DCMI_D7", "10": "I2C2_SDA", "11": "I2C2_SCL",
        "23": "HSE_IN", "24": "HSE_OUT", "25": "NRST",
        "26": "MOTOR_ISENSE", "27": "MOTOR_FAULT",
        "32": "VDDA", "33": "VDDA", "34": "PUMP1_PWM",
        "35": "PUMP2_PWM", "40": "DCMI_HSYNC", "42": "DCMI_PIXCLK",
        "46": "PIR4_REL", "47": "PIR5_REL",
        "77": "WIFI_EN", "78": "WIFI_BOOT", "79": "CAM_RESET", "80": "CAM_PWDN",
        "81": "LED_STAT", "85": "PIR_MOTION", "86": "PD_ALERT",
        "96": "DCMI_D0", "97": "DCMI_D1", "98": "DCMI_D2", "99": "DCMI_D3",
        "100": "PAN_PWM", "101": "WIFI_TX", "102": "WIFI_RX",
        "103": "USB_DM", "104": "USB_DP", "105": "SWDIO", "106": "VCAP",
        "109": "SWCLK", "112": "DCMI_D4", "117": "DCMI_D5",
        "124": "DCMI_VSYNC", "133": "SWO", "136": "I2C1_SCL", "137": "I2C1_SDA",
        "138": "BOOT0", "143": "+3V3",
    }
    rail_pins = ["6", "17", "30", "39", "95", "108", "121", "131", "144"]
    left_rail(s, u1, rail_pins, "+3V3", 52.07)

    handled = {u1.pin(n) for n in rail_pins}
    for number in sorted(nets, key=int):
        pos = u1.pin(number)
        if pos in handled:
            continue
        handled.add(pos)
        s.stub(u1, number, nets[number], 5.08, nk(nets[number]))

    # VSS pins are stacked on one point; connect that point (and VSSA) to GND
    vss = u1.pin("16")
    vssa = u1.pin("31")
    s.wire(vssa, vss)
    s.wire(vss, (vss[0] + 5.08, vss[1]))
    s.junction(vss)
    s.power("GND", (vss[0] + 5.08, vss[1]), 90)
    handled.update([vss, vssa])

    for number in u1.pins_of():
        pos = u1.pin(number)
        if pos in handled:
            continue
        handled.add(pos)
        s.no_connect(pos)

    decoupling = ["C101", "C102", "C103", "C104", "C105", "C106", "C107", "C108"]
    for index, ref in enumerate(decoupling):
        capacitor(s, ref, "100nF", (30 + index * 15, 155), "+3V3", "GND")
    row2 = [("C109", "100nF", "+3V3"), ("C110", "100nF", "+3V3"),
            ("C111", "2.2uF", "VCAP"), ("C112", "1uF", "VDDA"),
            ("C113", "100nF", "VDDA"), ("C114", "10uF", "+3V3")]
    for index, (ref, value, upper) in enumerate(row2):
        capacitor(s, ref, value, (30 + index * 15, 178), upper, "GND",
                  bulk=(value == "10uF"))
    resistor(s, "R101", "0R", (30, 203), "+3V3", "VDDA")
    resistor(s, "R102", "10k", (50, 203), "+3V3", "NRST")
    resistor(s, "R103", "10k", (70, 203), "BOOT0", "GND")
    part(s, "Switch:SW_Push", "SW101", "RESET", FP_SW, (95, 203), 0,
         [("1", "NRST"), ("2", "GND")], desc="Reset push button, SMD")
    part(s, "Device:Crystal", "Y101", "25MHz", "Crystal:Crystal_SMD_5032-2Pin_5.0x3.2mm",
         (125, 203), 0, [("1", "HSE_IN"), ("2", "HSE_OUT")],
         desc="25 MHz HSE crystal (BOM addition)")
    capacitor(s, "C115", "18pF", (125, 178), "HSE_IN", "GND")
    capacitor(s, "C116", "18pF", (140, 178), "HSE_OUT", "GND")
    capacitor(s, "C117", "100nF", (155, 178), "NRST", "GND")

    part(s, "Connector_Generic:Conn_02x03_Odd_Even", "J101", "SWD", FP_SWD, (175, 203),
         0, [("1", "+3V3"), ("2", "SWDIO"), ("3", "GND"), ("4", "SWCLK"),
             ("5", "GND"), ("6", "SWO")], mpn="TC2030/1.27mm 6-pin",
         desc="SWD programming header, 2x03 1.27 mm SMD")

    resistor(s, "R104", "560R", (30, 228), "LED_STAT", "LED1_A")
    led(s, "D101", (50, 228), "LED1_A", "GND", "GREEN", "LTST-C171KGKT")
    resistor(s, "R105", "1k", (75, 228), "+3V3", "LED2_A")
    led(s, "D102", (95, 228), "LED2_A", "GND", "RED", "LTST-C171KRKT")

    s.power("PWR_FLAG", (140, 228), 180)
    s.power("+3V3", (140, 223), 0)
    s.wire((140, 223), (140, 228))
    s.power("GND", (160, 228), 0)
    s.power("PWR_FLAG", (160, 223), 0)
    s.wire((160, 223), (160, 228))

    note_block(s, [
        "STM32H743ZIT6 (U1) - integrated replacement for the NUCLEO-H753ZI in the wish list.",
        "3V3 rail: decoupled per VDD pin, VDDA/VREF+ fed through R101 with C112/C113.",
        "Unused GPIOs are marked no-connect. PIR sensors are on a separate board (see PIR sheet).",
        "BOM additions: 25 MHz crystal Y101, 0805 passives, SWD header.",
    ], (25, 250), 1.5)
    return s

# @@APPEND@@


