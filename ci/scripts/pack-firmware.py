#!/usr/bin/env python3
"""Stage OpenWrt build outputs as flat, fixed-name firmware images (no .zip).

Per device (and optional Wi-Fi driver variant) two files are emitted:

  zwrt-<slug>[-mt76]-sysupgrade.bin   <- *-squashfs-sysupgrade.bin (if generated)
  zwrt-<slug>[-mt76]-initramfs.itb    <- *-initramfs.itb           (if generated)

File names carry no timestamp / short SHA so that
  https://github.com/PoorMilk/ZWRT/releases/latest/download/<name>
stays a permanent, stable link.

No checksum lists, README.txt, buildinfo/ or manifests are published.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def human_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KiB", "MiB", "GiB"):
        if size < 1024.0 or unit == "GiB":
            return f"{int(size)} B" if unit == "B" else f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{num_bytes} B"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--zwrt-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--devices", required=True)
    ap.add_argument("--job-id", required=True)
    ap.add_argument("--profiles", required=True, help="Comma-separated profile slugs")
    ap.add_argument("--wifi", default="none", choices=("none", "mt76"))
    ap.add_argument("--zwrt-sha", required=True)
    ap.add_argument("--kernel-ver", required=True)
    args = ap.parse_args()

    target_dir = Path(args.zwrt_dir) / "bin/targets/zte/zx279133"
    out_dir = Path(args.out_dir)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    reg = json.loads(Path(args.devices).read_text(encoding="utf-8"))
    by_slug = {d["slug"]: d for d in reg["devices"]}

    profiles = [p.strip() for p in args.profiles.split(",") if p.strip()]
    if not profiles:
        print("ERROR: Empty profiles list", file=sys.stderr)
        return 1

    checksums: list[str] = []
    suffix = f"-{args.wifi}" if args.wifi == "mt76" else ""

    for slug in profiles:
        dev_meta = by_slug.get(slug, {"slug": slug, "name": slug})
        openwrt_slug = dev_meta.get("openwrt_profile") or slug
        pat = re.compile(rf"-{re.escape(openwrt_slug)}-(squashfs-sysupgrade\.bin|initramfs\.itb)$")
        matched = sorted(
            [p for p in target_dir.iterdir() if p.is_file() and pat.search(p.name)],
            key=lambda p: p.name,
        )
        if not matched:
            print(
                f"ERROR: No firmware images found in {target_dir} for profile '{slug}' (OpenWrt '{openwrt_slug}')",
                file=sys.stderr,
            )
            for item in sorted(target_dir.iterdir()):
                print(f"  {item.name}", file=sys.stderr)
            return 1

        for src in matched:
            kind = "sysupgrade.bin" if src.name.endswith("-squashfs-sysupgrade.bin") else "initramfs.itb"
            # 固定文件名，不带时间戳 / 短 SHA，保证 releases/latest/download/<name> 永久有效
            dst_name = f"zwrt-{slug}{suffix}-{kind}"
            dst_path = out_dir / dst_name
            shutil.copy2(src, dst_path)
            checksums.append(f"{sha256_file(dst_path)}  {dst_name}")
            print(f"[OK] Staged {dst_name} ({human_size(dst_path.stat().st_size)}) <- {src.name}")

    # Optionally include ImageBuilder tarball if explicitly enabled
    for ib in sorted(target_dir.glob("*imagebuilder*.tar.*")):
        dst_name = f"{args.job_id}-{ib.name}" if args.wifi == "mt76" else ib.name
        dst_path = out_dir / dst_name
        shutil.copy2(ib, dst_path)
        checksums.append(f"{sha256_file(dst_path)}  {dst_name}")
        print(f"[OK] Copied ImageBuilder {dst_name} ({human_size(dst_path.stat().st_size)})")

    (out_dir / f"{args.job_id}.sha256sums").write_text(
        "\n".join(sorted(checksums, key=lambda l: l.split()[-1])) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
