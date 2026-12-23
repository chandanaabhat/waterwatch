"""Part B: Water Usage Management."""
import re

from a import ask_text

RATES = {"Residential": 5.0, "Commercial": 10.0}  # money per unit
LIMITS = {"Residential": 500, "Commercial": 2000}  # units per month


def ask_month(prompt="Month (YYYY-MM): ", allow_blank=False):
    """Ask for a month such as 2026-11."""
    while True:
        month = input(prompt).strip()
        if month == "" and allow_blank:
            return ""
        if re.fullmatch(r"(19\d{2}|20(0\d|1\d|2[0-6]))-(0[1-9]|1[0-2])", month):
            return month
        print("Use YYYY-MM, for example 2026-11.")


def ask_units():
    """Ask for a sensible, non-negative number of units."""
    while True:
        try:
            units = float(input("Water units used: "))
        except ValueError:
            print("Please enter a number.")
            continue
        if 0 <= units <= 1000000:  # also rejects 'nan' and 'inf'
            return units
        print("Enter a value from 0 to 1000000.")


def calculate_bill(consumer_type, units):
    """Bill = units x rate for that consumer type."""
    return round(units * RATES[consumer_type], 2)


def month_taken(records, cid, month, skip_id=""):
    """Check whether this consumer already has a record for the month."""
    for rid, r in records.items():
        if rid != skip_id and r["consumer_id"] == cid and r["month"] == month:
            return True
    return False


def print_records(records):
    """Print usage records in month order."""
    if not records:
        print("No records found.")
        return
    print(f"{'Record':<8}{'Consumer':<10}{'Month':<9}{'Units':>9}{'Bill':>12}  Status")
    for rid, r in sorted(records.items(), key=lambda item: item[1]["month"]):
        status = "Paid" if r["paid"] else "Unpaid"
        print(f"{rid:<8}{r['consumer_id']:<10}{r['month']:<9}"
              f"{r['units']:>9.1f}{r['bill']:>12.2f}  {status}")


def record_usage(consumers, records):
    """Log one month of usage and store its bill."""
    rid = ask_text("Record ID: ").upper()
    if rid in records:
        print("That record ID already exists.")
        return False
    cid = ask_text("Consumer ID: ").upper()
    if cid not in consumers:
        print("Register this consumer first.")
        return False
    month = ask_month()
    if month_taken(records, cid, month):
        print("That month is already recorded. Use update instead.")
        return False
    units = ask_units()
    bill = calculate_bill(consumers[cid]["type"], units)
    records[rid] = {"consumer_id": cid, "month": month, "units": units,
                    "bill": bill, "paid": False}
    print(f"Saved. Bill: {bill:.2f}")
    return True


def update_record(consumers, records):
    """Correct a record's month or units and recalculate the bill."""
    rid = ask_text("Record ID to update: ").upper()
    if rid not in records:
        print("Record not found.")
        return False
    record = records[rid]
    cid = record["consumer_id"]
    month = ask_month("New month (Enter to keep): ", allow_blank=True)
    if month and month_taken(records, cid, month, skip_id=rid):
        print("That month already has a record.")
        return False
    if month:
        record["month"] = month
    if input("Change units? (y/n): ").strip().lower() == "y":
        units = ask_units()
        if units != record["units"]:
            record["units"] = units
            record["bill"] = calculate_bill(consumers[cid]["type"], units)
            record["paid"] = False  # the amount changed, so check payment again
    print(f"Updated. Bill: {record['bill']:.2f}")
    return True


def check_limits(consumers, records):
    """List every monthly record that is above the limit."""
    found = False
    for r in records.values():
        info = consumers[r["consumer_id"]]
        limit = LIMITS[info["type"]]
        if r["units"] > limit:
            print(f"{info['name']} ({r['consumer_id']}) {r['month']}: "
                  f"{r['units']:.1f} units, limit {limit}")
            found = True
    if not found:
        print("No one has exceeded a limit.")


def show_history(records):
    """Show history, filtered by consumer and/or month."""
    cid = input("Consumer ID (Enter for all): ").strip().upper()
    month = ask_month("Month (Enter for all): ", allow_blank=True)
    chosen = {}
    for rid, r in records.items():
        if cid in ("", r["consumer_id"]) and month in ("", r["month"]):
            chosen[rid] = r
    print_records(chosen)


def mark_payment(records):
    """Mark a bill as paid or unpaid."""
    rid = ask_text("Record ID: ").upper()
    if rid not in records:
        print("Record not found.")
        return False
    answer = ""
    while answer not in ("p", "u"):
        answer = input("Mark as (p)aid or (u)npaid: ").strip().lower()
    records[rid]["paid"] = answer == "p"
    print("Status updated.")
    return True


def pending_bills(records):
    """Add up unpaid bills per consumer and overall."""
    pending = {}
    for r in records.values():
        if not r["paid"]:
            cid = r["consumer_id"]
            pending[cid] = pending.get(cid, 0) + r["bill"]
    for cid, amount in pending.items():
        print(f"{cid}: {amount:.2f}")
    print(f"Total pending: {sum(pending.values()):.2f}")
