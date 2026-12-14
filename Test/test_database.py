import os
import sqlite3
import tempfile
import unittest

from app.Database.db_manager import DBManager
from app.logic.controller import Controller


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

    def registrar(self, cliente_id, total=100.0):
        self.controller.registrar_consumo(
            (cliente_id, "DEM001", "2026-11-02", total, 0, 0, 0, total, None)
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
        for _ in range(6):
            self.registrar(cliente_id)
        totales = [f[0] for f in self.db.obtener_datos("SELECT total_factura FROM consumos ORDER BY id")]
        self.assertEqual(totales, [100.0] * 5 + [90.0])

    def test_eliminar_cliente_conserva_sus_consumos(self):
        cliente_id = self.controller.registrar_cliente_fiel("DEM001")
        self.registrar(cliente_id)
        self.controller.eliminar_cliente(cliente_id)
        informe = self.controller.obtener_informe("2026-11-01", "2026-11-30")
        self.assertEqual(informe[0][2], "Sin Cliente")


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
                vieja.commit()
                vieja.close()

                db = DBManager()
                controller = Controller(db)
                controller.registrar_cliente_fiel("DEM001")
                nombres = controller.obtener_lista_clientes()
                db.cerrar_conexion()
            finally:
                os.chdir(inicio)
        self.assertEqual(nombres, ["Ana", "DEM001"])


if __name__ == "__main__":
    unittest.main()
