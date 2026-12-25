from PyQt5.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from app.idiomas import t
from app.ui.canal_dialogs import CanalDialog
from app.ui.components import Tabla, boton, confirmar, pesos, rotulo


class GestionCanales(QWidget):
    """Los canales que traen clientes y la comisión que han ganado."""

    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.tabla = Tabla([("Canal", None), ("Tipo", None), ("Cuenta bancaria", None), ("Facturas", int), ("Comisión", pesos)])
        self.btn_editar = boton(t("Editar"), self.editar_canal)
        self.btn_eliminar = boton(t("Eliminar"), self.eliminar_canal)
        self.resumen = rotulo("", "nota")

        arriba = QHBoxLayout()
        arriba.addWidget(rotulo(t("Canales"), "titulo"), 1)
        arriba.addWidget(boton(t("Agregar canal"), self.agregar_canal, "principal"))
        pie = QHBoxLayout()
        pie.addWidget(self.resumen, 1)
        pie.addWidget(self.btn_editar)
        pie.addWidget(self.btn_eliminar)
        pagina = QVBoxLayout(self)
        pagina.setContentsMargins(32, 26, 32, 26)
        pagina.setSpacing(16)
        pagina.addLayout(arriba)
        pagina.addWidget(self.tabla, 1)
        pagina.addLayout(pie)

        self.tabla.itemSelectionChanged.connect(self._activar_botones)
        self.tabla.itemDoubleClicked.connect(lambda _: self.editar_canal())
        self.actualizar()

    def _activar_botones(self):
        for pieza in (self.btn_editar, self.btn_eliminar):
            pieza.setEnabled(self.tabla.elegida() is not None)

    def actualizar(self):
        """Vuelve a leer los canales."""
        canales = self.controller.resumen_canales()
        self.tabla.llenar(canales)
        self.resumen.setText(t("Cada canal gana el 10 % de las facturas que trae.") if canales else t("Un canal es quien te recomienda, como un parqueadero vecino. Agrega el primero."))
        self._activar_botones()

    def agregar_canal(self):
        """Abre un formulario para agregar un nuevo canal."""
        dialogo = CanalDialog(self)
        if dialogo.exec_():
            self.controller.agregar_canal(dialogo.obtener_datos())
            self.actualizar()

    def editar_canal(self):
        """Edita el canal elegido."""
        canal_id, fila = self.tabla.elegida(), self.tabla.currentRow()
        dialogo = CanalDialog(self, [self.tabla.item(fila, columna).text() for columna in (0, 1, 2)])
        if dialogo.exec_():
            self.controller.editar_canal(canal_id, dialogo.obtener_datos())
            self.actualizar()

    def eliminar_canal(self):
        """Elimina el canal elegido."""
        nombre = self.tabla.item(self.tabla.currentRow(), 0).text()
        if confirmar(self, t("¿Eliminar {nombre}?", nombre=nombre), t("Las facturas que trajo se conservan, pero ya no suman comisión."), t("Eliminar")):
            self.controller.eliminar_canal(self.tabla.elegida())
            self.actualizar()
