"""Datos inventados para probar la aplicación sin escribir nada en la base de datos real."""
import random
from datetime import date, timedelta

from app.Database.db_manager import DBManager
from app.logic.controller import Controller

CLIENTES = [
    "Marta Rojas", "Luis Cañón", "Fletes La Loma", "Elena Vidal", "Hernán Paz", "Rosa Imbachí", "Diego Solarte",
    "Panadería Trigal", "Nubia Castro", "Iván Muñoz", "Colegio Los Pinos", "Adriana Mera", "Jorge Quintero", "Olga Benavides",
]
CANALES = [
    ("Parqueadero Central", "Parqueadero", "000-000-001"),
    ("Lavadero Norte", "Lavadero", "000-000-002"),
    ("Estación La Ceiba", "Estación de servicio", "000-000-003"),
]


def crear_demo(hoy=None):
    """Una base de datos en memoria con tres meses de facturas inventadas."""
    hoy = hoy or date.today()
    azar = random.Random(7)
    controller = Controller(DBManager(":memory:"))
    for canal in CANALES:
        controller.agregar_canal(canal)
    canales = [fila[0] for fila in controller.obtener_canales()]
    autos = []
    for numero, nombre in enumerate(CLIENTES, start=1):
        controller.agregar_cliente((nombre, f"B{2000 + numero * 37}"))
        canal = [None, canales[0], None, canales[1], canales[2]][numero % 5]  # Muchos llegan por su cuenta.
        autos.append((controller.obtener_id_cliente(nombre), f"DEM{numero:03}", canal, 1 + numero * 5 % 7))

    dias = sorted(azar.randint(0, 90) for _ in range(70))
    for dia in reversed(dias):
        cliente, placa, canal, _ = azar.choices(autos, weights=[auto[3] for auto in autos])[0]
        montos = [azar.choice(opciones) * 1000 for opciones in (
            (30, 45, 60, 80, 120), (0, 0, 25, 40, 95), (0, 0, 60, 110, 180), (0, 0, 0, 35, 90),
        )]
        fecha = (hoy - timedelta(days=dia)).isoformat()
        controller.registrar_consumo((cliente, placa, fecha, *montos, sum(montos), canal))
    return controller
