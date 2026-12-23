"""Part C: Water Analytics."""

SPIKE_PERCENT = 50  # an increase above this is "unusual"


def total_by(records, field):
    """Total units grouped by 'consumer_id' or 'month'."""
    totals = {}
    for r in records.values():
        key = r[field]
        totals[key] = totals.get(key, 0) + r["units"]
    return totals


def top_three(consumers, records):
    """Show the three highest consumers."""
    totals = total_by(records, "consumer_id")
    ranked = sorted(totals.items(), key=lambda item: item[1], reverse=True)
    for rank, (cid, units) in enumerate(ranked[:3], start=1):
        print(f"{rank}. {consumers[cid]['name']} ({cid}): {units:.1f} units")


def total_and_peak(records):
    """Show total consumption and the busiest month."""
    months = total_by(records, "month")
    peak = max(months, key=months.get)
    print(f"Total consumption: {sum(months.values()):.1f} units")
    print(f"Peak month: {peak} ({months[peak]:.1f} units)")


def averages(records):
    """Show each consumer's monthly average and the overall figure."""
    totals = total_by(records, "consumer_id")
    for cid, total in totals.items():
        count = len([r for r in records.values() if r["consumer_id"] == cid])
        print(f"{cid}: {total / count:.1f} units per recorded month")
    print(f"Average total per consumer: {sum(totals.values()) / len(totals):.1f} units")


def spikes(consumers, records):
    """Compare each consumer's latest month with the previous recorded one."""
    found = False
    for cid in consumers:
        history = {r["month"]: r["units"]
                   for r in records.values() if r["consumer_id"] == cid}
        if len(history) < 2:
            continue  # nothing to compare
        months = sorted(history)  # YYYY-MM text sorts in date order
        old, new = history[months[-2]], history[months[-1]]
        # multiplying avoids dividing by zero when old is 0
        if new > old * (1 + SPIKE_PERCENT / 100):
            print(f"{cid}: {old:.1f} -> {new:.1f} units ({months[-2]} to {months[-1]})")
            found = True
    if not found:
        print("No unusual increases.")


def revenue(records):
    """Show billed, collected and pending money."""
    billed = sum(r["bill"] for r in records.values())
    collected = sum(r["bill"] for r in records.values() if r["paid"])
    print(f"Billed:    {billed:.2f}")
    print(f"Collected: {collected:.2f}")
    print(f"Pending:   {billed - collected:.2f}")


def show_all(consumers, records):
    """Run every analysis."""
    if not records:  # prevents max() and division errors
        print("No usage records yet.")
        return
    print("\n--- Top 3 ---")
    top_three(consumers, records)
    print("\n--- Totals ---")
    total_and_peak(records)
    print("\n--- Averages ---")
    averages(records)
    print("\n--- Unusual increases ---")
    spikes(consumers, records)
    print("\n--- Revenue ---")
    revenue(records)
