"""La aplicación dice lo mismo en español, inglés y portugués, y no le falta ningún texto."""
import ast
import os
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from openpyxl import load_workbook
from PyQt5.QtWidgets import QApplication, QFileDialog, QLabel, QPushButton

from app import idiomas
from app.logic.demo import crear_demo
from app.ui import components, consulta_consumos, gestion_canales, gestion_clientes, styles
from app.ui.canal_dialogs import CanalDialog, ClienteDialog
from app.ui.main_window import MainWindow

qt = QApplication.instance() or QApplication([])
styles.aplicar(qt)


def escritos(ventana):
    """Lo que se lee en la ventana: los rótulos y los botones."""
    return {pieza.text() for clase in (QLabel, QPushButton) for pieza in ventana.findChildren(clase)}


class PruebasIdiomas(unittest.TestCase):
    def setUp(self):
        self.addCleanup(idiomas.poner, "es")
        idiomas.faltan.clear()

    def test_las_traducciones_usan_los_mismos_datos(self):
        datos = lambda texto: sorted(re.findall(r"{\w+}|<\w+>", texto))
        for texto, versiones in idiomas.TEXTOS.items():
            self.assertEqual(len(versiones), 2, texto)
            for version in versiones:
                self.assertEqual(datos(version), datos(texto), texto)

    def test_no_sobra_ni_falta_ninguna_traduccion(self):
        escritas, pedidas = set(), set()
        for archivo in Path(idiomas.__file__).parent.rglob("*.py"):
            if archivo.name == "idiomas.py":
                continue
            for nodo in ast.walk(ast.parse(archivo.read_text(encoding="utf-8"))):
                if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str):
                    escritas.add(nodo.value)
                if isinstance(nodo, ast.Call) and getattr(nodo.func, "id", "") == "t" and isinstance(nodo.args[0], ast.Constant):
                    pedidas.add(nodo.args[0].value)
        compuestos = {f"{verbo} {cosa}" for verbo in ("Agregar", "Editar") for cosa in ("cliente", "canal")} | {"Agregar"}
        self.assertEqual(pedidas - set(idiomas.TEXTOS), set())
        self.assertEqual(set(idiomas.TEXTOS) - escritas - compuestos, set())

    def test_se_recorre_entera_en_cada_idioma(self):
        ventana = MainWindow(crear_demo(), demo=True)
        ventana.controller.registrar_consumo((None, "SIN001", ventana.paginas.widget(4).rango.fechas()[1], 1000, 0, 0, 0, 1000, None))
        vistos = {}
        for codigo in idiomas.IDIOMAS:
            ventana.abrir(4)
            next(b for b in ventana.findChildren(QPushButton) if b.text() == codigo.upper()).click()
            self.assertEqual(ventana.paginas.currentIndex(), 4)
            for numero in range(5):
                ventana.abrir(numero)
            for modulo, numero in ((consulta_consumos, 1), (gestion_clientes, 2), (gestion_canales, 3)):
                pagina = ventana.paginas.widget(numero)
                pagina.tabla.selectRow(0)
                with patch.object(modulo, "confirmar", lambda *a: False):
                    pagina.btn_eliminar.click()
            for Formulario in (CanalDialog, ClienteDialog):
                for datos in (None, ["a", "b", "c"]):
                    Formulario(None, datos).guardar()
            registro = ventana.paginas.widget(0)
            self.assertEqual(registro.fecha_input.locale().name()[:2], codigo)
            registro.guardar_consumo()
            for visitas in range(7):
                components.Tarjeta.mostrar(registro.tarjeta, "Ana", visitas)
            vistos[codigo] = escritos(ventana.centralWidget())
        self.assertEqual(idiomas.faltan, set())
        self.assertIn("Register an invoice", vistos["en"])
        self.assertIn("Registrar uma fatura", vistos["pt"])
        self.assertNotIn("Guardar factura", vistos["en"] | vistos["pt"])

    def test_los_numeros_y_las_fechas_siguen_al_idioma(self):
        dichos = []
        for codigo in idiomas.IDIOMAS:
            idiomas.poner(codigo)
            campo = components.CampoDinero()
            campo.setText(idiomas.miles(1250000))
            self.assertEqual(campo.valor(), 1250000)
            dichos.append((components.pesos(50000), components.fecha_corta("2020-08-02")))
        self.assertEqual(dichos, [("$ 50.000", "2 ago 2020"), ("$ 50,000", "2 Aug 2020"), ("$ 50.000", "2 ago 2020")])

    def test_el_informe_sale_en_el_idioma_elegido(self):
        idiomas.poner("en")
        ventana = MainWindow(crear_demo(), demo=True)
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = os.path.join(carpeta, "r.xlsx")
            with patch.object(QFileDialog, "getSaveFileName", lambda *a: (ruta, "")):
                ventana.paginas.widget(4).generar_informe()
            libro = load_workbook(ruta)
            self.assertEqual(libro.sheetnames, ["Invoices", "Commissions", "Customers"])
            self.assertEqual(libro["Customers"]["D1"].value, "Last visit")
        self.assertEqual(idiomas.faltan, set())

    def test_recuerda_el_idioma(self):
        self.addCleanup(setattr, idiomas, "_archivo", None)
        with tempfile.TemporaryDirectory() as carpeta:
            Path(carpeta, "idioma.txt").write_text("pt", encoding="utf-8")
            idiomas.recordar_en(carpeta)
            self.assertEqual(idiomas.actual, "pt")
            idiomas.poner("en")
            self.assertEqual(Path(carpeta, "idioma.txt").read_text(encoding="utf-8"), "en")


if __name__ == "__main__":
    unittest.main()
