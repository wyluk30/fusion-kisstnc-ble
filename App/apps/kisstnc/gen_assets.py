#!/usr/bin/env python3
# Modified 2026 by BG7LNO (https://github.com/wyluk30) for KISS TNC BLE:
# KPLUG / NO PORT status capsules instead of USB / NO USB.
# Derived from KISS TNC 1.1, Copyright 2026 Johan Denoyer F4WAT and Armel F4HWN,
# licensed under the Apache License, Version 2.0 (see LICENSE).
# KISS TNC read-only assets: the demodulator's initial state and cosine tables,
# as APRS RX builds them (keep the two in step), and the screen texts.
#
#   ./gen_assets.py kisstnc_assets.bin kisstnc_assets.h
import math, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from app_assets import Assets

FS = 9600

def cos_table(f):
    per = FS // math.gcd(FS, f)
    return [int(round(127 * math.cos(2 * math.pi * f * n / FS))) for n in range(per)]

a = Assets("KISSTNC")
a.text("T_TITLE", "KISS TNC")
a.text("T_STBY", "press key to start")
# status capsule, by state: transmitting, RX only, host connected, none
a.table("T_CAPS", ["TX", "RX ONLY", "KPLUG", "NO PORT"])
a.text("T_RX", "RX ")
a.text("T_TXN", "  TX ")
a.text("T_DROP", "  lost ")
a.text("T_DBM", "dBm")
a.text("T_TO", "to ")
a.text("T_OV", " ov ")
a.text("T_RE", " re ")
a.text("T_KEYS", "1 spk 2 test 3 RX")
# dem_t prefix: dc, eight filter/correlator words, pm/ps, r/ks, ring; then the
# cosine tables, so one read initializes the whole front end (as APRS RX).
a.u32("DEMOD_INIT", [2048 << 4] + [0] * 8 + [64, 64] + [0] * 18)
a.i8("COS1200", cos_table(1200))            # 8 entries
a.i8("COS2200", cos_table(2200))            # 48 entries
# The key-2 test frame: APZK1 <- (MyCall callsign, written by the app
# over the blanks), UI frame, status text. NOCALL when no callsign is set.
def ax25(call, last):
    return bytes(ord(c) << 1 for c in call.ljust(6)) + bytes([0x60 | last])
a.raw("TESTF", ax25("APZK1", 0) + ax25("NOCALL", 1) + b"\x03\xf0>UV-K1 KISS TNC test")
# Powers of ten, 10^8 down to 1: numbers (the frequency too) are printed by
# subtraction, so the app links no division.
a.u32("PLACE", [10 ** k for k in range(8, -1, -1)])
a.main()
