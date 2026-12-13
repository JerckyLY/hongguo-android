#!/usr/bin/env python3
"""生成红果音效版 release 的 update.json（字段与 App 内 UpdateManifestCodec 对齐）。"""
import argparse
import datetime as _dt
import hashlib
import json
import os


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apk", required=True, help="签名后的 APK 路径")
    ap.add_argument("--repo", required=True, help="owner/repo，例如 someone/hongguo-android")
    ap.add_argument("--tag", required=True, help="release tag，例如 audio-12")
    ap.add_argument("--version-code", required=True, type=int)
    ap.add_argument("--version-name", required=True)
    ap.add_argument("--min-sdk", default=26, type=int)
    ap.add_argument("--notes", default="")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    data = open(args.apk, "rb").read()
    digest = hashlib.sha256(data).hexdigest()
    asset = os.path.basename(args.apk)
    manifest = {
        "schemaVersion": 1,
        "applicationId": "com.hongguo.android",
        "versionCode": args.version_code,
        "versionName": args.version_name,
        "apkUrl": f"https://github.com/{args.repo}/releases/download/{args.tag}/{asset}",
        "sha256": digest,
        "sizeBytes": len(data),
        "minSdk": args.min_sdk,
        "notes": args.notes,
        "publishedAt": _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(f"wrote {args.out}: {manifest['versionName']} ({manifest['versionCode']}), {len(data)} bytes, {digest[:12]}…")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
