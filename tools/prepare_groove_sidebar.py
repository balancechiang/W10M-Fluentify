"""Prepare or reverse the verified Groove sidebar patch on a local PRI copy."""

import argparse
import hashlib
import json
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def transform(data, recipe, mode):
    """Accept only complete, known PRI states; preserve every other byte."""
    if recipe.get("schema_version") != 1:
        raise ValueError("Unsupported patch recipe version")
    matches = [
        name for name, state in recipe["states"].items()
        if len(data) == state["bytes"] and digest(data) == state["sha256"]
    ]
    if len(matches) != 1:
        raise ValueError("Unknown PRI hash/version; no patch was prepared")
    source = matches[0]
    if mode not in ("patch", "restore"):
        raise ValueError("Mode must be patch or restore")
    target = "parent_collapsed" if mode == "patch" else "original"
    result = bytearray(data)
    changed = []
    if source != target:
        operations = [op for op in recipe["transforms"]
                      if op["from"] == source and op["to"] == target]
        if len(operations) != 1:
            raise ValueError("No unique transform for this PRI state")
        end = 0
        for hunk in operations[0]["hunks"]:
            offset = hunk["offset"]
            before = bytes.fromhex(hunk["before_hex"])
            after = bytes.fromhex(hunk["after_hex"])
            if (not before or len(before) != len(after) or offset < end
                    or offset + len(before) > len(data)):
                raise ValueError("Invalid or overlapping patch hunk")
            if data[offset:offset + len(before)] != before:
                raise ValueError("Patch source bytes do not match")
            result[offset:offset + len(before)] = after
            end = offset + len(before)
            changed.append({"offset": offset, "length": len(before)})
    result = bytes(result)
    expected = recipe["states"][target]
    if len(result) != expected["bytes"] or digest(result) != expected["sha256"]:
        raise ValueError("Output hash/length does not match the verified target")
    return result, {
        "mode": mode,
        "input_state": source,
        "output_state": target,
        "input_sha256": digest(data),
        "output_sha256": digest(result),
        "bytes": len(result),
        "changed_ranges": changed,
        "changed_bytes": sum(a != b for a, b in zip(data, result)),
        "already_in_requested_state": source == target,
        "package_full_name": recipe["package_full_name"],
        "target_relative_path": recipe["target_relative_path"],
        "writes_to_phone": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path,
                        help="Local copy of the device resources.pri")
    parser.add_argument("--output", required=True, type=Path,
                        help="New local PRI output (must not exist)")
    parser.add_argument("--mode", choices=("patch", "restore"), default="patch")
    parser.add_argument("--recipe", type=Path, default=(
        Path(__file__).resolve().parents[1]
        / "assets/patches/groove-sidebar-spotify.json"))
    args = parser.parse_args()
    source, output = args.input.resolve(), args.output.resolve()
    report = output.with_name(output.name + ".verification.json")
    try:
        if source == output:
            raise ValueError("Input and output must be different files")
        if output.exists() or report.exists():
            raise ValueError("Output/report already exists; choose a new path")
        recipe = json.loads(args.recipe.read_text(encoding="utf-8"))
        result, details = transform(source.read_bytes(), recipe, args.mode)
        output.parent.mkdir(parents=True, exist_ok=True)
        # Exclusive creation also protects a file created after the preflight.
        with output.open("xb") as handle:
            handle.write(result)
        if digest(output.read_bytes()) != details["output_sha256"]:
            raise ValueError("Output readback verification failed")
        with report.open("x", encoding="utf-8") as handle:
            json.dump(details, handle, indent=2)
            handle.write("\n")
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Error: {error}\n")
    print(f"Prepared {output}")
    print(f"SHA-256: {details['output_sha256']}")
    print(f"Verification: {report}")
    print("Local output only; the phone has not been modified.")


if __name__ == "__main__":
    main()
