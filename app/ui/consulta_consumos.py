from PyQt5.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from app.idiomas import t
from app.ui.components import Rango, Tabla, boton, confirmar, fecha_corta, pesos, rotulo


class ConsultaConsumos(QWidget):
    """Las facturas entre dos fechas."""

    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.rango = Rango()
        self.tabla = Tabla([
            ("Fecha", fecha_corta), ("Placa", None), ("Cliente", None), ("Canal", None), ("Propio", pesos),
            ("Productos", pesos), ("Repuestos", pesos), ("Terceros", pesos), ("Total", pesos),
        ], ancha=2)
        self.resumen = rotulo("", "subtitulo")
        self.btn_eliminar = boton(t("Eliminar factura"), self.eliminar_consumo)

        pie = QHBoxLayout()
        pie.addWidget(self.resumen, 1)
        pie.addWidget(self.btn_eliminar)
        pagina = QVBoxLayout(self)
        pagina.setContentsMargins(32, 26, 32, 26)
        pagina.setSpacing(16)
        pagina.addWidget(rotulo(t("Consumos"), "titulo"))
        pagina.addWidget(self.rango)
        pagina.addWidget(self.tabla, 1)
        pagina.addLayout(pie)

        self.rango.cambio.connect(self.actualizar)
        self.tabla.itemSelectionChanged.connect(lambda: self.btn_eliminar.setEnabled(self.tabla.elegida() is not None))
        self.actualizar()

    def actualizar(self):
        """Vuelve a leer las facturas del rango elegido."""
        facturas = self.controller.obtener_informe(*self.rango.fechas())
        self.tabla.llenar([
            (identificador, fecha, placa, t(cliente) if cliente == "Sin Cliente" else cliente, "—" if canal == "Sin Canal" else canal, *montos, total)
            for identificador, placa, cliente, canal, *montos, total, _, fecha in facturas
        ])
        if facturas:
            cuantas = t("1 factura") if len(facturas) == 1 else t("{n} facturas", n=len(facturas))
            self.resumen.setText(f"{cuantas} · {pesos(sum(factura[8] for factura in facturas))}")
        else:
            self.resumen.setText(t("No hay facturas en esas fechas."))
        self.btn_eliminar.setEnabled(False)

    def eliminar_consumo(self):
        """Elimina la factura elegida."""
        fila = self.tabla.currentRow()
        fecha, placa, total = (self.tabla.item(fila, columna).text() for columna in (0, 1, 8))
        if confirmar(self, t("¿Eliminar la factura de {placa}?", placa=placa), t("Es del {fecha}, por {total}. El cliente pierde ese sello.", fecha=fecha, total=total), t("Eliminar")):
            self.controller.eliminar_consumo(self.tabla.elegida())
            self.actualizar()
