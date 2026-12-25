"""Los colores, las letras y la hoja de estilos de toda la aplicación."""
from pathlib import Path

from PyQt5.QtGui import QFont, QFontDatabase, QIcon

RECURSOS = Path(__file__).resolve().parent.parent / "recursos"

CIELO, NOCHE = "#1747D6", "#0B1D5C"
HUESO, CARTA, LINEA = "#F4EFE2", "#FFFCF4", "#D8CEB6"
TINTA, SUAVE = "#14231C", "#4B5A50"
ORO, ORO_OSCURO = "#E2B23C", "#A87A17"
MAR, MAR_OSCURO = "#2FA39A", "#1B6F69"
ALERTA = "#A82C1E"

TITULOS, TEXTOS = "Rubik ExtraBold", "Atkinson Hyperlegible Next"

HOJA = f"""
* {{ font-family: "{TEXTOS}"; font-size: 15px; color: {TINTA}; }}
QMainWindow, QDialog, QMessageBox, QStackedWidget {{ background: {HUESO}; }}

QLabel[papel="titulo"] {{ font-family: "{TITULOS}"; font-size: 30px; }}
QLabel[papel="subtitulo"] {{ font-family: "{TITULOS}"; font-size: 18px; }}
QLabel[papel="cifra"] {{ font-family: "{TITULOS}"; font-size: 34px; }}
QLabel[papel="nota"] {{ color: {SUAVE}; }}
QLabel[papel="aviso"] {{ background: #DDF1EE; border-left: 6px solid {MAR}; padding: 9px 14px; font-weight: 700; }}
QLabel[papel="error"] {{ background: #F8E1DC; border-left: 6px solid {ALERTA}; padding: 9px 14px; font-weight: 700; }}

QLineEdit, QDateEdit, QComboBox {{
    background: white; border: 2px solid {LINEA}; padding: 7px 10px; min-height: 24px;
    selection-background-color: {CIELO}; selection-color: white;
}}
QLineEdit:focus, QDateEdit:focus, QComboBox:focus {{ border-color: {CIELO}; }}
QLineEdit#placa {{ font-family: "{TITULOS}"; font-size: 24px; min-height: 34px; }}
QDateEdit#fecha {{ min-height: 37px; }}
QDateEdit::drop-down, QComboBox::drop-down {{ border: none; width: 30px; }}
QDateEdit::down-arrow, QComboBox::down-arrow {{ image: url("{(RECURSOS / 'flecha.png').as_posix()}"); width: 12px; height: 8px; }}
QComboBox QAbstractItemView {{ background: white; border: 2px solid {LINEA}; outline: none; padding: 4px; selection-background-color: #DCE4FB; selection-color: {TINTA}; }}

QPushButton {{ background: {CARTA}; border: 2px solid {LINEA}; border-bottom-width: 5px; padding: 7px 16px; font-weight: 700; }}
QPushButton:hover {{ background: white; }}
QPushButton:pressed {{ border-bottom-width: 2px; margin-top: 3px; }}
QPushButton:focus {{ border-color: {CIELO}; }}
QPushButton:disabled {{ color: #9A9C8E; }}
QPushButton[papel="principal"] {{ background: {ORO}; border: none; border-bottom: 5px solid {ORO_OSCURO}; padding: 11px 24px 9px; }}
QPushButton[papel="principal"]:hover {{ background: #EDC255; }}
QPushButton[papel="principal"]:focus {{ border-bottom-color: {TINTA}; }}
QPushButton[papel="principal"]:disabled {{ background: #EADFC2; border-bottom-color: {LINEA}; }}
QPushButton[papel="atajo"] {{ border: none; background: transparent; color: {CIELO}; padding: 7px 8px; }}
QPushButton[papel="atajo"]:hover, QPushButton[papel="atajo"]:focus {{ text-decoration: underline; }}

QPushButton[papel="menu"] {{ background: transparent; border: none; border-left: 6px solid transparent; color: white; padding: 12px 16px; text-align: left; font-size: 17px; }}
QPushButton[papel="menu"]:hover, QPushButton[papel="menu"]:focus {{ background: rgba(255, 255, 255, 38); }}
QPushButton[papel="menu"]:checked {{ background: {HUESO}; color: {TINTA}; border-left-color: {ORO}; }}
QPushButton[papel="idioma"] {{ background: {NOCHE}; border: none; color: white; padding: 8px 0; }}
QPushButton[papel="idioma"]:hover, QPushButton[papel="idioma"]:focus {{ background: {CIELO}; }}
QPushButton[papel="idioma"]:checked {{ background: {HUESO}; color: {TINTA}; }}
QPushButton[papel="ejemplo"] {{ background: transparent; border: 2px solid rgba(255, 255, 255, 150); color: white; padding: 8px; }}
QPushButton[papel="ejemplo"]:hover, QPushButton[papel="ejemplo"]:focus {{ background: rgba(255, 255, 255, 38); }}

QTableWidget {{ background: {CARTA}; alternate-background-color: #FAF4E6; border: 2px solid {LINEA}; outline: none; selection-background-color: #DCE4FB; selection-color: {TINTA}; }}
QTableWidget::item {{ padding: 0 10px; border: none; }}
QHeaderView {{ background: {CARTA}; }}
QHeaderView::section {{ background: {CARTA}; border: none; border-bottom: 3px solid {CIELO}; padding: 9px 13px; font-weight: 700; }}
QScrollBar:vertical {{ background: transparent; width: 12px; }}
QScrollBar:horizontal {{ height: 0; }}
QScrollBar::handle:vertical {{ background: #BDB294; min-height: 40px; margin: 2px; }}
QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page {{ background: none; height: 0; }}
QCalendarWidget QAbstractItemView {{ background: white; selection-background-color: {CIELO}; selection-color: white; }}
QCalendarWidget QToolButton {{ background: {CARTA}; padding: 6px; }}
"""


def aplicar(app):
    """Deja la aplicación con sus letras y su ícono."""
    for letra in (RECURSOS / "letras").glob("*.ttf"):
        QFontDatabase.addApplicationFont(str(letra))
    app.setStyle("Fusion")
    app.setWindowIcon(QIcon(str(RECURSOS / "icono.ico")))
    app.setStyleSheet(HOJA)


def letra(familia, pixeles, negrita=False):
    """Una letra para lo que se dibuja a mano."""
    fuente = QFont(familia)
    fuente.setPixelSize(pixeles)
    fuente.setBold(negrita)
    return fuente
