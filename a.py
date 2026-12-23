"""Part A: Consumer Management."""

TYPES = ["Residential", "Commercial"]


def ask_text(prompt):
    """Keep asking until the user types something."""
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print("This cannot be blank.")


def ask_type(allow_blank=False):
    """Ask for a consumer type. Blank is allowed only when updating."""
    while True:
        choice = input("Type (R = Residential, C = Commercial): ").strip().upper()
        if choice == "R":
            return "Residential"
        elif choice == "C":
            return "Commercial"
        elif choice == "" and allow_blank:
            return ""
        print("Please enter R or C.")


def show_table(consumers):
    """Print consumers as a table."""
    if not consumers:
        print("No consumers found.")
        return
    print(f"{'ID':<8}{'Name':<20}{'Type':<14}Address")
    print("-" * 60)
    for cid, info in consumers.items():
        print(f"{cid:<8}{info['name']:<20}{info['type']:<14}{info['address']}")


def register(consumers):
    """Add a new consumer. Returns True if data changed."""
    cid = ask_text("Consumer ID: ").upper()  # uppercase so c001 equals C001
    if cid in consumers:  # IDs must be unique
        print("That ID already exists.")
        return False
    consumers[cid] = {
        "name": ask_text("Name: "),
        "address": ask_text("Address: "),
        "type": ask_type(),
    }
    print("Consumer registered.")
    return True


def search(consumers):
    """Find consumers by part of an ID or name, ignoring case."""
    key = ask_text("Enter ID or name: ").lower()
    matches = {}
    for cid, info in consumers.items():
        if key in cid.lower() or key in info["name"].lower():
            matches[cid] = info
    show_table(matches)


def update(consumers):
    """Change details. A blank answer keeps the old value."""
    cid = ask_text("Consumer ID to update: ").upper()
    if cid not in consumers:
        print("Consumer not found.")
        return False
    print("Press Enter to keep the current value.")
    new_values = {
        "name": input("New name: ").strip(),
        "address": input("New address: ").strip(),
        "type": ask_type(allow_blank=True),
    }
    for field, value in new_values.items():
        if value:
            consumers[cid][field] = value
    print("Consumer updated.")
    return True


def delete(consumers, records):
    """Delete a consumer and their usage records after confirmation."""
    cid = ask_text("Consumer ID to delete: ").upper()
    if cid not in consumers:
        print("Consumer not found.")
        return False
    linked = [rid for rid, r in records.items() if r["consumer_id"] == cid]
    if linked:
        print(f"WARNING: {len(linked)} usage record(s), including any unpaid bills, "
              "will also be deleted.")
    if input("Are you sure? (y/n): ").strip().lower() != "y":
        print("Cancelled.")
        return False
    for rid in linked:  # avoid records that belong to nobody
        del records[rid]
    del consumers[cid]
    print("Deleted.")
    return True


def show_by_type(consumers):
    """Show Residential and Commercial consumers separately."""
    for wanted in TYPES:
        print(f"\n--- {wanted} ---")
        group = {cid: i for cid, i in consumers.items() if i["type"] == wanted}
        show_table(group)
