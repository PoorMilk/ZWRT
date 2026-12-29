<img src="https://avatars.githubusercontent.com/u/53193414?s=200&v=4" alt="ImmortalWrt logo" width="120" height="120" align="right">

# ZWRT

**简体中文** | [English](README.en.md)

基于 [ImmortalWrt](https://github.com/immortalwrt/immortalwrt) `openwrt-25.12`（Linux `7.3.x`）的中兴 **ZX279133 / ZX279132 / ZX279131** 路由与 10G 光猫开源固件。

用全套开源驱动替掉原厂内核与闭源模块，编译方式和 LuCI 用法与标准 ImmortalWrt 一致，同时把芯片自带的 NPU 转发、10G PON 接入和 Wi-Fi 硬件加速真正用起来。

---

## 特性

- **NPU 硬件转发**：直接对接 `firewall4` flowtable 卸载，IPv4/IPv6、PPPoE、VLAN、纯二层桥接与 DS-Lite / 4in6 隧道都能走硬件，跑满千兆/万兆时 CPU 占用很低。`ZX279133` 与 `ZX279132` 共用 `ZFP V4.0` 架构，`ZX279131` 走以太网 TC flower 卸载。
- **原生 10G PON**：XG-PON / GPON / 10G-EPON 直连，开机自动从原厂只读分区读取光模块校准参数；LuCI 里看光功率/温度，改 LOID / SN / MAC 完成注册。部分 `ZX279201 + UX3326` 的 FTTR 主网关支持下行从光猫管理。
- **全开源 Wi-Fi**：弃用树外闭源 `mtwifi`，统一用 `mt76`（MT7916 / MT7993）与 `ath12k`（QCN6224 / QCN9224），支持 0-CPU WOE 无线卸载、自动提取原厂校准数据、原生 LuCI 无线管理（含 802.11k/v/r 与 Wi-Fi 7 MLO）。
- **代理与硬件加密**：`kmod-npu-tun` 用 XDP 批量收发降低 Mihomo / Sing-box / Tailscale / WireGuard 的 CPU 开销；BTTL SEC 硬件引擎加速 AES-GCM、SM4、SHA、IPsec 与 kTLS。
- **硬件 QoS 与扩展**：默认关闭流控保线速，开启后由 NPU 限速器与队列调度控延迟；仓库内置 IPTV（桥接 / 组播代理 / 组播转单播）、Mesh（prplMesh / ZMesh）、Prism / FlowProxy、Lumen 等插件。
- **标准编译流程**：不依赖私有打包脚本，`make menuconfig` 选机型即可。适配新光猫通常只加 `.dts` 与 `.mk` 两个文件。

> 数据面原理与 PPU 微码分区表见 [`docs/architecture/zfp-v4-acceleration.md`](docs/architecture/zfp-v4-acceleration.md)，完整软件包清单见 [`docs/build-and-packages/packages-matrix.md`](docs/build-and-packages/packages-matrix.md)。

---

## 支持机型

`next` 分支当前收录 **38 款**，分 4 种状态：

| 状态 | 数量 | 含义 |
| :--- | :---: | :--- |
| 🟢 已验证 | 15 | 可刷入闪存长期使用，断电重启配置正常，有线 / 光口 / Wi-Fi 均经真机测试 |
| 🟡 部分可用 | 6 | 能刷入闪存运行，个别模块仍在修复或有额外编译要求 |
| 🔵 测试中 | 10 | 已按原厂分区表生成 `sysupgrade.bin`，待更多真机反馈 |
| 🧪 仅内存版 | 7 | 不生成写闪存包，只出 `initramfs.itb`，串口 + TFTP 引导，断电即回原厂 |

> **刷机前必看**
> 1. 带电话口的机型**均不支持 POTS / VoIP**。
> 2. 绝大多数光猫首次刷机要拆机接 **3.3V TTL 串口**（只接 GND / TX / RX，**严禁接 VCC**，严禁擦写原厂校准分区），先读 [`docs/flashing/README.md`](docs/flashing/README.md)。

### 1. 无线路由器（4 款）

| 机型 | Profile | 硬件 | 状态 |
| :--- | :--- | :--- | :--- |
| **中兴 ZXSLC SR1010**<br>[双分区直刷](docs/flashing/ttl-flash-sr1010.md) | `zte_zxslc-sr1010` | ZX279133 双核 / 512M / 128M SPI-NAND<br>5× 2.5G（RTL8372N）+ USB | 🟢 已验证，保留原厂双槽，可与原厂互切 |
| **中兴 ZXSLC SR1010 Max**<br>[单槽扩容](docs/flashing/ttl-flash-sr1010.md) | `zte_zxslc-sr1010-max` | 同上 | 🟢 已验证，合并单槽 106M UBI，无原厂回退槽 |
| **中兴 问天 BE7200 MAX**（SR7420）<br>[首刷教程](docs/flashing/ttl-flash-sr7420.md) · [硬件说明](docs/flashing/sr7420.md) | `zte_zxslc-sr7420` | ZX279133 / 1G / 256M SPI-NAND<br>10G SFP+ + 4× 2.5G + USB 3.0 + 2× QCN6224 Wi-Fi 7 | 🟡 双槽回退、万兆口与 Wi-Fi 7 已实测；编译需外部引导文件，2.5G 极限吞吐待补测 |
| **中兴 ZXHN Z500**（电信版）<br>[TTL/TFTP 教程](docs/flashing/ttl-flash-zxhn-z500.md) | `zte_zxhn-z500` | ZX279128S 双核 A9 / 128M / 128M SPI-NAND<br>3× 1G + MT7603E / MT7613BE | 🟡 有线路由、PPE 卸载、双频 Wi-Fi 与热重启已实测；兼容 Z503 / Z506 / Z507 |

### 2. 纯有线 10G 光猫（11 款）

| 机型 | Profile | 硬件 | 状态 |
| :--- | :--- | :--- | :--- |
| **星网锐捷 STAR SG350H**<br>[教程](docs/flashing/ttl-flash-sg350h.md) | `star_sg350h` | ZX279133 / 512M / 256M NAND<br>10G PON + 1× 2.5G（GPY211C）+ 3× 1G + USB | 🟢 已验证，免改 U-Boot 环境，211M UBI |
| **中移铁通 CMDC HX5-9saLite**<br>[教程](docs/flashing/ttl-flash-hx5-9salite.md) | `cmdc_hx5-9salite` | ZX279133 / 512M / 256M NAND<br>10G PON + 1× 2.5G（RTL8226/8221B）+ 3× 1G + 双 USB | 🟢 已验证，免改 U-Boot 环境，自动匹配多批次 VID |
| **创维 SK-D840N**（移动）<br>[教程](docs/flashing/ttl-flash-sk-d840n.md) | `skyworth_sk-d840n` | ZX279133 / 512M / 256M SPI-NAND<br>多制式 10G PON + 1× 2.5G + 3× 1G + 双 USB | 🟢 已验证，免改 U-Boot 环境，196M 拼接 UBI |
| **创维 SK-D840L**（电信）<br>[教程](docs/flashing/ttl-flash-sk-d840l.md) | `skyworth_sk-d840l` | ZX279133 / 512M / 256M SPI-NAND<br>10G XG-PON/10G-EPON + 1× 2.5G + 3× 1G + 双 USB | 🟢 已验证，需在原厂 telnet 写引导变量，保留 `wlan` 校准 |
| **中兴 ZXHN F7005MV3**（移动）<br>[教程](docs/flashing/ttl-flash-f7005mv3.md) | `zte_f7005mv3` | ZX279133 / 512M / 256M SPI-NAND<br>10G PON + 1× 2.5G（RTL8221B）+ 3× 1G | 🟢 已验证，需改 U-Boot 启动变量，233M UBI |
| **中兴 ZXHN F7005TV3**（电信）<br>[教程](docs/flashing/ttl-flash-f7005tv3.md) | `zte_f7005tv3` | ZX279133 / 512M / 256M SPI-NAND<br>10G-EPON/XG-PON + 1× 2.5G + 3× 1G | 🟢 已验证，保留原厂 4M 校准分区，216M UBI |
| **星网锐捷 STAR SG651H**<br>[刷机总览](docs/flashing/README.md) | `star_sg651h` | ZX279133 / 512M / 256M SPI-NAND<br>10G XG-PON（UX3361）+ 1× 2.5G（YT8821）+ 3× 1G | 🟢 已验证，`12M + 224M` 布局，原厂校准分区只读 |
| **中兴 ZXHN F7015TV3**（电信）<br>[刷机总览](docs/flashing/README.md) | `zte_f7015tv3` | ZX279133 / 512M / 256M SPI-NAND<br>10G XG-PON + 1× 2.5G + 3× 1G（无 USB） | 🟡 网口/光口与 LAN/PON 灯已验证，其余指示灯待核对；内核偏移 `0x900000`，刷前务必备份 |
| **创维 SK-D841N**（移动，带电话口）<br>[刷机总览](docs/flashing/README.md) | `skyworth_sk-d841n` | ZX279133 / 512M / 256M SPI-NAND<br>多制式 10G PON + 1× 2.5G + 3× 1G + 双 USB | 🔵 与 D840N 同源硬件，免改引导变量，写入 `0x200000` 活动槽 |
| **中兴 ZXHN F7015MV3**（移动）<br>[刷机总览](docs/flashing/README.md) | `zte_f7015mv3` | ZX279133 / 512M / 256M SPI-NAND<br>多制式 10G PON + 1× 2.5G（RTL8226B）+ 3× 1G + USB | 🔵 需改引导变量，`16M + 216M UBI` |
| **中兴 ZXHN F7015UV3b**（联通）<br>[教程](docs/flashing/ttl-flash-f7015uv3b.md) | `zte_f7015uv3b` | ZX279133 / 512M / 256M SPI-NAND<br>多制式 10G PON + 1× 2.5G + 3× 1G + 双 USB | 🔵 需改引导变量，`16M + 216M UBI` |

### 3. Wi-Fi 6 / Wi-Fi 7 光猫与 FTTR 主网关（19 款）

| 机型 | Profile | 硬件 | 状态 |
| :--- | :--- | :--- | :--- |
| **中兴 ZXHN G7615AV5**（FTTR 主网关）<br>[教程](docs/flashing/ttl-flash-g7615av5.md) | `zte_g7615av5` | ZX279133 / 512M / 256M SPI-NAND<br>Combo PON + 1× 2.5G（ZX279201A + RTL8226B）+ 3× 1G + 双 USB + MT7916 + `zte-fttrd` | 🟢 已验证，三制式 PON、2.5G 与 5G 160M 长压稳定 |
| **中兴 ZXHN F7615MV3**（移动）<br>[教程](docs/flashing/ttl-flash-f7615mv3.md) | `zte_f7615mv3` | ZX279133 / 512M / 256M SPI-NAND<br>多制式 10G PON + 1× 2.5G + 3× 1G + 双 USB + MT7916 | 🟢 已验证，兼容两种 OOB 闪存批次 |
| **创维 SK-D847N**（移动）<br>[教程](docs/flashing/ttl-flash-sk-d847n.md) | `skyworth_sk-d847n` | ZX279133 / 512M / 256M SPI-NAND<br>多制式 10G PON + 1× 2.5G + 3× 1G + 双 USB + MT7916 | 🟢 已验证，免改 U-Boot 环境，196M UBI |
| **中兴 ZXHN G7615A**（移动/联通）<br>[Syzygy 说明](docs/flashing/ttl-flash-g7615.md) | `zte_g7615a` | **ZX279132 四核** / 512M / 256M SPI-NAND<br>双光芯片上行 + 1× 2.5G + 3× 1G + 双 USB + MT7916 | 🟢 已验证，Syzygy 双 UBI 持久化；外置 FPGA 从光猫口暂不支持 |
| **中兴 ZXHN F7615MV30**（移动）<br>[刷机总览](docs/flashing/README.md) | `zte_f7615mv30` | ZX279133 / 512M / 256M SPI-NAND<br>10G XG-PON + 1× 2.5G + 3× 1G + 双 USB + MT7916 | 🟢 已验证，冷启、O5 注册、网口、Wi-Fi 与 USB 均通过 |
| **中国移动 CMDC HX5-FM1Pro**（Syzygy）<br>[Syzygy 说明](docs/flashing/ttl-flash-g7615.md) | `cmdc_hx5-fm1pro` | **ZX279132 四核** / 512M / 256M SPI-NAND<br>多制式 10G PON + 1× 2.5G + 3× 1G + 双 USB + MT7916 | 🟢 已验证，Syzygy M6.17-OPEN，冷启/热重启/Wi-Fi/USB 通过 |
| **中兴 ZXHN G7715V5**（移动 Wi-Fi 7 FTTR）<br>[教程](docs/flashing/ttl-flash-g7715v5.md) | `zte_g7715v5` | ZX279133 / 512M / 256M SPI-NAND<br>10G PON + 1× 2.5G（ZX279201 + RTL8221B）+ 3× 1G + 双 USB + QCN9224 | 🟡 闪存持久化、拨号与双 USB 正常；**QCN9224 Wi-Fi 7 与下行 FTTR 暂不可用** |
| **中兴 ZXHN HX5-FM1Pro**（移动 FTTR）<br>[刷机总览](docs/flashing/README.md) | `zte_hx5_fm1pro` | **ZX279132 四核** / 512M / 256M SPI-NAND<br>多制式 10G PON + 1× 2.5G + 3× 1G + 双 USB + MT7916 | 🟡 10G-EPON 冷启、Wi-Fi 供电与 `40M + 192M` 分区已验证；原厂引导验签，需 BootWeb 或第三方引导器 |
| **中移铁通 CMDC DCMG150**（Combo PON + FTTR）<br>[安装与恢复](docs/flashing/ttl-flash-dcmg150.md) | `cmdc_dcmg150` | ZX279133 / 512M / 256M 并行 NAND<br>Combo PON + 1× 2.5G（ZX279201A + YT8821）+ 3× 1G + UX3326C FTTR + Wi-Fi 6 | 🟡 持久化与冷启已验证（185 MiB UBI），[已知问题](docs/flashing/ttl-flash-dcmg150.md#九已知问题) |
| **中兴 ZXHN G7615**（联通 / 电信）<br>[TTL 与引导](docs/flashing/ttl-flash-g7615.md) | `zte_g7615` | **ZX279132 四核** / 512M / 256M SPI-NAND<br>多制式 10G PON + 1× 2.5G + 3× 1G + 双 USB + MT7916 | 🔵 原厂 U-Boot 可 TFTP 跑内存版；写闪存需先刷 Syzygy U-Boot |
| **中兴 ZXHN G7615V2**（联通 FTTR）<br>[教程](docs/flashing/ttl-flash-g7615v2.md) | `zte_g7615v2` | ZX279133 / 512M / 256M SPI-NAND<br>多制式 10G PON + 1× 2.5G + 3× 1G + 双 USB + MT7916 + `zte-fttrd` | 🔵 需改引导变量，`16M + 216M UBI` |
| **中兴 ZXHN F7615UV3b**（联通 FTTR）<br>[教程](docs/flashing/ttl-flash-f7615uv3b.md) | `zte_f7615uv3b` | ZX279133 / 512M / 256M SPI-NAND<br>多制式 10G PON + 1× 2.5G + 3× 1G + 双 USB + MT7916 | 🔵 需改引导变量，下行 FTTR 口暂未适配 |
| **创维 SK-D849N CU**（联通）<br>[教程](docs/flashing/ttl-flash-sk-d849n-cu.md) | `skyworth_sk-d849n-cu` | ZX279133 / 512M / 256M SPI-NAND<br>10G PON + 1× 2.5G + 3× 1G + 双 USB + 可选 MT7916 | 🔵 需改引导变量，默认不带无线包，带无线卡需自行勾 `mt76` |
| **中兴 ZXHN G1615 CMCC**（移动 FTTR 从光猫）<br>[刷机总览](docs/flashing/README.md) | `zte_g1615-cmcc` | ZX279133 / 512M / 256M SPI-NAND<br>1× 2.5G（RTL8226B）+ 1× 1G，GN25L95 GPON BOSA + MT7916，无 USB | 🔵 initramfs 实机引导已验证（2026-12-22），`16M + 217M UBI` |
| **中兴 ZXHN G7606V6**（联通 FTTR 主网关）<br>[刷机总览](docs/flashing/README.md) | `zte_g7606v6` | ZX279133 / 512M / 256M SPI-NAND<br>1× 2.5G + 3× 1G + 双 USB + MT7916 + ZX279201A / UX3326S FTTR 下行 | 🔵 分区与驱动已就绪，`16M + 216M UBI`，待真机反馈 |
| **中国移动 FXM6000**（繁星 FTTR）<br>[调试与刷机](docs/flashing/ttl-flash-fxm6000.md) | `cmcc_fxm6000` | ZX279133 / 512M / 256M 并行 NAND<br>XG-PON + 1× 2.5G + 3× 1G + USB 3.0 + UX3326 FTTR + Wi-Fi 6 | 🧪 并行闪存免改引导分区已就绪，待真机落盘验证 |
| **中兴 ZXHN G7611V2**（千兆 FTTR）<br>[TFTP 说明](docs/flashing/README.md) | `zte_g7611v2` | ZX279133 / 512M / 256M SPI-NAND<br>10G PON + 4× 1G + 双 USB + ZX279201 FTTR + MT7916 | 🧪 全原厂分区只读，仅内存启动测试 |
| **星网锐捷 STAR SG659HZ**（联通 Wi-Fi 6）<br>[TFTP 说明](docs/flashing/README.md) | `star_sg659hz` | ZX279133 / 512M / 256M SPI-NAND<br>XG-PON + 1× 2.5G（YT8821）+ 3× 1G + 双 USB + MT7916 | 🧪 6M 内核槽压缩方案已预置，待真机验证 |
| **中兴 ZXEN G100S/G100P-17N3**（512M 闪存）<br>[TFTP 说明](docs/flashing/README.md) | `zte_g100s-17n3` | ZX279133 / 512M / **512M SPI-NAND**<br>XG-PON + 1× 2.5G + 4× 1G + 双 USB + UX3326S FTTR + MT7993 Wi-Fi 7 | 🧪 仅 512M 闪存版可用（不兼容 256M 的 G100P），待完整自检 |

### 4. `ZX279131` 平台光猫（4 款，独立 `zx279131` 目标）

| 机型 | Profile | 硬件 | 状态 |
| :--- | :--- | :--- | :--- |
| **锐捷 Ruijie T60G**<br>[刷机总览](docs/flashing/README.md) | `ruijie_t60g` | ZX279131 / 512M / 256M 并行 NAND<br>XG-PON（GN28L95）+ 4× 1G，支持 TC flower 卸载 | 🔵 64-bit FIT 内存启动已通，`kernel0` 槽 sysupgrade 已生成，待真机确认 |
| **中兴 ZXHN F4610U**<br>[刷机总览](docs/flashing/README.md) | `zte_f4610u` | ZX279131 / 512M / 256M SPI-NAND<br>10G-EPON（GN28L97）+ 4× 1G + 双 PCIe MT7916D + USB 3.0/2.0 | 🧪 初始适配，仅内存版 |
| **中兴 ZXHN F7610M0**<br>[刷机总览](docs/flashing/README.md) | `zte_f7610m0` | ZX279131 / 512M / 256M SPI-NAND<br>GN28L97 + 4× 1G + 双 PCIe MT7916D + USB 3.0/2.0 | 🧪 初始适配，仅内存版 |
| **中兴 ZXHN F7610U**<br>[刷机总览](docs/flashing/README.md) | `zte_f7610u` | ZX279131 / 512M / 256M SPI-NAND<br>GN28L97 + 4× 1G + 双 PCIe MT7916D + USB 3.0/2.0 | 🧪 初始适配，仅内存版 |

---

## 编译

Debian / Ubuntu 装好常规 OpenWrt 依赖（完整命令见 [`docs/build-and-packages/build-guide.md`](docs/build-and-packages/build-guide.md)）后：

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

- 产物在 `bin/targets/zte/zx279133/`；`ZX279131` 机型改用 `CONFIG_TARGET_zx279131=y` 与 `CONFIG_TARGET_zx279131_generic_DEVICE_ruijie_t60g=y`。
- 也可 `make menuconfig`：`Target System → ZTE SoCs` → `Subtarget → ZX279133 based boards` → `Target Profile`。
- **SR7420** 仓库不含外部引导文件，需按 [`docs/flashing/sr7420.md`](docs/flashing/sr7420.md) 准备 `sr7420-uboot.bin` / `sr7420-header.bin` 后带 `SR7420_UBOOT_BIN=... SR7420_HEADER_BIN=...` 编译。

---

## 文档

| 目录 | 中文 | English | 内容 |
| :--- | :--- | :--- | :--- |
| `docs/flashing/` | [刷机总表与安全须知](docs/flashing/README.md) | [Flashing Guide](docs/flashing/README.en.md) | TTL 接线防变砖、5 类分区方案、21 篇单机型步骤 |
| `docs/build-and-packages/` | [编译指南](docs/build-and-packages/build-guide.md) · [软件包清单](docs/build-and-packages/packages-matrix.md) | [Build Guide](docs/build-and-packages/build-guide.en.md) · [Packages](docs/build-and-packages/packages-matrix.en.md) | 编译环境、特殊机型参数、默认驱动与可选 LuCI 插件 |
| `docs/diagnostics/` | [自检与排障](docs/diagnostics/selftest-and-troubleshooting.md) | [Self-Test](docs/diagnostics/selftest-and-troubleshooting.en.md) | `zwrt-ppu-selftest` 9 项自检、光口/无线/流控排查、日志脱敏 |
| `docs/architecture/` | [硬件加速架构](docs/architecture/zfp-v4-acceleration.md) | [Offload Spec](docs/architecture/zfp-v4-acceleration.en.md) | 三层流表卸载、PPU 指令 SRAM 分区表 |
| `docs/development/` | [新机型适配](docs/development/new-device-and-pr-guide.md) | [Porting Guide](docs/development/new-device-and-pr-guide.en.md) | 硬件信息采集、`.dts + .mk` 模板、补丁规范 |

---

## 反馈与贡献

遇到网络不通、光口不注册、无线异常、重启等问题，先 SSH 跑一遍自检，把文本贴进 Issue：

```bash
cat /etc/os-release && uname -a
zwrt-ppu-selftest --all
dmesg | grep -Ei 'zx27913|npu|ppu|pon|woe|fnoffload|fttr|warn|bug|oops|panic' | tail -n 80
```

> 发帖前自行打码光猫 SN、LOID / 密码、PPPoE 账号、公网 IP 和 MAC 后三位；不要上传未脱敏的原厂 `parameter tags` 或整机备份。

提 PR 前先读 [`docs/development/new-device-and-pr-guide.md`](docs/development/new-device-and-pr-guide.md)：新增机型必须把原厂引导与校准分区全部设为 `read-only;`，未在真机验证写闪存前保持 `IMAGES :=` 只出内存版；改内核补丁保持 100% 0-offset 并跑通 `zwrt-ppu-selftest --all`（`FAIL=0`）。

---

## 致谢与许可

- **[OpenWrt](https://openwrt.org/) / [ImmortalWrt](https://github.com/immortalwrt/immortalwrt)**：构建系统、`firewall4`、`ubus` / `rpcd` / `ucode` 与 LuCI 框架。
- **[coolsnowwolf（Lean）](https://github.com/coolsnowwolf)**：项目推进中的开发指导。
- **Linux 内核与 `mac80211` / `mt76` / `ath12k`**：开源无线栈。
- **生态组件**：`prplMesh`、`msd_lite`、`rtp2httpd`、OpenAppFilter、`luci-theme-design`、AeroWRT、`luci-theme-argon`，以及 [@0x5826](https://github.com/0x5826) 的 [`openwrt-packages-extras`](https://github.com/0x5826/openwrt-packages-extras)（`luci-app-flowproxy`）。
- **引导与先行者**：Syzygy U-Boot（`ZX279132` 四核 64-bit FIT 引导、双 UBI 与 Web 恢复）；早期整理中兴平台分区与光模块校准资料的开发者。
- **机型适配与驱动贡献**：`vhu231`、`39moe`、`1948067484`、`cc201008`、`Heroicus`、`zhoufla`、`epyc66`、`gcshr`、`nKsyn`、`Nattsu39`、`ASDguy9527`、`deepsleepv4`、`fan0312`、`oyy321`、`danbao`、`Kikoch`、`Opnwall`、`sanwupro`、`sy1989`、`xiaoxiaozhou-zcx`、`YangHaoNing-CN`、`Aabandon`、`Adams`、`aybru`、`ccqwertyui`、`cheneylaw`、`DickDock`、`DreamLighter`、`fang`、`Morrowind`、`MousenIvan`、`OCEagle`、`oneshu`、`sKyissKy`、`wyd19841002-create`、`xe5700`、`yousalovehanser`、`YuZu`、`Zlion-Y`，以及所有帮忙测 `initramfs`、反馈自检报告与核对 GPIO 的用户。

主体遵循 **[GPL-2.0-only](COPYING)**；仓库内各独立软件包、固件与主题组件遵循各自声明的许可证。
