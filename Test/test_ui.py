import os
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt5.QtWidgets import QApplication, QFileDialog, QPushButton

from app.ui import consulta_consumos, gestion_canales, gestion_clientes, styles
from app.ui.canal_dialogs import ClienteDialog
from app.ui.main_window import MainWindow
from Test.test_database import BaseTemporal

qt = QApplication.instance() or QApplication([])
styles.aplicar(qt)

REGISTRAR, CONSUMOS, CLIENTES, CANALES, INFORMES = range(5)


def pulsar(pagina, texto):
    next(b for b in pagina.findChildren(QPushButton) if b.text() == texto).click()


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


class PruebasVentana(BaseTemporal):
    def setUp(self):
        super().setUp()
        self.ventana = MainWindow(self.controller)

    def abrir(self, numero):
        self.ventana.abrir(numero)
        return self.ventana.paginas.widget(numero)

    def facturar(self, placa="DEM001", monto="50.000"):
        pagina = self.abrir(REGISTRAR)
        pagina.placa_input.setText(placa)
        pagina.montos["Servicio propio"].setText(monto)
        pulsar(pagina, "Guardar factura")
        return pagina

    def test_registrar_una_placa_nueva_crea_su_cliente(self):
        pagina = self.facturar()
        self.assertIn("DEM001 guardada: $ 50.000", pagina.aviso.text())
        self.assertEqual(self.controller.obtener_lista_clientes(), ["DEM001"])
        self.assertEqual(pagina.placa_input.text(), "")
        self.assertEqual(pagina.montos["Servicio propio"].valor(), 0)
        self.assertEqual([pagina.cliente_input.itemText(i) for i in range(pagina.cliente_input.count())], ["El dueño de la placa", "DEM001"])

    def test_la_tarjeta_llena_da_el_descuento(self):
        for _ in range(5):
            pagina = self.facturar()
        pagina.placa_input.setText("DEM001")
        pagina.montos["Productos"].setText("100.000")
        self.assertEqual(pagina.tarjeta.visitas, 5)
        self.assertIn("10 % menos", pagina.tarjeta.mensaje())
        self.assertEqual(pagina.total.text(), "$ 90.000")
        pulsar(pagina, "Guardar factura")
        self.assertIn("$ 90.000, con su 10 % de descuento", pagina.aviso.text())

    def test_no_guarda_facturas_incompletas(self):
        self.assertIn("Falta la placa", self.facturar(placa="").aviso.text())
        self.assertIn("en cero", self.facturar(monto="").aviso.text())
        self.assertEqual(self.controller.contar_consumos(), 0)

    def test_eliminar_una_factura(self):
        self.facturar()
        pagina = self.abrir(CONSUMOS)
        self.assertEqual(pagina.resumen.text(), "1 factura · $ 50.000")
        pagina.tabla.selectRow(0)
        with patch.object(consulta_consumos, "confirmar", lambda *a: True):
            pulsar(pagina, "Eliminar factura")
        self.assertEqual(self.controller.contar_consumos(), 0)

    def test_agregar_editar_y_eliminar_clientes(self):
        pagina = self.abrir(CLIENTES)
        with patch.object(gestion_clientes, "ClienteDialog", dialogo(("Ana", "A1"))):
            pulsar(pagina, "Agregar cliente")
        pagina.tabla.selectRow(0)
        with patch.object(gestion_clientes, "ClienteDialog", dialogo(("Eva", "E1"))):
            pulsar(pagina, "Editar")
        self.assertEqual(pagina.tabla.item(0, 0).text(), "Eva")
        pagina.buscar.setText("nadie")
        self.assertEqual(pagina.tabla.rowCount(), 0)
        pagina.buscar.setText("e1")
        pagina.tabla.selectRow(0)
        with patch.object(gestion_clientes, "confirmar", lambda *a: True):
            pulsar(pagina, "Eliminar")
        self.assertEqual(self.controller.obtener_clientes(), [])

    def test_agregar_editar_y_eliminar_canales(self):
        pagina = self.abrir(CANALES)
        with patch.object(gestion_canales, "CanalDialog", dialogo(("Norte", "Parqueadero", "000"))):
            pulsar(pagina, "Agregar canal")
        pagina.tabla.selectRow(0)
        with patch.object(gestion_canales, "CanalDialog", dialogo(("Sur", "Parqueadero", "111"))):
            pulsar(pagina, "Editar")
        self.assertEqual(pagina.tabla.item(0, 0).text(), "Sur")
        pagina.tabla.selectRow(0)
        with patch.object(gestion_canales, "confirmar", lambda *a: True):
            pulsar(pagina, "Eliminar")
        self.assertEqual(self.controller.obtener_canales(), [])

    def test_el_formulario_exige_un_nombre(self):
        formulario = ClienteDialog()
        formulario.guardar()
        self.assertEqual(formulario.falta.text(), "Falta: nombre.")
        self.assertEqual(formulario.result(), 0)
        formulario.entradas[0].setText(" Ana ")
        formulario.guardar()
        self.assertEqual((formulario.result(), formulario.obtener_datos()), (1, ("Ana", "")))

    def test_guardar_el_informe(self):
        self.facturar()
        pagina = self.abrir(INFORMES)
        self.assertEqual(pagina.cifras["Vendido"].text(), "$ 50.000")
        with patch.object(QFileDialog, "getSaveFileName", lambda *a: ("informe", "")):
            pulsar(pagina, "Guardar en Excel")
        self.assertTrue(os.path.exists("informe.xlsx"))
        self.assertIn("informe.xlsx", pagina.aviso.text())

    def test_los_datos_de_ejemplo_se_abren_aparte(self):
        pulsar(self.ventana, "Ver con datos de ejemplo")
        demo = self.ventana.ventana_demo
        demo.hide()
        self.assertGreater(demo.controller.contar_consumos(), 50)
        self.assertEqual(self.controller.contar_consumos(), 0)
        self.assertFalse(self.ventana.btn_ejemplo.isHidden())
        self.facturar()
        self.assertTrue(self.ventana.btn_ejemplo.isHidden())


if __name__ == "__main__":
    unittest.main()
