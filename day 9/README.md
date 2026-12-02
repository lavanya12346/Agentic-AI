# Day 9 – StyleHub Business Order Bot

## Project Overview

StyleHub is a business order management application developed using Python. It allows customers to view available products, place orders, validate order details, and store approved orders in Google Sheets and a local CSV file.

## Features

- Display product menu and prices.
- Accept customer orders.
- Validate customer details, product, size and quantity.
- Calculate total order amount.
- Generate unique order IDs.
- Store orders in CSV.
- Integrate Google Sheets.
- Maintain application logs.
- Handle Google Sheets connection failures.
- Provide a menu command through the application.

## Technologies Used

- Python
- Google Sheets API
- gspread
- Google Authentication
- CSV
- Logging
- python-dotenv

## Project Structure

```text
Day-9/
├── task.py
├── README.md
├── requirements.txt
├── .env
├── .env.example
├── .gitignore
├── credentials.json
├── sample_orders.csv
└── team.log
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Day-9
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate it

Windows:

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file using `.env.example`.

Add your Google Sheet ID and credentials filename.

### 6. Configure Google Sheets

- Create a Google Cloud project.
- Enable Google Sheets API.
- Create a service account.
- Download its JSON credentials.
- Share your Google Sheet with the service account email.
- Add the Sheet ID to `.env`.
- Ensure the first worksheet contains the expected column headings.

### 7. Run the application

```bash
python task.py
```

## Testing

1. View the product menu.
2. Place a valid order.
3. Test invalid product names.
4. Test invalid sizes.
5. Test invalid quantities.
6. Remove Google Sheet sharing permission and place an order.
7. Check the CSV backup and `team.log`.
8. Restore Google Sheet sharing permission.

## Extra Feature

The application includes a product menu with prices.

## Security

Never upload these files to GitHub:

- `.env`
- `credentials.json`
- `team.log`

## Expected Outcome

A Python-based business order management system that validates orders, stores order information locally, integrates Google Sheets, and handles external service failures.
