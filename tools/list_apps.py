"""List registered mobile applications from a local StateRepository snapshot."""
import argparse
import sqlite3
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--contains", default="", help="Filter by package name or AUMID")
    args = parser.parse_args()
    uri = args.database.resolve(strict=True).as_uri() + "?mode=ro"
    needle = "%" + args.contains + "%"
    with sqlite3.connect(uri, uri=True) as db:
        db.execute("PRAGMA query_only=ON")
        rows = db.execute(
            """
            SELECT p.PackageFullName, a.ApplicationUserModelId,
                   l.InstalledLocation, a.BackgroundColor,
                   a.Square44x44Logo, a.Square150x150Logo
            FROM Application a
            JOIN Package p ON p._PackageID = a.Package
            LEFT JOIN PackageLocation l ON l.Package = p._PackageID
            WHERE p.PackageFullName LIKE ? OR a.ApplicationUserModelId LIKE ?
            ORDER BY a.ApplicationUserModelId, p.PackageFullName
            """,
            (needle, needle),
        )
        print("PackageFullName\tAUMID\tInstalledLocation\tARGB\tSquare44\tSquare150")
        for package, aumid, location, color, small, medium in rows:
            print(
                package, aumid, location or "", f"#{color & 0xFFFFFFFF:08X}",
                small or "", medium or "", sep="\t",
            )


if __name__ == "__main__":
    main()
