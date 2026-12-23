"""Part D: Reports and Data Management."""
import csv
import json
import os

from b import LIMITS, ask_month

# build paths from this file's folder, so it works from anywhere
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
CONSUMERS_FILE = os.path.join(DATA, "consumers.csv")
USAGE_FILE = os.path.join(DATA, "usage.json")
BILLING_FILE = os.path.join(DATA, "billing.csv")


def save_all(consumers, records):
    """Write consumers, usage and billing files."""
    try:
        os.makedirs(DATA, exist_ok=True)

        with open(CONSUMERS_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["consumer_id", "name", "address", "type"])
            for cid, i in consumers.items():
                writer.writerow([cid, i["name"], i["address"], i["type"]])

        with open(USAGE_FILE, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=4)

        with open(BILLING_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["record_id", "consumer_id", "month", "units", "bill", "status"])
            for rid, r in records.items():
                status = "Paid" if r["paid"] else "Unpaid"
                writer.writerow([rid, r["consumer_id"], r["month"],
                                 r["units"], r["bill"], status])
    except OSError as error:  # e.g. a CSV is still open in Excel
        print("Could not save:", error)


def load_all():
    """Return (consumers, records), or None if a file is damaged."""
    consumers, records = {}, {}
    try:
        if os.path.exists(CONSUMERS_FILE):  # missing on first run
            with open(CONSUMERS_FILE, newline="", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    if row["type"] not in LIMITS:
                        raise ValueError("unknown consumer type")
                    consumers[row["consumer_id"]] = {
                        "name": row["name"],
                        "address": row["address"],
                        "type": row["type"],
                    }
        if os.path.exists(USAGE_FILE):
            with open(USAGE_FILE, encoding="utf-8") as f:
                records = json.load(f)
            for r in records.values():
                if r["consumer_id"] not in consumers:
                    raise ValueError("record for an unknown consumer")
    except (OSError, ValueError, KeyError, TypeError, AttributeError, csv.Error) as error:
        print("Could not load data:", repr(error))
        return None
    return consumers, records


def monthly_report(consumers, records):
    """Print a month's report and save it to a text file."""
    month = ask_month()
    rows = [r for r in records.values() if r["month"] == month]
    if not rows:
        print("No records for that month.")
        return
    lines = [f"WaterWatch Report: {month}", "=" * 40]
    units, billed, pending = 0, 0, 0
    for r in rows:
        info = consumers[r["consumer_id"]]
        status = "Paid" if r["paid"] else "Unpaid"
        flag = " (OVER LIMIT)" if r["units"] > LIMITS[info["type"]] else ""
        lines.append(f"{r['consumer_id']} {info['name']}: {r['units']:.1f} units, "
                     f"bill {r['bill']:.2f}, {status}{flag}")
        units += r["units"]
        billed += r["bill"]
        if not r["paid"]:
            pending += r["bill"]
    lines += ["-" * 40, f"Total units: {units:.1f}", f"Total billed: {billed:.2f}",
              f"Collected: {billed - pending:.2f}", f"Pending: {pending:.2f}"]
    report = "\n".join(lines)
    print(report)
    try:
        os.makedirs(DATA, exist_ok=True)
        path = os.path.join(DATA, f"report_{month}.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(report + "\n")
        print("Saved to", path)
    except OSError as error:
        print("Could not save report:", error)
