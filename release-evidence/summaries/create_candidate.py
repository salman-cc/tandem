#!/usr/bin/env python3
"""Reproduce a proposed source archive from a reviewed hash/mode/path list.

Run from repository root; refuses changed files and existing output. This does
not select files, certify a candidate, or perform a security review.
"""
import argparse
import gzip
import hashlib
import io
from pathlib import Path, PurePosixPath
import tarfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="TSV rows: SHA-256, octal mode, path")
    parser.add_argument("output", type=Path, help="new .tar.gz path")
    args = parser.parse_args()
    root = Path.cwd().resolve()
    entries = []
    seen = set()
    for line in args.manifest.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        digest, mode, name = line.split("\t", 2)
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or name in seen:
            raise ValueError("unsafe or duplicate path: " + name)
        seen.add(name)
        source = root / name
        if source.is_symlink() or not source.is_file() or not source.resolve().is_relative_to(root):
            raise ValueError("missing, symbolic or unsafe file: " + name)
        data = source.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("source hash mismatch: " + name)
        actual_mode = source.stat().st_mode & 0o777
        if actual_mode != int(mode, 8):
            raise ValueError("source mode mismatch: " + name)
        entries.append((name, int(mode, 8), data))
    if not entries:
        raise ValueError("empty candidate list")
    with args.output.open("xb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0) as compressed:
            with tarfile.open(fileobj=compressed, mode="w", format=tarfile.PAX_FORMAT) as archive:
                for name, mode, data in sorted(entries):
                    info = tarfile.TarInfo(name)
                    info.size, info.mode = len(data), mode
                    info.uid = info.gid = info.mtime = 0
                    info.uname = info.gname = ""
                    archive.addfile(info, io.BytesIO(data))
    print("Wrote", args.output, "SHA-256", hashlib.sha256(args.output.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
