# Customer Loyalty Desktop

Desktop app for tracking customer loyalty at a vehicle workshop. The interface is in Spanish.

## Features

- Record purchases by license plate, split into own services, products, spare parts and third-party services.
- Apply a 10% discount automatically once a customer has five recorded visits.
- Export reports by date range to Excel, including a 10% commission column for the sales channel.

## Stack

Python, PyQt5, SQLite and openpyxl.

## Run it

```bash
pip install -r requirements.txt
python -m app.main
```

The included database contains generic test data.

## Known limitations

Adding, editing and deleting customers or channels from the interface is not implemented yet. Purchases must use an existing customer.
