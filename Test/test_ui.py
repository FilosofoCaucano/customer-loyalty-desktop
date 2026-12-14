import os
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt5.QtWidgets import QApplication, QMessageBox, QPushButton

from app.ui import gestion_canales, gestion_clientes, registro_consumos
from Test.test_database import BaseTemporal

qt = QApplication.instance() or QApplication([])


def pulsar(ventana, texto):
    next(b for b in ventana.findChildren(QPushButton) if b.text() == texto).click()


def dialogo(datos):
    """Reemplaza el formulario por uno que el usuario ya llenó y guardó."""
    class Dialogo:
        def __init__(self, *args):
            pass

        def exec_(self):
            return 1

        def obtener_datos(self):
            return datos
    return Dialogo


@patch.object(QMessageBox, "information", lambda *a: None)
@patch.object(QMessageBox, "question", lambda *a: QMessageBox.Yes)
class PruebasBotones(BaseTemporal):
    def test_botones_de_clientes(self):
        ventana = gestion_clientes.GestionClientes(self.controller)
        with patch.object(gestion_clientes, "ClienteDialog", dialogo(("Ana", "A1"))):
            pulsar(ventana, "Agregar Cliente")
        ventana.table.setCurrentCell(0, 0)
        with patch.object(gestion_clientes, "ClienteDialog", dialogo(("Eva", "E1"))):
            pulsar(ventana, "Editar Cliente")
        self.assertEqual(ventana.table.item(0, 1).text(), "Eva")
        ventana.table.setCurrentCell(0, 0)
        pulsar(ventana, "Eliminar Cliente")
        self.assertEqual(ventana.table.rowCount(), 0)

    def test_botones_de_canales(self):
        ventana = gestion_canales.GestionCanales(self.controller)
        with patch.object(gestion_canales, "CanalDialog", dialogo(("Norte", "Parqueadero", "000"))):
            pulsar(ventana, "Agregar Canal")
        ventana.table.setCurrentCell(0, 0)
        with patch.object(gestion_canales, "CanalDialog", dialogo(("Sur", "Parqueadero", "111"))):
            pulsar(ventana, "Editar Canal")
        self.assertEqual(ventana.table.item(0, 1).text(), "Sur")
        ventana.table.setCurrentCell(0, 0)
        pulsar(ventana, "Eliminar Canal")
        self.assertEqual(ventana.table.rowCount(), 0)

    def test_registrar_consumo_de_una_placa_nueva(self):
        ventana = registro_consumos.RegistroConsumos(self.controller)
        ventana.placa_input.setText("DEM001")
        ventana.servicio_propios_input.setText("50000")
        with patch.object(QMessageBox, "critical") as error:
            pulsar(ventana, "Guardar")
        error.assert_not_called()
        self.assertEqual(self.controller.obtener_lista_clientes(), ["DEM001"])


if __name__ == "__main__":
    unittest.main()
