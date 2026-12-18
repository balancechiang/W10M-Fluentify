"""Verify the exact-version PNGs in the local asset collection."""
import hashlib
import json
from pathlib import Path


def main():
    assets = Path(__file__).resolve().parents[1] / "assets"
    source = assets / "local" / "icons"
    rows = json.loads((assets / "icon-index.json").read_text(encoding="utf-8"))
    paths = set()
    failures = []
    for row in rows:
        rel = Path(row["path"])
        path = source / rel
        if rel.is_absolute() or ".." in rel.parts or rel.suffix.lower() != ".png":
            failures.append(f"Invalid PNG path: {rel}")
        elif rel.as_posix().lower() in paths:
            failures.append(f"Duplicate: {rel}")
        elif not path.is_file():
            failures.append(f"Missing: {rel}")
        else:
            data = path.read_bytes()
            if not data.startswith(b"\x89PNG\r\n\x1a\n") or hashlib.sha256(data).hexdigest() != row["sha256"]:
                failures.append(f"PNG or SHA-256 mismatch: {rel}")
        paths.add(rel.as_posix().lower())
    if failures:
        raise SystemExit("\n".join(failures))
    print(f"Verified {len(rows)} PNG files.")


if __name__ == "__main__":
    main()
