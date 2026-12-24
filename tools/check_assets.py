"""Verify indexed PNGs in each installable asset collection."""
import hashlib
import json
from pathlib import Path


def verify_collection(source, index):
    rows = json.loads(index.read_text(encoding="utf-8"))
    if isinstance(rows, dict):
        rows = [{"path": row["file"], "sha256": row["sha256"]} for row in rows["resources"]]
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
    actual = {path.relative_to(source).as_posix().lower() for path in source.rglob("*.png")}
    failures.extend(f"Unindexed PNG: {path}" for path in sorted(actual - paths))
    if failures:
        raise SystemExit("\n".join(failures))
    print(f"Verified {len(rows)} PNG files in {source.name}.")


def main():
    assets = Path(__file__).resolve().parents[1] / "assets"
    verify_collection(assets / "icons", assets / "icon-index.json")
    for name in ("optional-icons", "optional-badges", "shared-icons"):
        source = assets / name
        verify_collection(source, source / "icon-index.json")
    verify_collection(assets / "enterprise-file-icons", assets / "enterprise-file-icons/index.json")


if __name__ == "__main__":
    main()
