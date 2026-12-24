# KISS TNC BLE

[English](README.md) | **简体中文**

本项目基于 F4HWN 固件中的官方 **KISS TNC** 应用（v1.1，`App/apps/kisstnc`）修改而来，把 KISS TNC 从 USB-C CDC 串口改到电台的 **K 头串口**（3.3 V TTL 编程串口，`APP_SERIAL_KPLUG`，38400 8N1）上运行。在 K 头插上透传的 BLE 串口适配器（例如宝锋 `BF_Writer_DA8C`）后，电台即可作为无线 KISS TNC，供能对接该适配器的客户端使用。

原始代码版权归 Johan Denoyer F4WAT 与 Armel F4HWN（2026）；K 头 / BLE 相关修改版权归 BG7LNO（2026）。Apache-2.0 许可（见 `LICENSE` 与 `NOTICE`）。

适用电台：运行 F4HWN 固件的泉盛 UV-K1 / UV-K5 V3。

## 当前状态

- Overlay 应用头：名称 `KISS TNC BLE`，版本 `1.0`，header version 2，ABI 1，API level 3，能力 `SERIAL`，4198 字节（应用池占 2 页：code 3776 B、assets 358 B），sha256
  `52ef148e647d368aaca17f7ec75bec29eec58a9bdae6e22866eade1b1859bec2`。
- 真机验证环境：UV-K1 + F4HWN v8.0.0（本地中文菜单构建，未改 TNC 代码）+ `BF_Writer_DA8C` 适配器；验证了启动界面、按键启动和发射路径。**空口接收（RX）未在真机上验证**；接收解调与 RX 路径与 KISS TNC 1.1 相同。
- `APP_SERIAL_KPLUG` 与 K 头串口 API 在 F4HWN v8.0.0 的 `App/apps/app_api.h` 中已经存在；目前只验证了上面的构建环境。
- 可与官方 `KISS TNC` 1.1（USB）应用并存：名称/版本不同，装在各自的应用池槽位；官方应用未被改动。

## 相对 KISS TNC 1.1 的改动

| 项目 | KISS TNC 1.1（USB） | KISS TNC BLE 1.0 |
|---|---|---|
| 端口 | `APP_SERIAL_USB` | `APP_SERIAL_KPLUG`，`serial_ctl(KPLUG, 38400)` |
| 主机在线判断 | `APP_SERIAL_HOST`（DTR） | `APP_SERIAL_OK`（K 头没有 DTR；申领到端口即在线） |
| 状态胶囊 | `USB` / `NO USB` | `KPLUG` / `NO PORT` |
| 接收轮询（10 ms） | 每次读 16 字节 | 最多 4 × 32 字节，遇短读即停（K 头 256 字节 DMA 环无法报告溢出丢失） |
| 启动 | 直接进入 TNC | 先显示 TNC 界面（胶囊 `NO PORT`）和 `press key to start`；按任意键（`EXIT` 除外）才启动 TNC 并申领 K 头。等待期间不申领串口，固件不会锁 K5Viewer，因此 UV Studio 仍可镜像/截取屏幕 |
| 名称 / 版本 | `KISS TNC` / `1.1` | `KISS TNC BLE` / `1.0` |

RX/TX 的调制解调、KISS 解析（data、TXDELAY、P）以及按键逻辑未改动：`1` 切换喇叭、`2` 向主机发测试帧（不发射 RF）、`3` 切换 RX only、`EXIT` 退出。细节见上游 `kisstnc` 的 README。

## 构建

依赖：`arm-none-eabi-gcc`（本仓库使用 13.3）和 Python 3。

1. 检出 F4HWN 固件 **v8.0.0**（commit `11dae87`）。
2. 用本仓库的 `App/apps/kisstnc/` 覆盖固件树中的同名目录（或应用 `kiss-kplug.patch`）。
3. 在 `App/apps/kisstnc/` 下执行 `bash build.sh`，产出 `KISSTNCBLE.app`（同一工具链下 sha256 应与上文一致）。

## 安装与使用

- 用 UV Studio（应用 > 安装 `.app`）或 `App/apps/install_app.py` 把 `KISSTNCBLE.app` 装进任意空闲的应用池槽位。
- VFO 调到 APRS 频率（例如区域 3 的 144.640 MHz，按本地频段规划），FM。从 Apps 菜单启动 **KISS TNC BLE**。
- 启动后应用显示 TNC 界面，胶囊为 `NO PORT`，并有 `press key to start`。按任意键启动 TNC（申领到 K 头后胶囊变为 `KPLUG`）；按 `EXIT` 退出。
- 给 BLE 适配器上电，插到 K 头，再让客户端连接。

## 适配器说明（`BF_Writer_DA8C`）

BLE 服务 `FF00`：`FF02`（write-without-response）主机→电台、`FF01`（indicate）电台→主机；`AE01`/`AE02` 是 BLE 回环对；`AE10` 是模块 UART 波特率（uint32 小端），上电为 0、掉电归零，**每次连接都要写 `38400`（`00 96 00 00`）**，不写不会转发数据。适配器空闲会自动关机。客户端需要支持 K 头方言的 BLE 实现（例如打了 K 头 BLE 补丁的 APRSLocus）；APRSdroid 没有 BLE 传输层，不能直接使用这个适配器。

## 许可

Apache License 2.0。见 `LICENSE` 与 `NOTICE`。本仓库只包含修改过的 KISS TNC 文件以及相对 F4HWN 固件 v8.0.0 的补丁，不包含固件其它部分。
