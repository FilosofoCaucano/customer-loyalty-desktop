"""Las piezas que comparten las páginas."""
from datetime import date

from PyQt5.QtCore import QDate, QPointF, QRectF, Qt, pyqtSignal
from PyQt5.QtGui import QColor, QFontMetrics, QPainter, QPen, QPixmap, QPolygonF
from PyQt5.QtWidgets import (
    QAbstractItemView, QDateEdit, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMessageBox, QPushButton,
    QSizePolicy, QStyledItemDelegate, QTableWidget, QTableWidgetItem, QWidget,
)

from app import idiomas
from app.idiomas import miles, t
from app.logic.controller import VISITAS_POR_TARJETA
from app.ui import styles


def pesos(valor):
    """50000 -> $ 50.000"""
    return f"$ {miles(valor)}"


def fecha_corta(texto):
    """2026-11-02 -> 2 nov, y con el año si no es este."""
    if not texto:
        return "—"
    fecha = date.fromisoformat(texto)
    corta = f"{fecha.day} {idiomas.MESES[idiomas.actual][fecha.month - 1]}"
    return corta if fecha.year == date.today().year else f"{corta} {fecha.year}"


def rotulo(texto, papel=None):
    etiqueta = QLabel(texto)
    etiqueta.setProperty("papel", papel)
    return etiqueta


def boton(texto, accion, papel=None):
    pieza = QPushButton(texto)
    pieza.setProperty("papel", papel)
    pieza.setCursor(Qt.PointingHandCursor)
    pieza.clicked.connect(lambda: accion())
    return pieza


def confirmar(ventana, pregunta, detalle, accion):
    """Pregunta antes de eliminar algo."""
    mensaje = QMessageBox(ventana)
    mensaje.setWindowTitle(accion)
    mensaje.setText(pregunta)
    mensaje.setInformativeText(detalle)
    si = mensaje.addButton(accion, QMessageBox.DestructiveRole)
    mensaje.setDefaultButton(mensaje.addButton(t("Cancelar"), QMessageBox.RejectRole))
    mensaje.exec_()
    return mensaje.clickedButton() is si


class CampoDinero(QLineEdit):
    """Un valor en pesos: al escribir 50000 muestra 50.000."""

    def __init__(self):
        super().__init__()
        self.setPlaceholderText("0")
        self.setAlignment(Qt.AlignRight)
        self.textEdited.connect(self._formatear)

    def _formatear(self, texto):
        cifras = "".join(c for c in texto if c.isdigit())[:12]
        desde_el_final = len(texto) - self.cursorPosition()
        self.setText(miles(int(cifras)) if cifras else "")
        self.setCursorPosition(max(0, len(self.text()) - desde_el_final))

    def valor(self):
        return float("".join(c for c in self.text() if c.isdigit()) or 0)


class Rango(QWidget):
    """Dos fechas, con atajos. Avisa cada vez que cambian."""

    cambio = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.desde, self.hasta = QDateEdit(), QDateEdit()
        fila = QHBoxLayout(self)
        fila.setContentsMargins(0, 0, 0, 0)
        for texto, campo in (("Desde", self.desde), ("Hasta", self.hasta)):
            campo.setCalendarPopup(True)
            campo.setDisplayFormat("d MMM yyyy")
            campo.setMinimumWidth(150)
            campo.dateChanged.connect(lambda: self.cambio.emit())
            fila.addWidget(rotulo(t(texto)))
            fila.addWidget(campo)
            fila.addSpacing(8)
        hoy = QDate.currentDate()
        self.poner(hoy.addDays(-30))
        for texto, inicio in (
            ("Este mes", QDate(hoy.year(), hoy.month(), 1)),
            ("Últimos 30 días", hoy.addDays(-30)),
            ("Este año", QDate(hoy.year(), 1, 1)),
        ):
            fila.addWidget(boton(t(texto), lambda inicio=inicio: self.poner(inicio), "atajo"))
        fila.addStretch()

    def poner(self, inicio):
        """Desde esa fecha hasta hoy."""
        self.blockSignals(True)
        self.desde.setDate(inicio)
        self.hasta.setDate(QDate.currentDate())
        self.blockSignals(False)
        self.cambio.emit()

    def fechas(self):
        return self.desde.date().toString(Qt.ISODate), self.hasta.date().toString(Qt.ISODate)


class Celda(QTableWidgetItem):
    """Una celda que se ordena por su valor y no por su texto."""

    def __init__(self, texto, valor):
        super().__init__(texto)
        self.valor = valor

    def __lt__(self, otra):
        return self.valor < otra.valor


class Tabla(QTableWidget):
    """Una tabla de solo lectura. Las columnas son (título, cómo se escribe el valor)."""

    def __init__(self, columnas, ancha=0):
        super().__init__(0, len(columnas))
        self.formatos = [formato for _, formato in columnas]
        self.setHorizontalHeaderLabels([t(titulo) for titulo, _ in columnas])
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setAlternatingRowColors(True)
        self.setShowGrid(False)
        self.verticalHeader().hide()
        self.verticalHeader().setDefaultSectionSize(40)
        self.horizontalHeader().setHighlightSections(False)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.horizontalHeader().setSectionResizeMode(ancha, QHeaderView.Stretch)
        for columna, formato in enumerate(self.formatos):
            derecha = formato in (pesos, int)
            self.horizontalHeaderItem(columna).setTextAlignment(Qt.AlignVCenter | (Qt.AlignRight if derecha else Qt.AlignLeft))

    def llenar(self, filas):
        """Cada fila es (id, valor de cada columna…)."""
        self.setSortingEnabled(False)
        self.setRowCount(len(filas))
        for fila, (identificador, *valores) in enumerate(filas):
            for columna, (valor, formato) in enumerate(zip(valores, self.formatos)):
                celda = Celda(str(formato(valor)) if formato else str(valor), valor if valor is not None else "")
                celda.setData(Qt.UserRole, identificador)
                if formato in (pesos, int):
                    celda.setTextAlignment(Qt.AlignVCenter | Qt.AlignRight)
                self.setItem(fila, columna, celda)

    def elegida(self):
        """El ID de la fila elegida, o None."""
        celda = self.item(self.currentRow(), 0)
        return celda.data(Qt.UserRole) if celda and self.selectedItems() else None


def dibujar_sello(pintor, zona, estado):
    """Un sello de la tarjeta: 'puesto', 'hoy' o 'libre'."""
    pintor.save()
    borde = zona.height() * 0.11
    if estado == "libre":
        pintor.setPen(QPen(QColor("#BDB294"), max(1.5, zona.width() * 0.035), Qt.DashLine))
        pintor.setBrush(Qt.NoBrush)
        pintor.drawRect(zona.adjusted(1, 1, -1, -1))
    else:
        claro, oscuro = (styles.ORO, styles.ORO_OSCURO) if estado == "puesto" else (styles.MAR, styles.MAR_OSCURO)
        pintor.fillRect(zona, QColor(oscuro))
        pintor.fillRect(zona.adjusted(0, 0, 0, -borde), QColor(claro))
        pintor.setRenderHint(QPainter.Antialiasing)
        pintor.setPen(QPen(QColor(styles.TINTA if estado == "puesto" else "white"), zona.width() * 0.11, Qt.SolidLine, Qt.SquareCap, Qt.MiterJoin))
        punto = lambda x, y: QPointF(zona.x() + zona.width() * x, zona.y() + zona.height() * y)
        pintor.drawPolyline(QPolygonF([punto(0.27, 0.45), punto(0.43, 0.61), punto(0.74, 0.28)]))
    pintor.restore()


class Sellos(QStyledItemDelegate):
    """Dibuja las visitas de un cliente como sellos dentro de una tabla."""

    LADO, SEPARACION = 17, 5

    def paint(self, pintor, opcion, indice):
        visitas = indice.data(Qt.DisplayRole)
        opcion.text = ""
        super().paint(pintor, opcion, indice)
        y = opcion.rect.center().y() - self.LADO / 2
        for numero in range(VISITAS_POR_TARJETA):
            zona = QRectF(opcion.rect.x() + 13 + numero * (self.LADO + self.SEPARACION), y, self.LADO, self.LADO)
            dibujar_sello(pintor, zona, "puesto" if numero < int(visitas) else "libre")

    def displayText(self, valor, idioma):
        return ""

    def sizeHint(self, opcion, indice):
        tamano = super().sizeHint(opcion, indice)
        tamano.setWidth(26 + VISITAS_POR_TARJETA * (self.LADO + self.SEPARACION))
        return tamano


class Tarjeta(QWidget):
    """La tarjeta del cliente: un sello por visita y, con los cinco, el descuento."""

    ANCHO, ALTO = 400, 246

    def __init__(self):
        super().__init__()
        self.setFixedSize(self.ANCHO, self.ALTO)
        self.mostrar(None, 0)

    def mostrar(self, nombre, visitas, codigo=""):
        self.nombre, self.visitas, self.codigo = nombre, visitas, codigo
        self.setAccessibleName(f"{nombre or t('Tarjeta')}: {self.mensaje()}")
        self.update()

    def mensaje(self):
        faltan = VISITAS_POR_TARJETA - self.visitas
        if not self.nombre:
            return t("Escribe la placa para ver su tarjeta.")
        if faltan <= 0:
            return t("Tarjeta llena: esta factura tiene 10 % menos.")
        if faltan == 1:
            return t("Hoy llena la tarjeta. Desde la próxima, 10 % menos.")
        if self.visitas == 0:
            return t("Primera visita. En {n} visitas llena la tarjeta.", n=faltan)
        if self.visitas == 1:
            return t("Lleva 1 visita. Le faltan {n} para llenarla.", n=faltan)
        return t("Lleva {v} visitas. Le faltan {n} para llenarla.", v=self.visitas, n=faltan)

    def paintEvent(self, _):
        pintor = QPainter(self)
        ancho, alto, banda = self.ANCHO, self.ALTO, 66
        llena = self.visitas >= VISITAS_POR_TARJETA
        pintor.fillRect(0, 0, ancho, alto, QColor(styles.LINEA))
        pintor.fillRect(0, 0, ancho, alto - 8, QColor(styles.CARTA))
        pintor.fillRect(0, 0, ancho, banda, QColor(styles.CIELO))
        pintor.setRenderHint(QPainter.Antialiasing)
        pintor.setPen(Qt.NoPen)
        for color, puntos in (("#2A58E0", [(0, 0), (150, 0), (60, banda)]), ("#123BB8", [(ancho, 0), (ancho, banda), (250, banda)])):
            pintor.setBrush(QColor(color))
            pintor.drawPolygon(QPolygonF([QPointF(x, y) for x, y in puntos]))
        pintor.setRenderHint(QPainter.Antialiasing, False)

        pintor.setPen(QColor("white"))
        letra = styles.letra(styles.TITULOS, 21)
        pintor.setFont(letra)
        espacio = ancho - 48 - (70 if self.codigo else 0)
        nombre = QFontMetrics(letra).elidedText(self.nombre or t("Tarjeta de visitas"), Qt.ElideRight, espacio)
        pintor.drawText(QRectF(24, 0, espacio, banda), Qt.AlignVCenter, nombre)
        pintor.setFont(styles.letra(styles.TEXTOS, 15))
        pintor.drawText(QRectF(24, 0, ancho - 48, banda), Qt.AlignVCenter | Qt.AlignRight, self.codigo)

        lado, separacion = 58, 15
        x = (ancho - VISITAS_POR_TARJETA * lado - (VISITAS_POR_TARJETA - 1) * separacion) / 2
        for numero in range(VISITAS_POR_TARJETA):
            hoy = self.nombre and numero == self.visitas
            estado = "puesto" if numero < self.visitas else "hoy" if hoy else "libre"
            dibujar_sello(pintor, QRectF(x + numero * (lado + separacion), banda + 28, lado, lado), estado)

        pintor.setPen(QColor(styles.TINTA))
        pintor.setFont(styles.letra(styles.TEXTOS, 16, llena))
        pintor.drawText(QRectF(20, banda + 96, ancho - 40, alto - banda - 106), Qt.AlignCenter | Qt.TextWordWrap, self.mensaje())


class Barras(QWidget):
    """Una barra por canal, con su valor al final."""

    FILA = 46

    def __init__(self):
        super().__init__()
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.mostrar([])

    def mostrar(self, filas):
        """Filas de (nombre, valor, texto)."""
        self.filas = filas
        self.setAccessibleName("; ".join(f"{nombre}: {texto}" for nombre, _, texto in filas))
        self.setFixedHeight(max(1, len(filas)) * self.FILA)
        self.update()

    def paintEvent(self, _):
        pintor = QPainter(self)
        letra = styles.letra(styles.TEXTOS, 15)
        pintor.setFont(letra)
        medida = QFontMetrics(letra)
        nombres = min(230, max([medida.horizontalAdvance(nombre) for nombre, _, _ in self.filas] or [0]) + 18)
        cifras = max([medida.horizontalAdvance(texto) for _, _, texto in self.filas] or [0]) + 14
        largo = self.width() - nombres - cifras
        mayor = max([valor for _, valor, _ in self.filas] or [0]) or 1
        for numero, (nombre, valor, texto) in enumerate(self.filas):
            y, barra = numero * self.FILA, round(largo * valor / mayor)
            pintor.setPen(QColor(styles.TINTA))
            pintor.drawText(QRectF(0, y, nombres - 18, self.FILA), Qt.AlignVCenter, medida.elidedText(nombre, Qt.ElideRight, nombres - 18))
            pintor.fillRect(nombres, y + 9, barra, self.FILA - 18, QColor(styles.NOCHE))
            pintor.fillRect(nombres, y + 9, barra, self.FILA - 23, QColor(styles.CIELO))
            pintor.drawText(QRectF(nombres + barra + 12, y, cifras, self.FILA), Qt.AlignVCenter, texto)


class Barra(QWidget):
    """La barra de la izquierda, con la cordillera al fondo."""

    ANCHO = 236

    def __init__(self):
        super().__init__()
        self.setFixedWidth(self.ANCHO)
        self.montanas = QPixmap(str(styles.RECURSOS / "montanas.png"))

    def paintEvent(self, _):
        pintor = QPainter(self)
        ancho, alto = self.width(), self.height()
        pintor.fillRect(self.rect(), QColor(styles.CIELO))
        pintor.setRenderHint(QPainter.Antialiasing)
        pintor.setPen(Qt.NoPen)
        for color, puntos in (
            ("#2050DC", [(0, 0), (ancho, 0), (70, 190)]), ("#1340C2", [(ancho, 0), (ancho, 330), (70, 190)]),
            ("#1C4CDA", [(0, 120), (70, 190), (0, 420)]), ("#1542CA", [(70, 190), (ancho, 330), (90, alto)]),
        ):
            pintor.setBrush(QColor(color))
            pintor.drawPolygon(QPolygonF([QPointF(x, y) for x, y in puntos]))
        pintor.setRenderHint(QPainter.SmoothPixmapTransform)
        altura = ancho * self.montanas.height() / self.montanas.width()
        pintor.drawPixmap(QRectF(0, alto - altura, ancho, altura), self.montanas, QRectF(self.montanas.rect()))
