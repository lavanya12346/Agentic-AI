
import os
import csv
import logging
import uuid
from datetime import datetime

import gspread
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials

load_dotenv()

# ---------------- CONFIGURATION ----------------

BUSINESS_NAME = "StyleHub Fashion Store"

CSV_FILE = "sample_orders.csv"
LOG_FILE = "team.log"

SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
CREDENTIALS_FILE = os.getenv(
    "GOOGLE_CREDENTIALS",
    "credentials.json"
)

# ---------------- LOGGING ----------------

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ---------------- PRODUCT MENU ----------------

MENU = {
    "Kurti": 799,
    "Jeans": 1199,
    "T-Shirt": 499,
    "Saree": 1999,
    "Dress": 1499
}

HEADERS = [
    "Order ID",
    "Customer Name",
    "Product",
    "Size",
    "Quantity",
    "Price",
    "Total",
    "Order Status",
    "Order Date"
]


# ---------------- CSV SETUP ----------------

def create_csv():

    if not os.path.exists(CSV_FILE):

        with open(CSV_FILE, "w", newline="") as file:

            writer = csv.writer(file)
            writer.writerow(HEADERS)


# ---------------- GOOGLE SHEETS ----------------

def connect_google_sheet():

    if not SHEET_ID:
        logging.error("Google Sheet ID is missing")
        return None

    try:

        scopes = [
            "https://www.googleapis.com/auth/spreadsheets"
        ]

        credentials = Credentials.from_service_account_file(
            CREDENTIALS_FILE,
            scopes=scopes
        )

        client = gspread.authorize(credentials)

        sheet = client.open_by_key(
            SHEET_ID
        ).sheet1

        return sheet

    except Exception as error:

        logging.error(
            f"Google Sheets connection failed: {error}"
        )

        return None


# ---------------- DISPLAY MENU ----------------

def display_menu():

    print("\n========== STYLEHUB MENU ==========")

    for product, price in MENU.items():

        print(f"{product}: Rs.{price}")

    print("===================================")


# ---------------- VALIDATE ORDER ----------------

def validate_order(name, product, size, quantity):

    if not name.strip():
        return False

    if product not in MENU:
        return False

    if size.upper() not in ["S", "M", "L", "XL", "XXL"]:
        return False

    if quantity <= 0:
        return False

    return True


# ---------------- SAVE CSV ----------------

def save_csv(order):

    with open(CSV_FILE, "a", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            order["order_id"],
            order["name"],
            order["product"],
            order["size"],
            order["quantity"],
            order["price"],
            order["total"],
            order["status"],
            order["date"]
        ])

    logging.info(
        f"Order {order['order_id']} saved to CSV"
    )


# ---------------- SAVE GOOGLE SHEET ----------------

def save_google_sheet(order):

    sheet = connect_google_sheet()

    if sheet is None:
        logging.warning(
            "Google Sheet unavailable. CSV backup retained."
        )
        return False

    try:

        sheet.append_row([
            order["order_id"],
            order["name"],
            order["product"],
            order["size"],
            order["quantity"],
            order["price"],
            order["total"],
            order["status"],
            order["date"]
        ])

        logging.info(
            f"Order {order['order_id']} saved to Google Sheets"
        )

        return True

    except Exception as error:

        logging.error(
            f"Google Sheets save failed: {error}"
        )

        return False


# ---------------- CREATE ORDER ----------------

def create_order():

    name = input("Enter customer name: ").strip()

    product = input("Enter product name: ").strip()

    size = input("Enter size (S/M/L/XL/XXL): ").strip()

    try:
        quantity = int(input("Enter quantity: "))
    except ValueError:
        print("Invalid quantity!")
        return

    if not validate_order(
        name, product, size, quantity
    ):

        print("Invalid order details!")
        logging.warning("Invalid order attempted")
        return

    price = MENU[product]
    total = price * quantity

    order = {
        "order_id": str(uuid.uuid4())[:8],
        "name": name,
        "product": product,
        "size": size.upper(),
        "quantity": quantity,
        "price": price,
        "total": total,
        "status": "Approved",
        "date": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    }

    print("\n========== ORDER INVOICE ==========")

    for key, value in order.items():
        print(f"{key}: {value}")

    print("===================================")

    # Save locally first
    save_csv(order)

    # Save to Google Sheets
    saved = save_google_sheet(order)

    if saved:
        print("\nOrder saved to Google Sheets!")
    else:
        print("\nGoogle Sheets unavailable.")
        print("Order retained in CSV backup.")

    print("Order processing completed!")


# ---------------- MAIN PROGRAM ----------------

def main():

    create_csv()

    print(f"\nWelcome to {BUSINESS_NAME}")

    while True:

        print("\n1. View Menu")
        print("2. Place Order")
        print("3. Exit")

        choice = input("Choose an option: ")

        if choice == "1":

            display_menu()

        elif choice == "2":

            create_order()

        elif choice == "3":

            print("Thank you for visiting StyleHub!")
            break

        else:

            print("Invalid choice!")


if __name__ == "__main__":
    main()
