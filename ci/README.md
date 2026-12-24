# ZWRT CI · 云编译流水线（PoorMilk/ZWRT）

基于 [fxfall/ZWRT](https://github.com/fxfall/ZWRT)（ImmortalWrt 25.12 + Linux 7.3.7，中兴 ZX279133）的 GitHub Actions 云编译，仅保留 3 款无 Wi-Fi 光猫：

| 机型 | Profile | 状态 |
| --- | --- | --- |
| ZTE ZXHN F7005MV3 | `zte_f7005mv3` | 维护者自持实测 |
| ZTE ZXHN F7005TV3 | `zte_f7005tv3` | 自动编译，未实测 |
| STAR SG350H（兼容 SG351 / SG350 v1.1） | `star_sg350h` | 自动编译，未实测 |

定位为纯二层桥接光猫（只做 PON + IPTV）：固件只内置 `luci-app-zte-iptv`（VLAN / 组播绑定）与 `luci-app-zte-pon`（PON 状态），只保留 LuCI 自带 bootstrap 主题；防火墙 / dnsmasq / odhcpd / ppp 不编入，IPv6 运行时禁用，不再发布任何可选插件/主题。产物为平铺固件镜像，见 Release，`latest` 指向最新一次 `all` 构建（三款齐全）。
刷前务必备份原厂分区，确认 TTL 救砖方式。License: MIT / GPL-2.0


## 目录

- `ci/scripts/`：构建脚本（矩阵规划、缓存 key、配置生成、打包、APK 源发布等）
- `ci/configs/`：机型表与精简配置
- `ci/docker/`：预编译构建环境（`ghcr.io/poormilk/zwrt-env:ubuntu24.04`）

## 工作流（`.github/workflows/`）

| 文件 | 名称 | 触发 | 说明 |
| --- | --- | --- | --- |
| `firmware.yml` | ZWRT Firmware | 每周四 18:00 UTC（周五 02:00 北京）+ 手动 | 编译 `PoorMilk/ZWRT@next`，发布 Release（保留 6 个）与 Pages |
| `sync.yml` | Sync ZWRT | 每天 16:00 UTC（00:00 北京）+ 手动 | 把 `fxfall/ZWRT@next` 同步到本 fork 的 `next` |
| `poll-upstream.yml` | Poll Upstream ZWRT Updates | 每小时 :17 | `next` 有新提交时自动触发 `firmware.yml`（只改 `ci/`、`.github/` 的提交会跳过） |
| `toolchain.yml` | ZWRT Toolchain Cache | 每周日 02:00 UTC + 手动 | 预热预编译工具链缓存（Release `toolchain-cache`） |
| `docker-env.yml` | ZWRT Build Env | `ci/docker/**` 变更 + 每月 1 日 + 手动 | 构建并推送 `ghcr.io/poormilk/zwrt-env:ubuntu24.04` 构建镜像 |

## 发布规则

- Release tag：`zwrt-<target>-YYYYMMDD-HHMM`（北京时间），如 `zwrt-all-20261225-0200`
- 固件文件名固定不带时间戳：`zwrt-<设备>-sysupgrade.bin` / `zwrt-<设备>-initramfs.itb`，永久链接 `https://github.com/PoorMilk/ZWRT/releases/latest/download/zwrt-<设备>-sysupgrade.bin`（仅 `all` 构建更新 `latest`）
- Release 与 workflow run 各保留最近 6 条
- 在线 APK 源与固件门户：https://poormilk.github.io/ZWRT/
