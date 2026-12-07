"""Check workstation monitors from a CSV.

Usage: python3 main.py sample-monitors.csv
The CSV holds: workstation, monitor, serial, size_inches, connection,
status. A monitor is a DUPLICATE when its serial number is recorded
on more than one workstation, MISSING when its status is missing,
and WARN when it uses an analogue VGA connection (prefer DisplayPort
or HDMI) or has no serial recorded. Anything else is OK. Problems
come first, then OK monitors. Rows with a non-numeric size are
reported and skipped.
"""
import argparse
import csv
import sys
from collections import Counter


def load_monitors(path):
    monitors = []
    skipped = 0
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                size = int(row["size_inches"])
            except (KeyError, TypeError, ValueError):
                skipped += 1
                continue
            monitors.append({
                "workstation": row["workstation"].strip(),
                "monitor": row["monitor"].strip(),
                "serial": (row.get("serial") or "").strip(),
                "size": size,
                "connection": row["connection"].strip().upper(),
                "status": row["status"].strip().lower(),
            })
    return monitors, skipped


def verdict(monitor, serial_counts):
    if monitor["serial"] and serial_counts[monitor["serial"]] > 1:
        return ("DUPLICATE",
                f"serial {monitor['serial']} recorded on "
                f"{serial_counts[monitor['serial']]} workstations")
    if monitor["status"] == "missing":
        return ("MISSING", "monitor is recorded as missing")
    if monitor["connection"].upper() == "VGA":
        return ("WARN", "analogue VGA connection, prefer DisplayPort "
                        "or HDMI")
    if not monitor["serial"]:
        return ("WARN", "no serial number recorded")
    return ("OK", f"{monitor['size']}-inch, {monitor['connection']}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="monitors CSV file")
    args = parser.parse_args(argv)
    monitors, skipped = load_monitors(args.path)
    serial_counts = Counter(m["serial"] for m in monitors if m["serial"])
    results = [(m, *verdict(m, serial_counts)) for m in monitors]
    order = {"DUPLICATE": 0, "MISSING": 1, "WARN": 2, "OK": 3}
    results.sort(key=lambda r: (order[r[1]], r[0]["workstation"],
                                r[0]["monitor"]))
    print(f"Monitor inventory check: {len(results)} monitors")
    for monitor, label, detail in results:
        print(f"{monitor['workstation']} {monitor['monitor']}: "
              f"{label} - {detail}")
    counts = {v: sum(1 for _, label, _ in results if label == v)
              for v in order}
    print(f"{counts['DUPLICATE']} duplicate(s), {counts['MISSING']} missing, "
          f"{counts['WARN']} warning(s), {counts['OK']} OK.")
    if skipped:
        print(f"Skipped {skipped} row(s) with a non-numeric size.",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
