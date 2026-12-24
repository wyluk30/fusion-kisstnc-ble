# KISS TNC BLE

**English** | [简体中文](README.zh-CN.md)

Based on the official **KISS TNC** app (v1.1, `App/apps/kisstnc`) of the
[F4HWN firmware](https://github.com/armel/uv-k1-k5v3-firmware-custom), modified
to run the KISS TNC over the radio's **K-plug serial port** (the 3.3 V TTL
programming UART, `APP_SERIAL_KPLUG`, 38400 8N1) instead of the USB-C CDC port.
With a transparent BLE serial adapter on the K-plug (e.g. Baofeng
`BF_Writer_DA8C`) the radio becomes a wireless KISS TNC for any client that can
talk to that adapter.

Original code Copyright 2026 Johan Denoyer F4WAT and Armel F4HWN; K-plug / BLE
changes Copyright 2026 BG7LNO. Apache-2.0 (see `LICENSE` and `NOTICE`).

## Status

- Overlay app header: name `KISS TNC BLE`, version `1.0`, header version 2,
  ABI 1, API level 3, capability `SERIAL`, 4198 bytes (2 pool pages:
  code 3776 B, assets 358 B), sha256
  `52ef148e647d368aaca17f7ec75bec29eec58a9bdae6e22866eade1b1859bec2`.
- Tested on UV-K1 with F4HWN v8.0.0 (local Chinese-menu build, unchanged TNC
  code) and a `BF_Writer_DA8C` adapter: startup screen, press-any-key start
  and transmit path. RX over the air was not tested on the radio; the RX
  demodulator and RX path are unchanged from KISS TNC 1.1.
- `APP_SERIAL_KPLUG` and the K-plug serial API are already present in the
  F4HWN v8.0.0 `App/apps/app_api.h`; only the build above has been tested.
- Coexists with the official `KISS TNC` 1.1 (USB) app: different name and
  version, installed in its own app-pool slot; the official app is untouched.

## Changes vs KISS TNC 1.1

| Item | KISS TNC 1.1 (USB) | KISS TNC BLE 1.0 |
|---|---|---|
| Port | `APP_SERIAL_USB` | `APP_SERIAL_KPLUG`, `serial_ctl(KPLUG, 38400)` |
| Host present | `APP_SERIAL_HOST` (DTR) | `APP_SERIAL_OK` (K-plug has no DTR; the port is claimed) |
| Status capsule | `USB` / `NO USB` | `KPLUG` / `NO PORT` |
| Receive poll (10 ms) | one 16-byte read | up to 4 x 32-byte reads, stops on a short read (the K-plug 256-byte ring cannot report a lost lap) |
| Startup | starts the TNC at once | shows the TNC screen (`NO PORT`) with `press key to start`; any key except EXIT starts the TNC and claims the K-plug. The serial port is not claimed while waiting, so the firmware does not lock K5Viewer and UV Studio can still mirror/capture the screen |
| Name / version | `KISS TNC` / `1.1` | `KISS TNC BLE` / `1.0` |

RX/TX demodulator and modulator, KISS parsing (data, TXDELAY, P) and the keys
are unchanged: `2` sends a test frame to the host without RF, `3` toggles RX
only, `1` toggles the speaker, `EXIT` quits. See the upstream `kisstnc`
README for details.

## Build

Requirements: `arm-none-eabi-gcc` (13.3 used here) and Python 3.

1. Check out F4HWN firmware **v8.0.0** (commit `11dae87`).
2. Copy `App/apps/kisstnc/` from this repository over `App/apps/kisstnc/` in
   the firmware tree (or apply `kiss-kplug.patch`).
3. From `App/apps/kisstnc/`, run `bash build.sh`; it produces
   `KISSTNCBLE.app` (same sha256 as above when built with the same toolchain).

## Install and use

- Install `KISSTNCBLE.app` into a free app-pool slot with UV Studio
  (Apps > Install a `.app`) or `App/apps/install_app.py`.
- VFO on the APRS frequency (e.g. 144.640 MHz in Region 3, check local band
  plan), FM. Launch **KISS TNC BLE** from the Apps menu.
- On start the app shows the TNC screen with the capsule `NO PORT` and
  `press key to start`. Press any key except `EXIT` to start the TNC (the
  capsule then shows `KPLUG` when the K-plug port is claimed; `EXIT` quits).
- Power the BLE adapter, plug it into the K-plug, and connect from the client.

Adapter notes (`BF_Writer_DA8C`): BLE service `FF00`, `FF02`
(write-without-response) host-to-radio, `FF01` (indicate) radio-to-host;
`AE01`/`AE02` are BLE loopback pairs; `AE10` is the module UART baud rate
(uint32 LE), zero after power-up and lost on power-off, so it must be written
to `38400` (`00 96 00 00`) on every connection before any data is forwarded.
The adapter powers off when idle. On the client side, a K-head-aware BLE
client is required (for example APRSLocus with K-head BLE support); APRSdroid
has no BLE transport and cannot use this adapter directly.

## License

Apache License 2.0. See `LICENSE` and `NOTICE`. This repository contains the
modified KISS TNC files and the patch against F4HWN firmware v8.0.0; the rest
of the firmware is not included.
