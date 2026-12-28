#!/usr/bin/env python3
"""
Atomic File Deployment & Rollback Guard with SHA-256 Verification.

- Verifies target file hash matches expected PRE state before modifying.
- Creates a verified backup + MANIFEST_SHA256.txt before touching target.
- Writes via temporary file + fsync + atomic os.replace.
- Re-reads target from disk to confirm POST hash; automatically restores PRE on mismatch.

Usage:
  python atomic_deploy_guard.py --target /path/to/prod.py --source ./patched.py --backup-dir ./backups --apply
"""
import argparse
import hashlib
import os
import sys
import time
from pathlib import Path


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def atomic_replace(target: Path, data: bytes, expected_sha: str) -> bool:
    tmp = target.parent / f"{target.name}.tmp_{os.getpid()}_{int(time.time())}"
    try:
        with open(tmp, "wb") as f:
            f.write(data)
            f.flush()
            try:
                os.fsync(f.fileno())
            except OSError:
                pass
        os.replace(tmp, target)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass

    if not target.is_file():
        return False
    return sha256_file(target) == expected_sha


def main() -> int:
    ap = argparse.ArgumentParser(description="Atomic Deployment Guard with SHA-256 Verification")
    ap.add_argument("--target", required=True, help="Destination file path")
    ap.add_argument("--source", required=True, help="New file path to deploy")
    ap.add_argument("--backup-dir", required=True, help="Directory for verified backups")
    ap.add_argument("--expected-pre-sha", default=None, help="Optional expected SHA-256 of current target")
    ap.add_argument("--apply", action="store_true", help="Execute deployment (dry-run if omitted)")
    args = ap.parse_args()

    target = Path(args.target)
    source = Path(args.source)

    if not target.is_file() or not source.is_file():
        print("ERROR: Target or source file does not exist.", file=sys.stderr)
        return 1

    pre_bytes = target.read_bytes()
    pre_sha = sha256_bytes(pre_bytes)
    post_bytes = source.read_bytes()
    post_sha = sha256_bytes(post_bytes)

    print(f"Target : {target} ({len(pre_bytes)} B | SHA-256: {pre_sha})")
    print(f"Source : {source} ({len(post_bytes)} B | SHA-256: {post_sha})")

    if args.expected_pre_sha and pre_sha != args.expected_pre_sha.upper():
        print(f"ERROR: Target SHA mismatch. Expected {args.expected_pre_sha.upper()}, got {pre_sha}", file=sys.stderr)
        return 2

    if pre_sha == post_sha:
        print("Target already matches source SHA-256. Nothing to do.")
        return 0

    if not args.apply:
        print("DRY-RUN OK: Pass --apply to create backup and execute atomic replacement.")
        return 0

    stamp = time.strftime("%Y%m%d_%H%M%S")
    bdir = Path(args.backup_dir) / f"DEPLOY_{stamp}"
    bdir.mkdir(parents=True, exist_ok=False)

    pre_bk = bdir / f"{target.stem}_pre_{stamp}{target.suffix}"
    post_bk = bdir / f"{target.stem}_post_{stamp}{target.suffix}"
    pre_bk.write_bytes(pre_bytes)
    post_bk.write_bytes(post_bytes)

    if sha256_file(pre_bk) != pre_sha or sha256_file(post_bk) != post_sha:
        print("ERROR: Backup verification failed. Aborting before touching target.", file=sys.stderr)
        return 1

    manifest = (
        f"# Atomic Deploy Manifest ({stamp})\n"
        f"{pre_sha}  {len(pre_bytes)}  {pre_bk.name}\n"
        f"{post_sha}  {len(post_bytes)}  {post_bk.name}\n"
    )
    (bdir / "MANIFEST_SHA256.txt").write_text(manifest, encoding="utf-8")

    if not atomic_replace(target, post_bytes, post_sha):
        print("ERROR: Post-replace verification failed! Rolling back to PRE...", file=sys.stderr)
        restored = atomic_replace(target, pre_bytes, pre_sha)
        print(f"Rollback status: {'SUCCESS' if restored else 'CRITICAL FAILURE'}", file=sys.stderr)
        return 1

    print(f"DEPLOY SUCCESS: Verified on disk ({post_sha}). Backup saved at {bdir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
