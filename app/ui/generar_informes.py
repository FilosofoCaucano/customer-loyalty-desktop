from PyQt5.QtWidgets import QFileDialog, QGridLayout, QHBoxLayout, QVBoxLayout, QWidget

from app.idiomas import t
from app.logic.reports import guardar_informe
from app.ui.components import Barras, Rango, boton, pesos, rotulo


class GenerarInformes(QWidget):
    """Las cifras de un periodo y su informe en Excel."""

    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.rango = Rango()
        self.cifras = {nombre: rotulo("", "cifra") for nombre in ("Vendido", "Facturas", "Descuentos", "Comisiones")}
        self.barras = Barras()
        self.sin_comisiones = rotulo(t("Ninguna factura de estas fechas llegó por un canal."), "nota")
        self.btn_guardar = boton(t("Guardar en Excel"), self.generar_informe, "principal")
        self.aviso = rotulo("", "aviso")
        self.aviso.setWordWrap(True)
        self.aviso.hide()

        cifras = QGridLayout()
        cifras.setVerticalSpacing(0)
        for columna, (nombre, campo) in enumerate(self.cifras.items()):
            cifras.addWidget(rotulo(t(nombre)), 0, columna)
            cifras.addWidget(campo, 1, columna)
            cifras.setColumnStretch(columna, 1)
        pie = QHBoxLayout()
        pie.addWidget(rotulo(t("El archivo lleva tres hojas: consumos, comisiones y clientes."), "nota"), 1)
        pie.addWidget(self.btn_guardar)
        pagina = QVBoxLayout(self)
        pagina.setContentsMargins(32, 26, 32, 26)
        pagina.setSpacing(16)
        pagina.addWidget(rotulo(t("Informes"), "titulo"))
        pagina.addWidget(self.rango)
        pagina.addSpacing(8)
        pagina.addLayout(cifras)
        pagina.addSpacing(14)
        pagina.addWidget(rotulo(t("Comisión de cada canal"), "subtitulo"))
        pagina.addWidget(self.barras)
        pagina.addWidget(self.sin_comisiones)
        pagina.addStretch()
        pagina.addWidget(self.aviso)
        pagina.addLayout(pie)

        self.rango.cambio.connect(self.actualizar)
        self.actualizar()

    def actualizar(self):
        """Vuelve a calcular las cifras del rango elegido."""
        fechas = self.rango.fechas()
        facturas = self.controller.obtener_informe(*fechas)
        vendido = sum(factura[8] for factura in facturas)
        antes = sum(monto or 0 for factura in facturas for monto in factura[4:8])
        canales = [canal for canal in self.controller.resumen_canales(*fechas) if canal[5]]
        for nombre, texto in (
            ("Vendido", pesos(vendido)), ("Facturas", str(len(facturas))),
            ("Descuentos", pesos(antes - vendido)), ("Comisiones", pesos(sum(canal[5] for canal in canales))),
        ):
            self.cifras[nombre].setText(texto)
        self.barras.mostrar([(canal[1], canal[5], pesos(canal[5])) for canal in canales])
        self.barras.setVisible(bool(canales))
        self.sin_comisiones.setVisible(not canales)
        self.btn_guardar.setEnabled(bool(facturas))
        self.aviso.hide()

    def generar_informe(self):
        """Guarda el informe donde se elija."""
        desde, hasta = self.rango.fechas()
        ruta, _ = QFileDialog.getSaveFileName(self, t("Guardar informe"), t("informe_{desde}_{hasta}.xlsx", desde=desde, hasta=hasta), "Excel (*.xlsx)")
        if not ruta:
            return
        if not ruta.endswith(".xlsx"):
            ruta += ".xlsx"
        try:
            guardar_informe(ruta, self.controller, desde, hasta)
        except PermissionError:
            self.aviso.setText(t("No se pudo guardar: ese archivo está abierto en Excel. Ciérralo y prueba otra vez."))
        else:
            self.aviso.setText(t("Informe guardado en {ruta}", ruta=ruta))
        self.aviso.show()
