"""Entry program for make.fun news-image-20261128.

Copies the pre-drawn entry.png (1024x1024, drawn by draw28.py from the
28 Nov 2026 news ledger) byte-for-byte to the output directory, then
verifies the copy: PNG signature, file size, and SHA-256 against the
source. Standard library only, no network, deterministic: the same
bytes are written on every run.
"""
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(out_dir, "entry.png")

    with open(src, "rb") as fh:
        signature = fh.read(len(PNG_SIGNATURE))
    if signature != PNG_SIGNATURE:
        raise SystemExit("entry.png is not a PNG (bad signature)")

    shutil.copyfile(src, dst)

    src_size = os.path.getsize(src)
    dst_size = os.path.getsize(dst)
    if src_size != dst_size or src_size > MAX_BYTES:
        raise SystemExit(
            f"size check failed: src {src_size} bytes, "
            f"dst {dst_size} bytes, limit {MAX_BYTES}")
    src_sha = sha256_of(src)
    dst_sha = sha256_of(dst)
    if src_sha != dst_sha:
        raise SystemExit(
            f"integrity check failed: src sha256 {src_sha}, "
            f"dst sha256 {dst_sha}")
    print(f"wrote {dst} ({dst_size} bytes, sha256 {dst_sha})")


if __name__ == "__main__":
    sys.exit(main())
