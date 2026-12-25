"""Los informes en Excel."""
from datetime import date

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from app.idiomas import t

PESOS = '"$" #,##0'
FECHA = "dd/mm/yyyy"
ENCABEZADO = PatternFill("solid", start_color="1747D6")


def guardar_informe(ruta, controller, fecha_inicio, fecha_fin):
    """Guarda las facturas entre dos fechas, los clientes y las comisiones, cada cosa en su hoja."""
    consumos = [
        (_fecha(fecha), placa, _alguien(cliente), _alguien(canal), *montos)
        for _, placa, cliente, canal, *montos, fecha in controller.obtener_informe(fecha_inicio, fecha_fin)
    ]
    clientes = [
        (nombre, codigo, visitas, _fecha(ultima), total)
        for _, nombre, codigo, visitas, ultima, total in controller.resumen_clientes()
    ]
    canales = [fila[1:] for fila in controller.resumen_canales(fecha_inicio, fecha_fin)]

    libro = Workbook()
    libro.remove(libro.active)
    _hoja(libro, "Consumos", consumos, [
        ("Fecha", FECHA), ("Placa", None), ("Cliente", None), ("Canal", None), ("Servicio propio", PESOS),
        ("Productos", PESOS), ("Repuestos", PESOS), ("Terceros", PESOS), ("Total", PESOS), ("Comisión", PESOS),
    ], sumar=range(5, 11))
    _hoja(libro, "Comisiones", canales, [
        ("Canal", None), ("Tipo", None), ("Cuenta bancaria", None), ("Facturas", "0"), ("Comisión", PESOS),
    ], sumar=(4, 5))
    _hoja(libro, "Clientes", clientes, [
        ("Cliente", None), ("Código", None), ("Visitas", "0"), ("Última visita", FECHA), ("Total", PESOS),
    ], sumar=(3, 5))
    libro.save(ruta)


def _fecha(texto):
    return date.fromisoformat(texto) if texto else None


def _alguien(nombre):
    """Lo que sale cuando la factura no tiene cliente o canal también se traduce."""
    return t(nombre) if nombre in ("Sin Cliente", "Sin Canal") else nombre


def _hoja(libro, nombre, filas, columnas, sumar):
    hoja = libro.create_sheet(t(nombre))
    columnas = [(t(titulo), formato) for titulo, formato in columnas]
    hoja.append([titulo for titulo, _ in columnas])
    for fila in filas:
        hoja.append(fila)
    ultima = len(filas) + 1
    for numero, (titulo, formato) in enumerate(columnas, start=1):
        letra = get_column_letter(numero)
        encabezado = hoja.cell(1, numero)
        encabezado.font = Font(bold=True, color="FFFFFF")
        encabezado.fill = ENCABEZADO
        encabezado.alignment = Alignment(horizontal="right" if formato else "left")
        ancho = max([len(titulo)] + [len(str(fila[numero - 1] or "")) for fila in filas])
        hoja.column_dimensions[letra].width = min(ancho + 5, 40)
        if formato:
            for (celda,) in hoja.iter_rows(min_row=2, max_row=ultima + 1, min_col=numero, max_col=numero):
                celda.number_format = formato
        if filas and numero in sumar:
            total = hoja.cell(ultima + 1, numero, f"=SUM({letra}2:{letra}{ultima})")
            total.font = Font(bold=True)
    hoja.freeze_panes = "A2"
    hoja.auto_filter.ref = f"A1:{get_column_letter(len(columnas))}{ultima}"
