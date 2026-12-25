from PyQt5.QtCore import QDate, Qt, pyqtSignal
from PyQt5.QtWidgets import QComboBox, QDateEdit, QGridLayout, QHBoxLayout, QLineEdit, QVBoxLayout, QWidget

from app.idiomas import t
from app.ui.components import CampoDinero, Tarjeta, boton, pesos, rotulo


class RegistroConsumos(QWidget):
    """El mostrador: se escribe la placa, aparece su tarjeta y se guarda la factura."""

    guardado = pyqtSignal()

    def __init__(self, controller):
        super().__init__()
        self.controller = controller

        self.placa_input = QLineEdit(objectName="placa")
        self.placa_input.setMaxLength(8)
        self.fecha_input = QDateEdit(QDate.currentDate(), objectName="fecha")
        self.fecha_input.setCalendarPopup(True)
        self.fecha_input.setDisplayFormat("d MMM yyyy")
        self.cliente_input = QComboBox()
        self.canal_input = QComboBox()
        self.montos = {nombre: CampoDinero() for nombre in ("Servicio propio", "Productos", "Repuestos", "Servicio de terceros")}
        self.aviso = rotulo("")
        self.aviso.hide()

        formulario = QGridLayout()
        formulario.setHorizontalSpacing(18)
        formulario.setVerticalSpacing(6)
        for columna, (texto, campo) in enumerate((("Placa", self.placa_input), ("Fecha de la factura", self.fecha_input))):
            formulario.addWidget(rotulo(t(texto)), 0, columna)
            formulario.addWidget(campo, 1, columna)
        for columna, (texto, campo) in enumerate((("Cliente", self.cliente_input), ("Canal que lo trajo", self.canal_input))):
            formulario.addWidget(rotulo(t(texto)), 3, columna)
            formulario.addWidget(campo, 4, columna)
        for numero, (texto, campo) in enumerate(self.montos.items()):
            fila, columna = 6 + numero // 2 * 3, numero % 2
            formulario.addWidget(rotulo(t(texto)), fila, columna)
            formulario.addWidget(campo, fila + 1, columna)
        for fila in (2, 5, 8):
            formulario.setRowMinimumHeight(fila, 12)
        formulario.setColumnStretch(0, 1)
        formulario.setColumnStretch(1, 1)

        self.tarjeta = Tarjeta()
        self.subtotal, self.descuento, self.total = rotulo(""), rotulo(""), rotulo("", "cifra")
        cuenta = QGridLayout()
        cuenta.setVerticalSpacing(4)
        for fila, (texto, campo) in enumerate((("Subtotal", self.subtotal), ("Descuento", self.descuento), ("Total", self.total))):
            cuenta.addWidget(rotulo(t(texto), "subtitulo" if campo is self.total else None), fila, 0)
            cuenta.addWidget(campo, fila, 1, Qt.AlignRight)
        self.btn_guardar = boton(t("Guardar factura"), self.guardar_consumo, "principal")

        derecha = QVBoxLayout()
        derecha.addWidget(self.tarjeta)
        derecha.addSpacing(14)
        derecha.addLayout(cuenta)
        derecha.addSpacing(8)
        derecha.addWidget(self.btn_guardar)
        derecha.addStretch()

        izquierda = QVBoxLayout()
        izquierda.addLayout(formulario)
        izquierda.addSpacing(16)
        izquierda.addWidget(self.aviso)
        izquierda.addStretch()

        columnas = QHBoxLayout()
        columnas.setSpacing(36)
        columnas.addLayout(izquierda, 1)
        columnas.addLayout(derecha)
        pagina = QVBoxLayout(self)
        pagina.setContentsMargins(32, 26, 32, 26)
        pagina.setSpacing(18)
        pagina.addWidget(rotulo(t("Registrar una factura"), "titulo"))
        pagina.addLayout(columnas)

        self.placa_input.textEdited.connect(self._escribir_placa)
        self.cliente_input.currentIndexChanged.connect(self._mostrar_cuenta)
        for campo in self.montos.values():
            campo.textChanged.connect(self._mostrar_cuenta)
            campo.returnPressed.connect(self.guardar_consumo)
        self.actualizar()

    def actualizar(self):
        """Vuelve a leer los clientes y los canales, sin borrar lo que se está escribiendo."""
        for lista, primero, filas in (
            (self.cliente_input, t("El dueño de la placa"), self.controller.obtener_clientes()),
            (self.canal_input, t("Ninguno, llegó solo"), self.controller.obtener_canales()),
        ):
            elegido = lista.currentData()
            lista.blockSignals(True)
            lista.clear()
            lista.addItem(primero, None)
            for identificador, nombre, *_ in filas:
                lista.addItem(nombre, identificador)
            lista.setCurrentIndex(max(0, lista.findData(elegido)))
            lista.blockSignals(False)
        self._mostrar_cuenta()

    def _escribir_placa(self, texto):
        limpia = "".join(c for c in texto.upper() if c.isalnum())
        if limpia != texto:
            self.placa_input.setText(limpia)
        self.aviso.hide()
        self._mostrar_cuenta()

    def _cliente(self):
        """El cliente elegido en la lista o, si no hay, el de la placa. None si es nuevo."""
        return self.cliente_input.currentData() or self.controller.cliente_de_placa(self.placa_input.text())

    def _mostrar_cuenta(self):
        placa, cliente_id = self.placa_input.text(), self._cliente()
        visitas = self.controller.contar_visitas_cliente(cliente_id) if cliente_id else 0
        nombre, codigo = next(((n, c) for i, n, c in self.controller.obtener_clientes() if i == cliente_id), (placa, ""))
        self.tarjeta.mostrar(nombre if len(placa) > 2 or cliente_id else None, visitas, codigo)
        subtotal = sum(campo.valor() for campo in self.montos.values())
        descuento, total = self.controller.calcular_factura(subtotal, visitas)
        self.subtotal.setText(pesos(subtotal))
        self.descuento.setText(f"− {pesos(descuento)}" if descuento else pesos(0))
        self.total.setText(pesos(total))

    def _avisar(self, texto, papel):
        self.aviso.setText(texto)
        self.aviso.setProperty("papel", papel)
        self.aviso.style().unpolish(self.aviso)
        self.aviso.style().polish(self.aviso)
        self.aviso.show()

    def guardar_consumo(self):
        """Guarda la factura y deja el formulario listo para la siguiente."""
        placa = self.placa_input.text()
        montos = [campo.valor() for campo in self.montos.values()]
        if not placa:
            self._avisar(t("Falta la placa del vehículo."), "error")
            self.placa_input.setFocus()
            return
        if not sum(montos):
            self._avisar(t("La factura está en cero: escribe al menos un valor."), "error")
            next(iter(self.montos.values())).setFocus()
            return

        cliente_id = self._cliente() or self.controller.registrar_cliente_fiel(placa)
        total = self.controller.registrar_consumo((
            cliente_id, placa, self.fecha_input.date().toString(Qt.ISODate), *montos, sum(montos), self.canal_input.currentData(),
        ))
        guardada = t("Factura de {placa} guardada: {total}, con su 10 % de descuento." if total < sum(montos) else "Factura de {placa} guardada: {total}.", placa=placa, total=pesos(total))
        self._avisar(guardada, "aviso")

        for campo in (self.placa_input, *self.montos.values()):
            campo.clear()
        self.cliente_input.setCurrentIndex(0)
        self.canal_input.setCurrentIndex(0)
        self.actualizar()
        self.placa_input.setFocus()
        self.guardado.emit()
