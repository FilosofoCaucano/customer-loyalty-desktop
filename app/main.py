"""Abre la aplicación. Con --demo usa datos inventados y no guarda nada."""
import os
import sys
from pathlib import Path

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication

from app import idiomas
from app.Database.db_manager import DBManager
from app.logic.controller import Controller
from app.logic.demo import crear_demo
from app.ui import styles
from app.ui.main_window import MainWindow


def ruta_de_datos():
    """El programa instalado guarda sus datos en la carpeta del usuario; el código fuente, donde se corre."""
    if not getattr(sys, "frozen", False):
        return "app_database.db"
    carpeta = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "ClientesFieles"
    carpeta.mkdir(parents=True, exist_ok=True)
    return str(carpeta / "app_database.db")


def main():
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
    app = QApplication(sys.argv)
    styles.aplicar(app)
    datos = ruta_de_datos()
    idiomas.recordar_en(Path(datos).parent)
    demo = "--demo" in sys.argv
    ventana = MainWindow(crear_demo() if demo else Controller(DBManager(datos)), demo)
    ventana.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
