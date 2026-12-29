<img src="https://avatars.githubusercontent.com/u/53193414?s=200&v=4" alt="ImmortalWrt logo" width="120" height="120" align="right">

# ZWRT

[简体中文](README.md) | **English**

Open-source firmware for ZTE **ZX279133 / ZX279132 / ZX279131** routers and 10G PON gateways, based on [ImmortalWrt](https://github.com/immortalwrt/immortalwrt) `openwrt-25.12` (Linux `7.3.x`).

It replaces the vendor kernel and closed-source modules with upstream drivers while keeping the standard ImmortalWrt build workflow and LuCI experience, and still uses the SoC's NPU forwarding, 10G PON and Wi-Fi offload engines.

---

## Features

- **NPU hardware forwarding** — hooks into `firewall4` flowtable offload: IPv4/IPv6, PPPoE, VLAN, pure L2 bridging and DS-Lite / 4in6 tunnels run in hardware. `ZX279133` / `ZX279132` share the `ZFP V4.0` architecture; `ZX279131` uses Ethernet TC flower offload.
- **Native 10G PON** — XG-PON / GPON / 10G-EPON, with optical calibration read from the vendor read-only partition at boot; optical power/temperature, LOID / SN / MAC editing in LuCI. Some `ZX279201 + UX3326` FTTR master gateways can manage downstream sub-ONTs.
- **Fully open Wi-Fi** — no out-of-tree `mtwifi`; `mt76` (MT7916 / MT7993) and `ath12k` (QCN6224 / QCN9224) with 0-CPU WOE offload, automatic calibration extraction, native LuCI management (802.11k/v/r, Wi-Fi 7 MLO).
- **Proxy and crypto acceleration** — `kmod-npu-tun` batches XDP to cut CPU cost for Mihomo / Sing-box / Tailscale / WireGuard; BTTL SEC accelerates AES-GCM, SM4, SHA, IPsec and kTLS.
- **Hardware QoS and add-ons** — shaping is off by default to keep line rate; when enabled it uses the NPU policer and queue scheduler. Bundled: IPTV (bridge / multicast proxy / multicast-to-unicast), Mesh (prplMesh / ZMesh), Prism / FlowProxy, Lumen.
- **Standard build** — no private packaging scripts: `make menuconfig`, pick a profile, build. Porting a new ONU usually means one `.dts` and one `.mk`.

> Data-plane internals and the PPU microcode map: [`docs/architecture/zfp-v4-acceleration.en.md`](docs/architecture/zfp-v4-acceleration.en.md). Package list: [`docs/build-and-packages/packages-matrix.en.md`](docs/build-and-packages/packages-matrix.en.md).

---

## Supported devices

The `next` branch currently carries **38 devices** in four states:

| State | Count | Meaning |
| :--- | :---: | :--- |
| 🟢 Verified | 15 | Flashable, settings survive reboot, wired / PON / Wi-Fi tested on real hardware |
| 🟡 Partial | 6 | Flashes and runs, but some module is still being fixed or needs extra build inputs |
| 🔵 Testing | 10 | `sysupgrade.bin` is built from the vendor partition map, waiting for more hardware reports |
| 🧪 RAM-only | 7 | No flash image; `initramfs.itb` only, booted over serial + TFTP, reboot returns to stock |

> **Before flashing**
> 1. Devices with a phone port do **not** support POTS / VoIP.
> 2. Most ONUs need a **3.3V TTL serial** connection for the first flash (GND / TX / RX only, **never VCC**, never erase the vendor calibration partitions). Read [`docs/flashing/README.en.md`](docs/flashing/README.en.md) first.

### 1. Routers (4)

| Device | Profile | Hardware | Status |
| :--- | :--- | :--- | :--- |
| **ZTE ZXSLC SR1010** | `zte_zxslc-sr1010` | ZX279133 dual / 512M / 128M SPI-NAND, 5× 2.5G (RTL8372N) + USB | 🟢 Verified, keeps the vendor dual-slot layout |
| **ZTE ZXSLC SR1010 Max** | `zte_zxslc-sr1010-max` | same as above | 🟢 Verified, merged single slot with 106M UBI |
| **ZTE SR7420 (BE7200 MAX)** | `zte_zxslc-sr7420` | ZX279133 / 1G / 256M SPI-NAND, 10G SFP+ + 4× 2.5G + USB 3.0 + 2× QCN6224 Wi-Fi 7 | 🟡 Dual-slot rollback, 10G and Wi-Fi 7 tested; build needs external boot files |
| **ZTE ZXHN Z500** | `zte_zxhn-z500` | ZX279128S dual A9 / 128M / 128M SPI-NAND, 3× 1G + MT7603E / MT7613BE | 🟡 Routing, PPE offload, Wi-Fi and warm reboot tested |

### 2. Wired 10G ONUs (11)

| Device | Profile | Hardware | Status |
| :--- | :--- | :--- | :--- |
| **STAR SG350H** | `star_sg350h` | ZX279133 / 512M / 256M NAND, 10G PON + 2.5G + 3× 1G + USB | 🟢 Verified, no U-Boot env change, 211M UBI |
| **CMDC HX5-9saLite** | `cmdc_hx5-9salite` | ZX279133 / 512M / 256M NAND, 10G PON + 2.5G + 3× 1G + dual USB | 🟢 Verified, auto-matches multiple VID batches |
| **Skyworth SK-D840N** (CMCC) | `skyworth_sk-d840n` | ZX279133 / 512M / 256M SPI-NAND, multi-mode 10G PON + 2.5G + 3× 1G + dual USB | 🟢 Verified, 196M concatenated UBI |
| **Skyworth SK-D840L** (CT) | `skyworth_sk-d840l` | ZX279133 / 512M / 256M SPI-NAND, 10G PON + 2.5G + 3× 1G + dual USB | 🟢 Verified, keeps `wlan` calibration |
| **ZTE ZXHN F7005MV3** (CMCC) | `zte_f7005mv3` | ZX279133 / 512M / 256M SPI-NAND, 10G PON + 2.5G + 3× 1G | 🟢 Verified, 233M UBI |
| **ZTE ZXHN F7005TV3** (CT) | `zte_f7005tv3` | ZX279133 / 512M / 256M SPI-NAND, 10G PON + 2.5G + 3× 1G | 🟢 Verified, keeps 4M vendor calibration |
| **STAR SG651H** | `star_sg651h` | ZX279133 / 512M / 256M SPI-NAND, XG-PON + 2.5G (YT8821) + 3× 1G | 🟢 Verified, `12M + 224M` layout |
| **ZTE ZXHN F7015TV3** (CT) | `zte_f7015tv3` | ZX279133 / 512M / 256M SPI-NAND, XG-PON + 2.5G + 3× 1G | 🟡 Ports and LAN/PON LEDs verified, others pending; back up first |
| **Skyworth SK-D841N** (CMCC) | `skyworth_sk-d841n` | ZX279133 / 512M / 256M SPI-NAND, 10G PON + 2.5G + 3× 1G + dual USB | 🔵 Same hardware family as D840N |
| **ZTE ZXHN F7015MV3** (CMCC) | `zte_f7015mv3` | ZX279133 / 512M / 256M SPI-NAND, 10G PON + 2.5G + 3× 1G + USB | 🔵 Needs U-Boot env change, `16M + 216M UBI` |
| **ZTE ZXHN F7015UV3b** (CU) | `zte_f7015uv3b` | ZX279133 / 512M / 256M SPI-NAND, 10G PON + 2.5G + 3× 1G + dual USB | 🔵 Needs U-Boot env change, `16M + 216M UBI` |

### 3. Wi-Fi 6 / Wi-Fi 7 ONUs and FTTR gateways (19)

| Device | Profile | Hardware | Status |
| :--- | :--- | :--- | :--- |
| **ZTE ZXHN G7615AV5** | `zte_g7615av5` | ZX279133 / 512M / 256M SPI-NAND, Combo PON + 2.5G + 3× 1G + dual USB + MT7916 + `zte-fttrd` | 🟢 Verified, 3-mode PON, 2.5G and 5G 160M soak tested |
| **ZTE ZXHN F7615MV3** (CMCC) | `zte_f7615mv3` | ZX279133 / 512M / 256M SPI-NAND, 10G PON + 2.5G + 3× 1G + dual USB + MT7916 | 🟢 Verified, handles two flash OOB batches |
| **Skyworth SK-D847N** (CMCC) | `skyworth_sk-d847n` | ZX279133 / 512M / 256M SPI-NAND, 10G PON + 2.5G + 3× 1G + dual USB + MT7916 | 🟢 Verified, 196M UBI |
| **ZTE ZXHN G7615A** | `zte_g7615a` | **ZX279132 quad** / 512M / 256M SPI-NAND, dual optical uplink + 2.5G + 3× 1G + dual USB + MT7916 | 🟢 Verified, Syzygy dual-UBI persistence |
| **ZTE ZXHN F7615MV30** (CMCC) | `zte_f7615mv30` | ZX279133 / 512M / 256M SPI-NAND, XG-PON + 2.5G + 3× 1G + dual USB + MT7916 | 🟢 Verified |
| **CMDC HX5-FM1Pro** (Syzygy) | `cmdc_hx5-fm1pro` | **ZX279132 quad** / 512M / 256M SPI-NAND, 10G PON + 2.5G + 3× 1G + dual USB + MT7916 | 🟢 Verified, Syzygy M6.17-OPEN |
| **ZTE ZXHN G7715V5** (Wi-Fi 7 FTTR) | `zte_g7715v5` | ZX279133 / 512M / 256M SPI-NAND, 10G PON + 2.5G + 3× 1G + dual USB + QCN9224 | 🟡 Persistence, dial-up and USB work; **QCN9224 Wi-Fi 7 and downstream FTTR not yet** |
| **ZTE ZXHN HX5-FM1Pro** | `zte_hx5_fm1pro` | **ZX279132 quad** / 512M / 256M SPI-NAND, 10G PON + 2.5G + 3× 1G + dual USB + MT7916 | 🟡 Needs BootWeb or a third-party bootloader (vendor signature check) |
| **CMDC DCMG150** | `cmdc_dcmg150` | ZX279133 / 512M / 256M parallel NAND, Combo PON + 2.5G + 3× 1G + UX3326C FTTR + Wi-Fi 6 | 🟡 Persistence and cold boot verified (185 MiB UBI) |
| **ZTE ZXHN G7615** | `zte_g7615` | **ZX279132 quad** / 512M / 256M SPI-NAND, 10G PON + 2.5G + 3× 1G + dual USB + MT7916 | 🔵 RAM boot via vendor U-Boot works; flashing needs Syzygy U-Boot |
| **ZTE ZXHN G7615V2** | `zte_g7615v2` | ZX279133 / 512M / 256M SPI-NAND, 10G PON + 2.5G + 3× 1G + dual USB + MT7916 + `zte-fttrd` | 🔵 Needs U-Boot env change, `16M + 216M UBI` |
| **ZTE ZXHN F7615UV3b** | `zte_f7615uv3b` | ZX279133 / 512M / 256M SPI-NAND, 10G PON + 2.5G + 3× 1G + dual USB + MT7916 | 🔵 Downstream FTTR port not yet supported |
| **Skyworth SK-D849N CU** | `skyworth_sk-d849n-cu` | ZX279133 / 512M / 256M SPI-NAND, 10G PON + 2.5G + 3× 1G + dual USB + optional MT7916 | 🔵 Wi-Fi packages not enabled by default |
| **ZTE ZXHN G1615 CMCC** | `zte_g1615-cmcc` | ZX279133 / 512M / 256M SPI-NAND, 2.5G (RTL8226B) + 1× 1G, GN25L95 GPON + MT7916, no USB | 🔵 initramfs boot verified on hardware (2026-12-22) |
| **ZTE ZXHN G7606V6** | `zte_g7606v6` | ZX279133 / 512M / 256M SPI-NAND, 2.5G + 3× 1G + dual USB + MT7916 + ZX279201A / UX3326S FTTR | 🔵 Layout and drivers ready, awaiting hardware reports |
| **China Mobile FXM6000** | `cmcc_fxm6000` | ZX279133 / 512M / 256M parallel NAND, XG-PON + 2.5G + 3× 1G + USB 3.0 + UX3326 FTTR + Wi-Fi 6 | 🧪 Awaiting flash-write validation |
| **ZTE ZXHN G7611V2** | `zte_g7611v2` | ZX279133 / 512M / 256M SPI-NAND, 10G PON + 4× 1G + dual USB + ZX279201 FTTR + MT7916 | 🧪 RAM boot only |
| **STAR SG659HZ** | `star_sg659hz` | ZX279133 / 512M / 256M SPI-NAND, XG-PON + 2.5G (YT8821) + 3× 1G + dual USB + MT7916 | 🧪 6M kernel-slot scheme prepared, awaiting validation |
| **ZTE ZXEN G100S/G100P-17N3** | `zte_g100s-17n3` | ZX279133 / 512M / **512M SPI-NAND**, XG-PON + 2.5G + 4× 1G + dual USB + UX3326S FTTR + MT7993 Wi-Fi 7 | 🧪 512M flash version only (not the 256M G100P) |

### 4. `ZX279131` ONUs (4, separate `zx279131` target)

| Device | Profile | Hardware | Status |
| :--- | :--- | :--- | :--- |
| **Ruijie T60G** | `ruijie_t60g` | ZX279131 / 512M / 256M parallel NAND, XG-PON (GN28L95) + 4× 1G, TC flower offload | 🔵 RAM boot works, `kernel0` sysupgrade built, awaiting reports |
| **ZTE ZXHN F4610U** | `zte_f4610u` | ZX279131 / 512M / 256M SPI-NAND, 10G-EPON (GN28L97) + 4× 1G + dual PCIe MT7916D + USB 3.0/2.0 | 🧪 Initial bring-up, RAM only |
| **ZTE ZXHN F7610M0** | `zte_f7610m0` | same class as F4610U | 🧪 Initial bring-up, RAM only |
| **ZTE ZXHN F7610U** | `zte_f7610u` | same class as F4610U | 🧪 Initial bring-up, RAM only |

---

## Building

Install the usual OpenWrt build dependencies (full command in [`docs/build-and-packages/build-guide.en.md`](docs/build-and-packages/build-guide.en.md)), then:

```bash
./scripts/feeds update -a && ./scripts/feeds install -a

cat > .config <<'EOF'
CONFIG_TARGET_zte=y
CONFIG_TARGET_zte_zx279133=y
CONFIG_TARGET_zte_zx279133_DEVICE_star_sg350h=y
EOF
make defconfig

make download -j$(nproc)
make -j$(nproc)
```

- Images land in `bin/targets/zte/zx279133/`. For `ZX279131` boards use `CONFIG_TARGET_zx279131=y` and `CONFIG_TARGET_zx279131_generic_DEVICE_ruijie_t60g=y`.
- Or use `make menuconfig`: `Target System → ZTE SoCs` → `Subtarget → ZX279133 based boards` → `Target Profile`.
- **SR7420** needs external boot files (`sr7420-uboot.bin`, `sr7420-header.bin`, see [`docs/flashing/sr7420.md`](docs/flashing/sr7420.md)) and `SR7420_UBOOT_BIN=... SR7420_HEADER_BIN=... make -j$(nproc)`.

---

## Documentation

| Folder | English | Contents |
| :--- | :--- | :--- |
| `docs/flashing/` | [Flashing guide](docs/flashing/README.en.md) | TTL wiring safety, 5 partition schemes, 21 per-device walkthroughs |
| `docs/build-and-packages/` | [Build guide](docs/build-and-packages/build-guide.en.md) · [Packages](docs/build-and-packages/packages-matrix.en.md) | Build environment, special build flags, drivers and LuCI apps |
| `docs/diagnostics/` | [Self-test & troubleshooting](docs/diagnostics/selftest-and-troubleshooting.en.md) | `zwrt-ppu-selftest` checks, PON / Wi-Fi / shaping debugging, log redaction |
| `docs/architecture/` | [Offload spec](docs/architecture/zfp-v4-acceleration.en.md) | Three-layer flow offload, PPU instruction SRAM map |
| `docs/development/` | [Porting guide](docs/development/new-device-and-pr-guide.en.md) | Hardware data collection, `.dts + .mk` templates, patch rules |

---

## Issues and pull requests

Before filing an issue, run the self-test over SSH and paste the text:

```bash
cat /etc/os-release && uname -a
zwrt-ppu-selftest --all
dmesg | grep -Ei 'zx27913|npu|ppu|pon|woe|fnoffload|fttr|warn|bug|oops|panic' | tail -n 80
```

> Redact ONU serial, LOID / password, PPPoE credentials, public IP and the last three MAC octets before posting. Never upload raw `parameter tags` or full-chip dumps.

For pull requests, read [`docs/development/new-device-and-pr-guide.en.md`](docs/development/new-device-and-pr-guide.en.md): mark every vendor boot and calibration partition `read-only;`, keep `IMAGES :=` empty until flash writes are verified on hardware, keep kernel patches at 100% 0-offset, and pass `zwrt-ppu-selftest --all` (`FAIL=0`).

---

## Credits and licence

- **[OpenWrt](https://openwrt.org/) / [ImmortalWrt](https://github.com/immortalwrt/immortalwrt)** — build system, `firewall4`, `ubus` / `rpcd` / `ucode`, LuCI.
- **[coolsnowwolf (Lean)](https://github.com/coolsnowwolf)** — development guidance.
- **Linux, `mac80211`, `mt76`, `ath12k`** — open wireless stack.
- **Components** — `prplMesh`, `msd_lite`, `rtp2httpd`, OpenAppFilter, `luci-theme-design`, AeroWRT, `luci-theme-argon`, and [@0x5826](https://github.com/0x5826)'s [`openwrt-packages-extras`](https://github.com/0x5826/openwrt-packages-extras) (`luci-app-flowproxy`).
- **Bootloader and pioneers** — Syzygy U-Boot (`ZX279132` 64-bit FIT boot, dual UBI, web recovery) and the early developers who documented ZTE partition maps and optical calibration.
- **Porting and driver contributors** — `vhu231`, `39moe`, `1948067484`, `cc201008`, `Heroicus`, `zhoufla`, `epyc66`, `gcshr`, `nKsyn`, `Nattsu39`, `ASDguy9527`, `deepsleepv4`, `fan0312`, `oyy321`, `danbao`, `Kikoch`, `Opnwall`, `sanwupro`, `sy1989`, `xiaoxiaozhou-zcx`, `YangHaoNing-CN`, `Aabandon`, `Adams`, `aybru`, `ccqwertyui`, `cheneylaw`, `DickDock`, `DreamLighter`, `fang`, `Morrowind`, `MousenIvan`, `OCEagle`, `oneshu`, `sKyissKy`, `wyd19841002-create`, `xe5700`, `yousalovehanser`, `YuZu`, `Zlion-Y`, plus everyone who tested `initramfs` builds and sent self-test reports.

Main project under **[GPL-2.0-only](COPYING)**; bundled packages, firmware blobs and themes keep their own licences.
