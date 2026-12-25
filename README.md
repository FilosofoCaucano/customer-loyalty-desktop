![Cover: a low-poly model of the project](docs/cover.jpg)

# Customer Loyalty Desktop

[![tests](https://github.com/FilosofoCaucano/customer-loyalty-desktop/actions/workflows/tests.yml/badge.svg)](https://github.com/FilosofoCaucano/customer-loyalty-desktop/actions/workflows/tests.yml)

A desktop app for a vehicle workshop. Type a licence plate and the customer's loyalty card appears: one stamp per visit, and 10% off every invoice once the card is full.

**[Download for Windows](https://github.com/FilosofoCaucano/customer-loyalty-desktop/releases/latest/download/ClientesFieles.exe)**. It needs no installation. Choose *Try it with sample data* to look around with made-up data. The app speaks English, Spanish and Portuguese: it opens in the language of the computer, and the *ES EN PT* buttons change it.

![Registering an invoice: the loyalty card is full, so the total has a 10% discount](docs/register.png)

![The customers, with their cards and what they have spent](docs/customers.png)

![A report with the sales, the discounts and the commission of each referral channel](docs/reports.png)

## What it does

- **Invoices:** the plate brings back its customer and the visits so far. A new plate creates a customer with a unique code. The discount is applied before saving, so it can be told at the counter.
- **Customers:** search them, see their stamps, last visit and total, and edit or delete them.
- **Referral channels:** a neighbouring car park or petrol station that sends customers earns a 10% commission on their invoices.
- **Reports:** sales, discounts and commissions between two dates, saved as an Excel workbook with real numbers, dates and totals.

## How it is built

Python, PyQt5, SQLite and openpyxl.

```
app/
├── main.py      # entry point
├── idiomas.py   # every text in English and Portuguese; the code holds the Spanish
├── Database/    # the SQLite file; upgrades the tables of older versions
├── logic/       # the rules, the Excel report and the sample data
├── recursos/    # fonts, icon and mountains
└── ui/          # one window with five pages, and the widgets they share
Test/            # rules, report, every page and the three languages
```

## Running it from the code

With Python 3.10 or later:

```bash
git clone https://github.com/FilosofoCaucano/customer-loyalty-desktop.git
cd customer-loyalty-desktop
pip install -r requirements.txt
python -m app.main --demo
```

Without `--demo`, it keeps its data in `app_database.db`, in the folder it runs from. The Windows download keeps it in `%LOCALAPPDATA%\ClientesFieles`.

```bash
python -m unittest Test.test_database Test.test_ui Test.test_idiomas
```

## En español

Aplicación de escritorio para un taller de vehículos: escribes la placa y aparece la tarjeta del cliente, con un sello por visita y 10 % de descuento al llenarla. También lleva las comisiones de quienes recomiendan clientes y guarda informes en Excel. Funciona en español, inglés y portugués.

## Em português

Aplicativo de desktop para uma oficina de veículos: você digita a placa e aparece o cartão do cliente, com um selo por visita e 10% de desconto quando ele se completa. Também calcula as comissões de quem indica clientes e salva relatórios no Excel. Funciona em português, espanhol e inglês.

## Credits

Fonts: [Rubik](https://github.com/googlefonts/rubik) and [Atkinson Hyperlegible Next](https://github.com/googlefonts/atkinson-hyperlegible-next), under the SIL Open Font License. The code is under the [MIT licence](LICENSE).
