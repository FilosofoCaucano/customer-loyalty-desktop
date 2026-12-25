import os
import sqlite3
import tempfile
import unittest
from datetime import date

from openpyxl import load_workbook

from app.Database.db_manager import DBManager
from app.logic.controller import Controller
from app.logic.demo import crear_demo
from app.logic.reports import guardar_informe


class BaseTemporal(unittest.TestCase):
    """Cada prueba usa su propia base de datos en una carpeta temporal."""

    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.inicio = os.getcwd()
        os.chdir(self.carpeta.name)
        self.db = DBManager()
        self.controller = Controller(self.db)

    def tearDown(self):
        self.db.cerrar_conexion()
        os.chdir(self.inicio)
        self.carpeta.cleanup()

    def registrar(self, cliente_id, total=100.0, canal_id=None, placa="DEM001"):
        return self.controller.registrar_consumo(
            (cliente_id, placa, "2026-11-02", total, 0, 0, 0, total, canal_id)
        )


class PruebasController(BaseTemporal):
    def test_clientes(self):
        self.controller.agregar_cliente(("Ana", "A1"))
        cliente_id = self.controller.obtener_id_cliente("Ana")
        self.controller.editar_cliente(cliente_id, ("Ana Demo", "A2"))
        self.assertEqual(self.controller.obtener_clientes(), [(cliente_id, "Ana Demo", "A2")])
        self.controller.eliminar_cliente(cliente_id)
        self.assertEqual(self.controller.obtener_clientes(), [])

    def test_canales(self):
        self.controller.agregar_canal(("Norte", "Parqueadero", "000"))
        canal_id = self.controller.obtener_id_canal("Norte")
        self.controller.editar_canal(canal_id, ("Sur", "Parqueadero", "111"))
        self.assertEqual(self.controller.obtener_canales(), [(canal_id, "Sur", "Parqueadero", "111")])
        self.controller.eliminar_canal(canal_id)
        self.assertEqual(self.controller.obtener_canales(), [])

    def test_cliente_fiel_se_crea_una_sola_vez(self):
        primero = self.controller.registrar_cliente_fiel("DEM001")
        self.assertIsNotNone(primero)
        self.assertEqual(self.controller.registrar_cliente_fiel("DEM001"), primero)
        self.assertEqual(len(self.controller.obtener_clientes()), 1)

    def test_descuento_despues_de_cinco_visitas(self):
        cliente_id = self.controller.registrar_cliente_fiel("DEM001")
        totales = [self.registrar(cliente_id) for _ in range(6)]
        self.assertEqual(totales, [100.0] * 5 + [90.0])
        guardados = [f[0] for f in self.db.obtener_datos("SELECT total_factura FROM consumos ORDER BY id")]
        self.assertEqual(guardados, totales)

    def test_eliminar_cliente_conserva_sus_consumos(self):
        cliente_id = self.controller.registrar_cliente_fiel("DEM001")
        self.registrar(cliente_id)
        self.controller.eliminar_cliente(cliente_id)
        informe = self.controller.obtener_informe("2026-11-01", "2026-11-30")
        self.assertEqual(informe[0][2], "Sin Cliente")

    def test_solo_gana_comision_el_canal_que_trajo_la_factura(self):
        self.controller.agregar_canal(("Norte", "Parqueadero", "000"))
        canal_id = self.controller.obtener_id_canal("Norte")
        cliente_id = self.controller.registrar_cliente_fiel("DEM001")
        self.registrar(cliente_id, 200.0)
        self.registrar(cliente_id, 300.0, canal_id)
        comisiones = {fila[3]: fila[9] for fila in self.controller.obtener_informe("2026-11-01", "2026-11-30")}
        self.assertEqual(comisiones, {"Sin Canal": 0, "Norte": 30.0})
        self.assertEqual(self.controller.resumen_canales()[0][4:], (1, 30.0))
        self.assertEqual(self.controller.resumen_canales("2026-12-01", "2026-12-31")[0][4:], (0, 0))

    def test_la_placa_recuerda_a_su_cliente(self):
        self.controller.agregar_cliente(("Ana", "A1"))
        ana = self.controller.obtener_id_cliente("Ana")
        self.assertIsNone(self.controller.cliente_de_placa("DEM002"))
        self.registrar(ana, placa="DEM002")
        self.assertEqual(self.controller.cliente_de_placa("DEM002"), ana)

    def test_los_codigos_no_se_repiten(self):
        for numero in range(300):
            self.controller.agregar_cliente((f"Cliente {numero}", ""))
        codigos = [codigo for _, _, codigo in self.controller.obtener_clientes()]
        self.assertEqual(len(set(codigos)), 300)

    def test_el_informe_de_excel_lleva_numeros_y_fechas(self):
        self.controller.agregar_canal(("Norte", "Parqueadero", "000"))
        self.registrar(self.controller.registrar_cliente_fiel("DEM001"), 50000.0, self.controller.obtener_id_canal("Norte"))
        guardar_informe("informe.xlsx", self.controller, "2026-11-01", "2026-11-30")
        libro = load_workbook("informe.xlsx")
        self.assertEqual(libro.sheetnames, ["Consumos", "Comisiones", "Clientes"])
        fila = [celda.value for celda in libro["Consumos"][2]]
        self.assertEqual(fila[0].date(), date(2026, 11, 2))
        self.assertEqual(fila[1:], ["DEM001", "DEM001", "Norte", 50000, 0, 0, 0, 50000, 5000])
        self.assertEqual(libro["Comisiones"]["E2"].value, 5000)
        self.assertEqual(libro["Consumos"]["I3"].value, "=SUM(I2:I2)")
        libro.close()

    def test_los_datos_de_ejemplo_no_tocan_los_reales(self):
        demo = crear_demo(date(2026, 12, 1))
        self.assertGreater(demo.contar_consumos(), 50)
        self.assertEqual(self.controller.contar_consumos(), 0)


class PruebasBaseAntigua(unittest.TestCase):
    def test_agrega_columnas_sin_perder_datos(self):
        inicio = os.getcwd()
        with tempfile.TemporaryDirectory() as carpeta:
            os.chdir(carpeta)
            try:
                vieja = sqlite3.connect("app_database.db")
                vieja.execute(
                    "CREATE TABLE clientes (id INTEGER PRIMARY KEY AUTOINCREMENT, "
                    "nombre TEXT NOT NULL, codigo_cliente TEXT NOT NULL)"
                )
                vieja.execute("INSERT INTO clientes (nombre, codigo_cliente) VALUES ('Ana', 'A1')")
                vieja.execute("CREATE TABLE consumos (id INTEGER PRIMARY KEY, placa TEXT NOT NULL, fecha_factura TEXT)")
                vieja.execute("INSERT INTO consumos (placa, fecha_factura) VALUES ('DEM001', '08/12/2024')")
                vieja.commit()
                vieja.close()

                db = DBManager()
                controller = Controller(db)
                controller.registrar_cliente_fiel("DEM001")
                nombres = controller.obtener_lista_clientes()
                fecha = db.obtener_datos("SELECT fecha_factura FROM consumos")[0][0]
                db.cerrar_conexion()
            finally:
                os.chdir(inicio)
        self.assertEqual(nombres, ["Ana", "DEM001"])
        self.assertEqual(fecha, "2024-12-08")


if __name__ == "__main__":
    unittest.main()
