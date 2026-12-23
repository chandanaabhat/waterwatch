"""WaterWatch entry point: menus that connect parts A to D."""
import a
import b
import c
import d


def consumer_menu(consumers, records):
    """Part A menu. Saves after any change."""
    print("\n1.Register 2.List 3.Search 4.Update 5.Delete 6.By type 0.Back")
    choice = input("Choice: ").strip()
    changed = False
    if choice == "1":
        changed = a.register(consumers)
    elif choice == "2":
        a.show_table(consumers)
    elif choice == "3":
        a.search(consumers)
    elif choice == "4":
        changed = a.update(consumers)
    elif choice == "5":
        changed = a.delete(consumers, records)
    elif choice == "6":
        a.show_by_type(consumers)
    elif choice != "0":
        print("Invalid choice.")
    if changed:
        d.save_all(consumers, records)


def usage_menu(consumers, records):
    """Part B menu. Saves after any change."""
    print("\n1.Record 2.Update 3.Over limit 4.History 5.Paid/Unpaid 6.Pending 0.Back")
    choice = input("Choice: ").strip()
    changed = False
    if choice == "1":
        changed = b.record_usage(consumers, records)
    elif choice == "2":
        changed = b.update_record(consumers, records)
    elif choice == "3":
        b.check_limits(consumers, records)
    elif choice == "4":
        b.show_history(records)
    elif choice == "5":
        changed = b.mark_payment(records)
    elif choice == "6":
        b.pending_bills(records)
    elif choice != "0":
        print("Invalid choice.")
    if changed:
        d.save_all(consumers, records)


def main():
    """Load data, then repeat the main menu until the user exits."""
    data = d.load_all()
    if data is None:
        print("Fix the file in data/ first. Nothing has been overwritten.")
        return
    consumers, records = data

    while True:
        print("\n=== WaterWatch ===")
        print("1. Consumers\n2. Usage and billing\n3. Analytics")
        print("4. Monthly report\n5. Save now\n6. Reload from files\n0. Exit")
        choice = input("Choice: ").strip()
        if choice == "1":
            consumer_menu(consumers, records)
        elif choice == "2":
            usage_menu(consumers, records)
        elif choice == "3":
            c.show_all(consumers, records)
        elif choice == "4":
            d.monthly_report(consumers, records)
        elif choice == "5":
            d.save_all(consumers, records)
            print("Save finished.")
        elif choice == "6":
            data = d.load_all()
            if data is not None:  # keep current data if loading fails
                consumers, records = data
                print("Reloaded.")
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nClosed. Completed changes were already saved.")
