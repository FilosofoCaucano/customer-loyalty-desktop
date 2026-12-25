![Cover: a low-poly model of the project](docs/cover.jpg)

# Customer Loyalty Desktop

[![tests](https://github.com/FilosofoCaucano/customer-loyalty-desktop/actions/workflows/tests.yml/badge.svg)](https://github.com/FilosofoCaucano/customer-loyalty-desktop/actions/workflows/tests.yml)

Desktop app for a vehicle service business to track loyal customers, their purchases and the referral channels that bring them in. Built with **Python**, **PyQt5** and **SQLite**, with Excel reports generated through **openpyxl**.

![Main menu](docs/main-menu.png)

![Purchases filtered by date, with fictional data](docs/purchases.png)

## Features

- **Customers**: create, edit and delete customers. Loyal customers get an auto-generated code (`B####`).
- **Purchases**: record each invoice by plate and date, split into own services, products, spare parts and third-party services.
- **Automatic discount**: after 5 recorded visits, a customer gets 10% off the invoice total.
- **Referral channels**: manage the channels (e.g. parking lots) that refer customers, with a 10% commission per referred invoice.
- **Reports**: query purchases by date range and export them, along with commission reports, to Excel.

## Project structure

```
app/
├── main.py            # Entry point
├── Database/          # SQLite connection and schema (db_manager.py)
├── logic/             # Controller: business rules, discounts, commissions, reports
└── ui/                # PyQt5 windows and dialogs
Test/                  # Database and UI tests
app_database.db        # Sample database with test data
```

## Getting started

Requires Python 3.10+.

```bash
git clone https://github.com/FilosofoCaucano/customer-loyalty-desktop.git
cd customer-loyalty-desktop
pip install -r requirements.txt
python -m app.main
```

The app opens `app_database.db` in the folder it runs from, and creates the tables if they do not exist.

## Tests

```bash
python -m unittest discover -s Test -t .
```

They use a temporary database, so `app_database.db` is not modified.

## Tech stack

Python · PyQt5 · SQLite · openpyxl
