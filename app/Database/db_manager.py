import sqlite3


class DBManager:
    """La base de datos SQLite: abre el archivo y mantiene sus tablas al día."""

    def __init__(self, ruta="app_database.db"):
        self.conexion = sqlite3.connect(ruta)
        self.cursor = self.conexion.cursor()
        self.crear_tablas()

    def crear_tablas(self):
        """Crea las tablas que falten y actualiza las de versiones anteriores."""
        self.cursor.executescript("""
            CREATE TABLE IF NOT EXISTS canales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                tipo TEXT NOT NULL,
                cuenta_bancaria TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                codigo_cliente TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS consumos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER,
                placa TEXT NOT NULL,
                fecha_factura TEXT,
                servicio TEXT DEFAULT NULL,
                servicio_propios REAL,
                producto REAL,
                repuesto REAL,
                serv_terceros REAL,
                total_factura REAL,
                canal_id INTEGER,
                FOREIGN KEY (cliente_id) REFERENCES clientes(id),
                FOREIGN KEY (canal_id) REFERENCES canales(id)
            );
        """)
        self.agregar_columnas("consumos", {
            "cliente_id": "INTEGER",
            "fecha_factura": "TEXT",
            "servicio_propios": "REAL",
            "servicio": "TEXT",
            "producto": "REAL",
            "repuesto": "REAL",
            "serv_terceros": "REAL",
            "total_factura": "REAL",
            "canal_id": "INTEGER",
        })
        self.agregar_columnas("clientes", {
            "canal_id": "INTEGER",
            "es_fiel": "INTEGER DEFAULT 0",
        })
        # La primera versión guardaba 08/12/2024, que no se puede filtrar por rango.
        self.cursor.execute("""
            UPDATE consumos
            SET fecha_factura = substr(fecha_factura, 7) || '-' || substr(fecha_factura, 4, 2) || '-' || substr(fecha_factura, 1, 2)
            WHERE fecha_factura LIKE '__/__/____'
        """)
        self.conexion.commit()

    def agregar_columnas(self, tabla, columnas):
        """Agrega a la tabla las columnas que falten."""
        for columna, tipo in columnas.items():
            try:
                self.cursor.execute(f"ALTER TABLE {tabla} ADD COLUMN {columna} {tipo}")
            except sqlite3.OperationalError:
                pass  # La columna ya existe

    def obtener_ultimo_id(self):
        """Devuelve el ID de la última fila insertada."""
        return self.cursor.lastrowid

    def obtener_datos(self, query, parametros=()):
        """Ejecuta una consulta SELECT y devuelve los resultados."""
        return self.cursor.execute(query, parametros).fetchall()

    def ejecutar_consulta(self, query, datos):
        """Ejecuta consultas INSERT, UPDATE o DELETE."""
        self.cursor.execute(query, datos)
        self.conexion.commit()

    def cerrar_conexion(self):
        """Cierra la conexión con la base de datos."""
        self.conexion.close()
