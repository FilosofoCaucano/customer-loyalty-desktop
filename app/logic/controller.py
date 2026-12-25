"""Las reglas del negocio. No sabe nada de las ventanas."""
import random

VISITAS_POR_TARJETA = 5  # Con la tarjeta llena, las siguientes facturas tienen descuento.
DESCUENTO = 0.10
COMISION = 0.10  # Lo que gana un canal por cada factura que trajo.


class Controller:
    def __init__(self, db_manager):
        self.db_manager = db_manager

    # Consumos

    def calcular_factura(self, subtotal, visitas):
        """Devuelve (descuento, total) según las visitas anteriores del cliente."""
        descuento = subtotal * DESCUENTO if visitas >= VISITAS_POR_TARJETA else 0.0
        return descuento, subtotal - descuento

    def registrar_consumo(self, datos):
        """
        Guarda una factura, con el descuento del cliente si le corresponde, y devuelve su total.
        Datos: (cliente_id, placa, fecha_factura, servicio_propios, producto, repuesto, serv_terceros, total_factura, canal_id)
        """
        _, total = self.calcular_factura(datos[-2], self.contar_visitas_cliente(datos[0]))
        query = """
            INSERT INTO consumos (cliente_id, placa, fecha_factura,
                                  servicio_propios, producto, repuesto,
                                  serv_terceros, total_factura, canal_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        self.db_manager.ejecutar_consulta(query, datos[:-2] + (total, datos[-1]))
        return total

    def eliminar_consumo(self, consumo_id):
        """Elimina una factura mal registrada."""
        self.db_manager.ejecutar_consulta("DELETE FROM consumos WHERE id = ?", (consumo_id,))

    def contar_consumos(self):
        return self.db_manager.obtener_datos("SELECT COUNT(*) FROM consumos")[0][0]

    def obtener_informe(self, fecha_inicio, fecha_fin):
        """Las facturas entre dos fechas, con su cliente, su canal y la comisión del canal."""
        query = f"""
            SELECT
                c.id, c.placa, COALESCE(cl.nombre, 'Sin Cliente') AS cliente,
                COALESCE(cn.nombre, 'Sin Canal') AS canal,
                c.servicio_propios, c.producto, c.repuesto, c.serv_terceros,
                c.total_factura,
                CASE WHEN cn.id IS NULL THEN 0 ELSE c.total_factura * {COMISION} END AS comision,
                c.fecha_factura
            FROM consumos AS c
            LEFT JOIN clientes AS cl ON c.cliente_id = cl.id
            LEFT JOIN canales AS cn ON c.canal_id = cn.id
            WHERE c.fecha_factura BETWEEN ? AND ?
            ORDER BY c.fecha_factura DESC, c.id DESC
        """
        return self.db_manager.obtener_datos(query, (fecha_inicio, fecha_fin))

    # Clientes

    def obtener_clientes(self):
        """Todos los clientes: (id, nombre, codigo_cliente)."""
        return self.db_manager.obtener_datos("SELECT id, nombre, codigo_cliente FROM clientes ORDER BY nombre, id")

    def resumen_clientes(self):
        """Los clientes con sus cifras: (id, nombre, código, visitas, última visita, total)."""
        return self.db_manager.obtener_datos("""
            SELECT cl.id, cl.nombre, cl.codigo_cliente, COUNT(c.id), MAX(c.fecha_factura), COALESCE(SUM(c.total_factura), 0)
            FROM clientes AS cl
            LEFT JOIN consumos AS c ON c.cliente_id = cl.id
            GROUP BY cl.id
            ORDER BY MAX(c.fecha_factura) DESC, cl.nombre
        """)

    def obtener_lista_clientes(self):
        """Devuelve una lista de nombres de clientes."""
        return [nombre for _, nombre, _ in sorted(self.obtener_clientes())]

    def obtener_id_cliente(self, nombre):
        """Obtiene el ID de un cliente por su nombre."""
        resultado = self.db_manager.obtener_datos("SELECT id FROM clientes WHERE nombre = ?", (nombre,))
        return resultado[0][0] if resultado else None

    def cliente_de_placa(self, placa):
        """El cliente que vino la última vez con esa placa, o el que se registró con ella. None si es nueva."""
        resultado = self.db_manager.obtener_datos("""
            SELECT cl.id FROM consumos AS c JOIN clientes AS cl ON c.cliente_id = cl.id
            WHERE c.placa = ? ORDER BY c.id DESC LIMIT 1
        """, (placa,))
        return resultado[0][0] if resultado else self.obtener_id_cliente(placa)

    def contar_visitas_cliente(self, cliente_id):
        """Cuenta las facturas de un cliente."""
        return self.db_manager.obtener_datos("SELECT COUNT(*) FROM consumos WHERE cliente_id = ?", (cliente_id,))[0][0]

    def registrar_cliente_fiel(self, placa, canal_id=None):
        """Crea un cliente con el nombre de su placa, si no existe, y devuelve su ID."""
        cliente_id = self.obtener_id_cliente(placa)
        if cliente_id:
            return cliente_id
        query = "INSERT INTO clientes (nombre, codigo_cliente, canal_id, es_fiel) VALUES (?, ?, ?, TRUE)"
        self.db_manager.ejecutar_consulta(query, (placa, self.generar_codigo(), canal_id))
        return self.db_manager.obtener_ultimo_id()

    def generar_codigo(self):
        """Genera un código B#### que no tenga ningún otro cliente."""
        usados = {codigo for _, _, codigo in self.obtener_clientes()}
        libres = [f"B{n}" for n in range(1000, 10000) if f"B{n}" not in usados]
        return random.choice(libres) if libres else f"B{len(usados) + 10000}"

    def agregar_cliente(self, datos):
        """Agrega un cliente. Datos: (nombre, codigo_cliente). Sin código, se le asigna uno."""
        nombre, codigo = datos
        query = "INSERT INTO clientes (nombre, codigo_cliente) VALUES (?, ?)"
        self.db_manager.ejecutar_consulta(query, (nombre, codigo or self.generar_codigo()))

    def editar_cliente(self, cliente_id, datos):
        """Actualiza un cliente. Datos: (nombre, codigo_cliente)"""
        query = "UPDATE clientes SET nombre = ?, codigo_cliente = ? WHERE id = ?"
        self.db_manager.ejecutar_consulta(query, (*datos, cliente_id))

    def eliminar_cliente(self, cliente_id):
        """Elimina un cliente. Sus consumos se conservan y salen como 'Sin Cliente'."""
        self.db_manager.ejecutar_consulta("DELETE FROM clientes WHERE id = ?", (cliente_id,))

    # Canales

    def obtener_canales(self):
        """Todos los canales: (id, nombre, tipo, cuenta_bancaria)."""
        return self.db_manager.obtener_datos("SELECT id, nombre, tipo, cuenta_bancaria FROM canales ORDER BY nombre, id")

    def resumen_canales(self, fecha_inicio="0000-00-00", fecha_fin="9999-99-99"):
        """Los canales con sus cifras: (id, nombre, tipo, cuenta, facturas, comisión), del que más trajo al que menos."""
        return self.db_manager.obtener_datos(f"""
            SELECT cn.id, cn.nombre, cn.tipo, cn.cuenta_bancaria, COUNT(c.id), COALESCE(SUM(c.total_factura), 0) * {COMISION}
            FROM canales AS cn
            LEFT JOIN consumos AS c ON c.canal_id = cn.id AND c.fecha_factura BETWEEN ? AND ?
            GROUP BY cn.id
            ORDER BY SUM(c.total_factura) DESC, cn.nombre
        """, (fecha_inicio, fecha_fin))

    def obtener_id_canal(self, nombre):
        """Obtiene el ID de un canal por su nombre."""
        resultado = self.db_manager.obtener_datos("SELECT id FROM canales WHERE nombre = ?", (nombre,))
        return resultado[0][0] if resultado else None

    def agregar_canal(self, datos):
        """Agrega un canal. Datos: (nombre, tipo, cuenta_bancaria)"""
        query = "INSERT INTO canales (nombre, tipo, cuenta_bancaria) VALUES (?, ?, ?)"
        self.db_manager.ejecutar_consulta(query, datos)

    def editar_canal(self, canal_id, datos):
        """Actualiza un canal. Datos: (nombre, tipo, cuenta_bancaria)"""
        query = "UPDATE canales SET nombre = ?, tipo = ?, cuenta_bancaria = ? WHERE id = ?"
        self.db_manager.ejecutar_consulta(query, (*datos, canal_id))

    def eliminar_canal(self, canal_id):
        """Elimina un canal. Sus consumos se conservan y salen como 'Sin Canal'."""
        self.db_manager.ejecutar_consulta("DELETE FROM canales WHERE id = ?", (canal_id,))
