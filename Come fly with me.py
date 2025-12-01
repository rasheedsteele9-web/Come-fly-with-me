import re

ROWS = 5
COLS = ["A", "B", "C", "D"]

FIRST_CLASS_ROWS = {1, 2}
EMERGENCY_ROWS = {3, 4}

FIRST_CLASS_FEE = 35.00  # fee per first-class seat


def build_seat_codes():
    return [f"{r}{c}" for r in range(1, ROWS + 1) for c in COLS]


def seat_row(seat_code: str) -> int:
    return int(seat_code[:-1])


def is_valid_seat_code(seat_code: str) -> bool:
    return bool(re.fullmatch(r"[1-5][A-D]", seat_code))


def section_label(row: int) -> str:
    if row in FIRST_CLASS_ROWS:
        return "FIRST"
    if row in EMERGENCY_ROWS:
        return "EMERG"
    return "REG"


def display_chart(seats_taken: dict):
    print("\nSEATING CHART (X = taken)")
    print("  " + " ".join(COLS))
    for r in range(1, ROWS + 1):
        row_cells = []
        for c in COLS:
            code = f"{r}{c}"
            row_cells.append("X" if code in seats_taken else "O")
        print(f"{r} " + " ".join(row_cells) + f"   [{section_label(r)}]")
    print("\nLegend:")
    print(f"  FIRST (rows 1-2): ${FIRST_CLASS_FEE:.2f} fee per seat")
    print("  EMERG (rows 3-4): must accept emergency-assistance responsibility")
    print("  REG   (row 5): no fee\n")


def prompt_int(prompt: str, min_val: int, max_val: int) -> int:
    while True:
        raw = input(prompt).strip()
        if raw.isdigit():
            val = int(raw)
            if min_val <= val <= max_val:
                return val
        print(f"Please enter a whole number from {min_val} to {max_val}.")


def prompt_money(prompt: str) -> float:
    while True:
        raw = input(prompt).strip().replace("$", "")
        try:
            val = float(raw)
            if val >= 0:
                return val
        except ValueError:
            pass
        print("Please enter a valid non-negative amount (example: 35 or 35.00).")


def require_emergency_agreement() -> bool:
    print("\n*** EMERGENCY EXIT ROW SEAT SELECTED ***")
    print("You must be willing and able to assist the crew in case of emergency.")
    print('Type: I AGREE  (exactly) to accept responsibility.')
    ans = input("Response: ").strip()
    return ans == "I AGREE"


def choose_seat(seats_taken: dict, seats_in_cart: set) -> str:
    while True:
        seat = input("Enter seat code (example 2B): ").strip().upper()

        if not is_valid_seat_code(seat):
            print("Invalid seat format. Valid examples: 1A, 3D, 5C.")
            continue

        if seat in seats_taken:
            print(f"Seat {seat} is already taken. Choose another seat.")
            continue

        if seat in seats_in_cart:
            print(f"Seat {seat} is already in your cart. Choose a different seat.")
            continue

        row = seat_row(seat)

        if row in EMERGENCY_ROWS:
            if not require_emergency_agreement():
                print("Agreement not accepted. Please choose a different seat.")
                continue

        return seat


def main():
    seats_taken = {}  # seat_code -> passenger_name

    print("=== Come Fly With Me: Seat Purchase Simulator ===")
    print("There are 20 seats on this plane (Rows 1-5, Seats A-D).")

    while True:
        display_chart(seats_taken)
        print("Menu:")
        print("  1) Buy seat(s)")
        print("  2) View seating chart")
        print("  3) Quit")
        choice = input("Select an option (1-3): ").strip()

        if choice == "1":
            remaining = 20 - len(seats_taken)
            if remaining == 0:
                print("\nAll seats are sold out.\n")
                continue

            count = prompt_int(f"How many seats would you like to purchase? (1-{remaining}): ", 1, remaining)

            cart = []            # list of (seat_code, passenger_name)
            cart_seats = set()   # seat codes only, for quick duplicate checks

            for i in range(1, count + 1):
                print(f"\nSeat selection {i} of {count}")
                seat = choose_seat(seats_taken, cart_seats)
                name = input("Passenger name for this seat: ").strip()
                while not name:
                    print("Name cannot be blank.")
                    name = input("Passenger name for this seat: ").strip()

                cart.append((seat, name))
                cart_seats.add(seat)
                print(f"Added {seat} for {name} to cart.")

            # Calculate total fees
            first_class_count = sum(1 for (s, _) in cart if seat_row(s) in FIRST_CLASS_ROWS)
            total_due = first_class_count * FIRST_CLASS_FEE

            print("\n=== Purchase Summary ===")
            for seat, name in cart:
                row = seat_row(seat)
                sec = section_label(row)
                fee = FIRST_CLASS_FEE if row in FIRST_CLASS_ROWS else 0.0
                print(f"  {seat} [{sec}] - {name} - Fee: ${fee:.2f}")
            print(f"First-class seats: {first_class_count}")
            print(f"Total due: ${total_due:.2f}")

            # Collect payment if needed
            if total_due > 0:
                paid_total = 0.0
                while paid_total + 1e-9 < total_due:
                    remaining_due = total_due - paid_total
                    paid_now = prompt_money(f"Insert payment (${remaining_due:.2f} remaining): $")
                    paid_total += paid_now
                    if paid_total + 1e-9 < total_due:
                        print(f"Still owed: ${total_due - paid_total:.2f}")

                change = paid_total - total_due
                if change > 1e-9:
                    print(f"Payment accepted. Change returned: ${change:.2f}")
                else:
                    print("Payment accepted. No change.")

            # Finalize: mark seats as taken
            for seat, name in cart:
                seats_taken[seat] = name

            print("\n✅ Purchase complete! Seats assigned:")
            for seat, name in cart:
                print(f"  Boarding Pass -> {name} : Seat {seat}")
            print()

        elif choice == "2":
            # just re-loop; chart prints at top anyway
            continue

        elif choice == "3":
            print("Goodbye! Thanks for flying with us.")
            break

        else:
            print("Please choose 1, 2, or 3.")


if __name__ == "__main__":
    main()
