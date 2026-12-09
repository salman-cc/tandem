#!/usr/bin/env python3
"""Create a read-only intake manifest on stdout; never certify evidence."""
import argparse
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path, help="already sanitized evidence file")
    for flag in ("evidence-id", "gate", "source-commit", "candidate-identity",
                 "executed-at", "operator", "environment", "procedure",
                 "exit-status", "reviewer"):
        parser.add_argument("--" + flag, default="")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    path = args.artifact.resolve(strict=True)
    try:
        relative = path.relative_to(root)
    except ValueError:
        parser.error("artifact must be inside the repository")
    if not path.is_file():
        parser.error("artifact must be a regular file")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    data = {k: v for k, v in vars(args).items() if k != "artifact"}
    missing = [k.replace("_", "-") for k, v in data.items() if not v.strip()]
    manifest = {
        "artifact_path": str(relative), "sha256": digest.hexdigest(),
        **data, "missing_metadata": missing,
        "intake_status": "INCOMPLETE" if missing else "AWAITING REVIEW",
        "verification_result": "NOT VERIFIED",
        "notice": "Hash identifies bytes, not provenance or test success; reviewer must independently assess.",
    }
    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
