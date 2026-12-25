from PyQt5.QtWidgets import QButtonGroup, QHBoxLayout, QMainWindow, QStackedWidget, QVBoxLayout, QWidget

from app.logic.demo import crear_demo
from app.ui.components import Barra, boton, rotulo
from app.ui.consulta_consumos import ConsultaConsumos
from app.ui.generar_informes import GenerarInformes
from app.ui.gestion_canales import GestionCanales
from app.ui.gestion_clientes import GestionClientes
from app.ui.registro_consumos import RegistroConsumos

PAGINAS = (
    ("Registrar", RegistroConsumos),
    ("Consumos", ConsultaConsumos),
    ("Clientes", GestionClientes),
    ("Canales", GestionCanales),
    ("Informes", GenerarInformes),
)


class MainWindow(QMainWindow):
    """Una sola ventana: el menú a la izquierda y la página elegida a la derecha."""

    def __init__(self, controller, demo=False):
        super().__init__()
        self.controller = controller
        self.demo = demo
        self.setWindowTitle("Clientes fieles" + (" (datos de ejemplo)" if demo else ""))
        self.resize(1280, 720)
        self.setMinimumSize(1160, 660)

        barra = Barra()
        menu = QVBoxLayout(barra)
        menu.setContentsMargins(0, 24, 0, 14)
        menu.setSpacing(4)
        marca = rotulo('<p style="line-height: 80%">Clientes<br>fieles</p>', "titulo")
        marca.setIndent(0)
        marca.setStyleSheet("color: white; padding: 0 20px 16px 22px;")
        menu.addWidget(marca)
        self.paginas = QStackedWidget()
        self.botones = QButtonGroup(self)
        for numero, (nombre, Pagina) in enumerate(PAGINAS):
            pieza = boton(nombre, lambda numero=numero: self.abrir(numero), "menu")
            pieza.setCheckable(True)
            self.botones.addButton(pieza, numero)
            menu.addWidget(pieza)
            self.paginas.addWidget(Pagina(controller))
        menu.addStretch()
        self.btn_ejemplo = boton("Ver con datos de ejemplo", self.abrir_demo, "ejemplo")
        pie = QHBoxLayout()
        pie.setContentsMargins(14, 0, 14, 0)
        pie.addWidget(self.btn_ejemplo)
        menu.addLayout(pie)

        centro = QWidget()
        fila = QHBoxLayout(centro)
        fila.setContentsMargins(0, 0, 0, 0)
        fila.setSpacing(0)
        fila.addWidget(barra)
        fila.addWidget(self.paginas, 1)
        self.setCentralWidget(centro)
        self.paginas.widget(0).guardado.connect(self._mostrar_ejemplo)
        self._mostrar_ejemplo()
        self.abrir(0)

    def abrir(self, numero):
        """Muestra una página con los datos del momento."""
        self.botones.button(numero).setChecked(True)
        self.paginas.widget(numero).actualizar()
        self.paginas.setCurrentIndex(numero)

    def _mostrar_ejemplo(self):
        """Los datos de ejemplo se ofrecen mientras no haya facturas."""
        self.btn_ejemplo.setVisible(not self.demo and self.controller.contar_consumos() == 0)

    def abrir_demo(self):
        """Abre otra ventana con datos inventados. No toca los datos reales."""
        self.ventana_demo = MainWindow(crear_demo(), demo=True)
        self.ventana_demo.show()
