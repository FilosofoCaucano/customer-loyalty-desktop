from PyQt5.QtWidgets import QHBoxLayout, QLineEdit, QVBoxLayout, QWidget

from app.idiomas import t
from app.ui.canal_dialogs import ClienteDialog
from app.ui.components import Sellos, Tabla, boton, confirmar, fecha_corta, pesos, rotulo


class GestionClientes(QWidget):
    """Los clientes, con su tarjeta y lo que han gastado."""

    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.buscar = QLineEdit(placeholderText=t("Buscar por nombre o código"))
        self.buscar.setClearButtonEnabled(True)
        self.tabla = Tabla([
            ("Cliente", None), ("Código", None), ("Tarjeta", str), ("Visitas", int), ("Última visita", fecha_corta), ("Total", pesos),
        ])
        self.tabla.setItemDelegateForColumn(2, Sellos(self.tabla))
        self.btn_editar = boton(t("Editar"), self.editar_cliente)
        self.btn_eliminar = boton(t("Eliminar"), self.eliminar_cliente)

        arriba = QHBoxLayout()
        arriba.addWidget(rotulo(t("Clientes"), "titulo"), 1)
        arriba.addWidget(boton(t("Agregar cliente"), self.agregar_cliente, "principal"))
        pie = QHBoxLayout()
        self.resumen = rotulo("", "nota")
        pie.addWidget(self.resumen, 1)
        pie.addWidget(self.btn_editar)
        pie.addWidget(self.btn_eliminar)
        pagina = QVBoxLayout(self)
        pagina.setContentsMargins(32, 26, 32, 26)
        pagina.setSpacing(16)
        pagina.addLayout(arriba)
        pagina.addWidget(self.buscar)
        pagina.addWidget(self.tabla, 1)
        pagina.addLayout(pie)

        self.buscar.textChanged.connect(self.actualizar)
        self.tabla.itemSelectionChanged.connect(self._activar_botones)
        self.tabla.itemDoubleClicked.connect(lambda _: self.editar_cliente())
        self.actualizar()

    def _activar_botones(self):
        for pieza in (self.btn_editar, self.btn_eliminar):
            pieza.setEnabled(self.tabla.elegida() is not None)

    def actualizar(self):
        """Vuelve a leer los clientes que coinciden con la búsqueda."""
        buscado = self.buscar.text().strip().lower()
        clientes = [
            (identificador, nombre, codigo, visitas, visitas, ultima, total)
            for identificador, nombre, codigo, visitas, ultima, total in self.controller.resumen_clientes()
            if buscado in f"{nombre} {codigo}".lower()
        ]
        self.tabla.llenar(clientes)
        if clientes:
            self.resumen.setText(t("1 cliente") if len(clientes) == 1 else t("{n} clientes", n=len(clientes)))
        else:
            self.resumen.setText(t("Ningún cliente coincide.") if buscado else t("Aún no hay clientes. Se crean solos al registrar una placa nueva."))
        self._activar_botones()

    def agregar_cliente(self):
        """Abre un formulario para agregar un nuevo cliente."""
        dialogo = ClienteDialog(self)
        if dialogo.exec_():
            self.controller.agregar_cliente(dialogo.obtener_datos())
            self.actualizar()

    def editar_cliente(self):
        """Edita el cliente elegido."""
        cliente_id, fila = self.tabla.elegida(), self.tabla.currentRow()
        dialogo = ClienteDialog(self, [self.tabla.item(fila, columna).text() for columna in (0, 1)])
        if dialogo.exec_():
            self.controller.editar_cliente(cliente_id, dialogo.obtener_datos())
            self.actualizar()

    def eliminar_cliente(self):
        """Elimina el cliente elegido."""
        nombre = self.tabla.item(self.tabla.currentRow(), 0).text()
        if confirmar(self, t("¿Eliminar a {nombre}?", nombre=nombre), t("Sus facturas se conservan, pero pierde su tarjeta."), t("Eliminar")):
            self.controller.eliminar_cliente(self.tabla.elegida())
            self.actualizar()
