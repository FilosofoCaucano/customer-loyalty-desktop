from PyQt5.QtWidgets import QDialog, QHBoxLayout, QLineEdit, QVBoxLayout

from app.idiomas import t
from app.ui.components import boton, rotulo


class Formulario(QDialog):
    """Un formulario corto. Los campos son (nombre, si es obligatorio, ayuda)."""

    titulo, campos = "", ()

    def __init__(self, ventana=None, datos=None):
        super().__init__(ventana)
        self.setWindowTitle(t(f"{'Editar' if datos else 'Agregar'} {self.titulo}"))
        self.setMinimumWidth(400)
        self.entradas = []
        pagina = QVBoxLayout(self)
        pagina.setContentsMargins(24, 22, 24, 20)
        for numero, (nombre, _, ayuda) in enumerate(self.campos):
            entrada = QLineEdit(datos[numero] if datos else "", placeholderText=t(ayuda) if ayuda else "")
            pagina.addWidget(rotulo(t(nombre)))
            pagina.addWidget(entrada)
            pagina.addSpacing(8)
            self.entradas.append(entrada)
        self.falta = rotulo("", "error")
        self.falta.hide()
        pagina.addWidget(self.falta)
        botones = QHBoxLayout()
        botones.addStretch()
        cancelar = boton(t("Cancelar"), self.reject)
        cancelar.setAutoDefault(False)
        guardar = boton(t("Guardar"), self.guardar, "principal")
        guardar.setDefault(True)
        botones.addWidget(cancelar)
        botones.addWidget(guardar)
        pagina.addLayout(botones)

    def guardar(self):
        for (nombre, obligatorio, _), entrada in zip(self.campos, self.entradas):
            if obligatorio and not entrada.text().strip():
                self.falta.setText(t("Falta: {campo}.", campo=t(nombre).lower()))
                self.falta.show()
                entrada.setFocus()
                return
        self.accept()

    def obtener_datos(self):
        """Devuelve los datos ingresados en el formulario."""
        return tuple(entrada.text().strip() for entrada in self.entradas)


class CanalDialog(Formulario):
    titulo = "canal"
    campos = (("Nombre", True, "Parqueadero Central"), ("Tipo", False, "Parqueadero, lavadero…"), ("Cuenta bancaria", False, "Para pagarle la comisión"))


class ClienteDialog(Formulario):
    titulo = "cliente"
    campos = (("Nombre", True, ""), ("Código", False, "Vacío para asignar uno"))
