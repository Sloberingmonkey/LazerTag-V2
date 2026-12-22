"""Single source for the IR relay board: parts, nets, placement. Used by make_sch.py and make_pcb.py."""
import uuid
NAME = "ir-relay"
W, H = 84.0, 46.0
NS = uuid.UUID("6f0c2f0e-6a5e-4b0e-9d0a-1d5a1c0e3201")
uid = lambda s: str(uuid.uuid5(NS, s))

R06, C06 = "Resistor_SMD:R_0603_1608Metric", "Capacitor_SMD:C_0603_1608Metric"
R12, C12, C08 = "Resistor_SMD:R_1206_3216Metric", "Capacitor_SMD:C_1206_3216Metric", "Capacitor_SMD:C_0805_2012Metric"
SOT23 = "Package_TO_SOT_SMD:SOT-23"
LEDTH = "LED_THT:LED_D5.0mm_IRGrey"
WIDE = "LED_SMD:LED_PLCC-2_3.4x3.0mm_KA"

def r(v, mpn, lcsc, fp=R06): return dict(sym="Device:R", val=v, mpn=mpn, lcsc=lcsc, fp=fp)
def c(v, mpn, lcsc, fp=C06): return dict(sym="Device:C", val=v, mpn=mpn, lcsc=lcsc, fp=fp)
R10K = r("10k", "0603WAF1002T5E", "C25804"); R1K = r("1k", "0603WAF1001T5E", "C21190")
R100 = r("100R", "0603WAF1000T5E", "C22775"); R5K1 = r("5.1k", "0603WAF5101T5E", "C23186")
R27 = r("27R 1/4W", "1206W4F270JT5E", "C17946", R12)
C100N = c("100nF", "CC0603KRX7R9BB104", "C14663"); C1U = c("1uF", "CL10A105KB8NNNC", "C15849")
C22U = c("22uF", "CL31A226KAHNNNE", "C12891", C12); C10U = c("10uF", "CL21A106KAYNNNE", "C15850", C08)
BULK = dict(sym="Device:C_Polarized", val="220uF 16V", mpn="RVT1C221M0605", lcsc="C2977551", fp="Capacitor_SMD:CP_Elec_6.3x5.4")
NARROW = dict(sym="Device:LED", val="TSAL6400 940nm", mpn="TSAL6400", lcsc="C94857", fp=LEDTH)
WIDEL = dict(sym="Device:LED", val="VSMB3940X01 940nm", mpn="VSMB3940X01-GS08", lcsc="C3029817", fp=WIDE)
NPN = dict(sym="Transistor_BJT:MMBT3904", val="MMBT3904", mpn="MMBT3904", lcsc="C20526", fp=SOT23)
BTN = dict(sym="Switch:SW_Push", val="TS-1187A", mpn="TS-1187A-B-A-B", lcsc="C318884", fp="relay:SW_TS-1187A")

# ref: (part, x, y, rotation, {pin: net}, schematic block, (sx, sy))
P = {}
def add(ref, part, x, y, rot, nets, sx, sy, **kw): P[ref] = dict(part, x=x, y=y, rot=rot, nets=nets, sx=sx, sy=sy, **kw)

# --- USB-C power and programming
add("J1", dict(sym="Connector:USB_C_Receptacle_USB2.0_16P", val="USB-C", mpn="TYPE-C-31-M-12", lcsc="C165948",
    fp="Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12"), 42, 42.35, 0,
    dict(A1="GND", A12="GND", B1="GND", B12="GND", SH="GND", A4="VBUS", A9="VBUS", B4="VBUS", B9="VBUS",
         A5="CC1", B5="CC2", A6="USB_DP", B6="USB_DP", A7="USB_DM", B7="USB_DM"), 45, 60)
add("R1", R5K1, 37.0, 34.6, 90, {"1": "CC1", "2": "GND"}, 85, 90)
add("R2", R5K1, 47.0, 34.6, 90, {"1": "CC2", "2": "GND"}, 100, 90)
add("U1", dict(sym="Power_Protection:USBLC6-2SC6", val="USBLC6-2SC6", mpn="USBLC6-2SC6", lcsc="C7519", fp="Package_TO_SOT_SMD:SOT-23-6"),
    42, 33.6, 90, {"1": "USB_DP", "6": "USB_DP", "3": "USB_DM", "4": "USB_DM", "2": "GND", "5": "VBUS"}, 100, 55)
add("F1", dict(sym="Device:Polyfuse", val="0.75A resettable", mpn="nSMD075", lcsc="C70078", fp="Fuse:Fuse_1206_3216Metric"),
    51.4, 39.2, 90, {"1": "VBUS", "2": "+5V"}, 130, 45)
add("C1", BULK, 61.5, 36.4, 90, {"1": "+5V", "2": "GND"}, 145, 50)
add("C2", BULK, 69.8, 36.4, 90, {"1": "+5V", "2": "GND"}, 165, 50)
add("C3", C22U, 55.6, 38.4, 90, {"1": "+5V", "2": "GND"}, 185, 50)
add("U2", dict(sym="Regulator_Linear:TLV1117-33", val="TLV1117LV33", mpn="TLV1117LV33DCYR", lcsc="C15578",
    fp="Package_TO_SOT_SMD:SOT-223-3_TabPin2"), 52.6, 30.4, 180, {"1": "GND", "2": "+3V3", "3": "+5V"}, 208, 45)
add("C4", C22U, 45.4, 28.0, 90, {"1": "+3V3", "2": "GND"}, 228, 50)
add("C5", C100N, 42.8, 28.0, 90, {"1": "+3V3", "2": "GND"}, 240, 50)
# --- USB serial
add("U3", dict(sym="Interface_USB:CH340C", val="CH340C", mpn="CH340C", lcsc="C84681", fp="Package_SO:SOIC-16_3.9x9.9mm_P1.27mm"),
    29.0, 32.0, 90, {"1": "GND", "2": "U0RXD", "3": "U0TXD", "4": "+3V3", "5": "USB_DP", "6": "USB_DM", "13": "DTR", "14": "RTS", "16": "+3V3"}, 60, 135)
add("C6", C100N, 35.2, 28.6, 90, {"1": "+3V3", "2": "GND"}, 25, 135)
add("Q1", NPN, 18.6, 27.6, 0, {"1": "Q1B", "2": "RTS", "3": "EN"}, 125, 125)
add("Q2", NPN, 18.6, 33.2, 0, {"1": "Q2B", "2": "DTR", "3": "IO0"}, 125, 155)
add("R3", R10K, 14.8, 27.0, 90, {"1": "DTR", "2": "Q1B"}, 105, 122)
add("R4", R10K, 14.8, 33.6, 90, {"1": "RTS", "2": "Q2B"}, 105, 152)
add("SW1", BTN, 8.4, 27.6, 0, {"1": "EN", "2": "GND"}, 150, 125, title="RESET")
add("SW2", BTN, 8.4, 34.6, 0, {"1": "IO0", "2": "GND"}, 150, 155, title="BOOT")
# --- ESP32 module, antenna overhangs the top edge
NC = "4 5 6 7 8 9 10 11 12 13 14 16 17 18 19 20 21 22 24 29 30 31 32 33 36 37".split()
add("U4", dict(sym="RF_Module:ESP32-WROOM-32E", val="ESP32-WROOM-32E-N4", mpn="ESP32-WROOM-32E-N4", lcsc="C701341",
    fp="RF_Module:ESP32-WROOM-32E"), 42, 6.7, 0,
    {"1": "GND", "15": "GND", "38": "GND", "39": "GND", "2": "+3V3", "3": "EN", "23": "IR_RX", "25": "IO0", "26": "IR_TX",
     "27": "SPARE_RX", "28": "SPARE_TX", "34": "U0RXD", "35": "U0TXD"}, 215, 150)
add("C7", C22U, 25.2, 3.4, 90, {"1": "+3V3", "2": "GND"}, 180, 222)
add("C8", C100N, 28.0, 3.2, 90, {"1": "+3V3", "2": "GND"}, 195, 222)
add("R5", R10K, 28.0, 8.0, 90, {"1": "+3V3", "2": "EN"}, 210, 222)
add("C9", C1U, 30.4, 8.0, 270, {"1": "EN", "2": "GND"}, 225, 222)
add("R6", R10K, 21.6, 38.2, 90, {"1": "+3V3", "2": "IO0"}, 262, 222)
# --- IR receiver, lies flat with the lens facing out of the board
add("U5", dict(sym="Interface_Optical:TSOP341xx", val="TSOP34138", mpn="TSOP34138", lcsc="C118303", fp="relay:TSOP34138_Flat"),
    13.0, 18.6, 0, {"1": "IR_RX", "2": "GND", "3": "VIR"}, 320, 60)
add("R7", R100, 20.0, 19.4, 90, {"1": "+3V3", "2": "VIR"}, 295, 85)
add("C10", C10U, 22.4, 19.4, 270, {"1": "VIR", "2": "GND"}, 307, 85)
add("C11", C100N, 17.6, 19.4, 270, {"1": "VIR", "2": "GND"}, 319, 85)
# --- IR transmitter: three strings of two LEDs, about 80 mA each
for i, (y, rr) in enumerate([(7.6, "R8"), (17.6, "R9")]):
    a, b = f"D{1+2*i}", f"D{2+2*i}"
    add(rr, R27, 54.8, 5.2 + 7.0 * i, 270, {"1": "+5V", "2": f"LED{i}A"}, 300 + 30 * i, 120)
    add(a, NARROW, 59.4 + 1.27, y, 180, {"2": f"LED{i}A", "1": f"LED{i}M"}, 300 + 30 * i, 140)
    add(b, NARROW, 70.4 + 1.27, y, 180, {"2": f"LED{i}M", "1": "IR_K"}, 300 + 30 * i, 160)
add("R10", R27, 54.8, 18.6, 270, {"1": "+5V", "2": "LED2A"}, 360, 120)
add("D5", WIDEL, 60.4, 26.6, 180, {"2": "LED2A", "1": "LED2M"}, 360, 140)
add("D6", WIDEL, 70.4, 26.6, 180, {"2": "LED2M", "1": "IR_K"}, 360, 160)
add("Q3", dict(sym="Transistor_FET:AO3400A", val="AO3400A", mpn="AO3400A", lcsc="C20917", fp=SOT23),
    77.2, 24.0, 90, {"1": "GATE", "2": "GND", "3": "IR_K"}, 325, 190)
add("R11", R100, 76.0, 29.0, 90, {"1": "IR_TX", "2": "GATE"}, 295, 190)
add("R12", R10K, 78.4, 29.0, 270, {"1": "GATE", "2": "GND"}, 307, 205)
# --- indicator lights
add("D7", dict(sym="Device:LED", val="Green POWER", mpn="KT-0805G", lcsc="C2297", fp="LED_SMD:LED_0805_2012Metric"),
    15.4, 42.6, 0, {"2": "PWR_A", "1": "GND"}, 265, 72)
add("R13", R1K, 15.4, 39.8, 180, {"1": "+5V", "2": "PWR_A"}, 265, 45)
add("D8", dict(sym="Device:LED", val="Red SENDING", mpn="KT-0603R", lcsc="C2286", fp="LED_SMD:LED_0603_1608Metric"),
    76.6, 34.4, 90, {"2": "TXL_A", "1": "IR_K"}, 360, 205)
add("R14", R1K, 79.6, 34.4, 270, {"1": "+3V3", "2": "TXL_A"}, 360, 190)
# --- spare header, left empty by the factory
add("J2", dict(sym="Connector_Generic:Conn_01x04", val="SPARE (not fitted)", mpn="", lcsc="",
    fp="Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical"), 56.0, 43.4, 90,
    {"1": "+5V", "2": "SPARE_RX", "3": "SPARE_TX", "4": "GND"}, 265, 160, dnp=True)
for i, (x, y) in enumerate([(4, 4), (W - 4, 4), (4, H - 4), (W - 4, H - 4)]):
    P[f"H{i+1}"] = dict(sym="Mechanical:MountingHole", val="M3", mpn="", lcsc="", fp="MountingHole:MountingHole_3.2mm_M3",
                        x=x, y=y, rot=0, nets={}, sx=300 + 15 * i, sy=235, dnp=True)
