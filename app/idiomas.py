"""La aplicación en español, inglés y portugués.

El español está escrito en el código y sirve de clave: t("Guardar") devuelve
"Guardar", "Save" o "Salvar". Test/test_idiomas.py falla si falta alguno.
"""
from pathlib import Path

from PyQt5.QtCore import QLocale

IDIOMAS = {
    "es": QLocale(QLocale.Spanish, QLocale.Colombia),
    "en": QLocale(QLocale.English, QLocale.UnitedStates),
    "pt": QLocale(QLocale.Portuguese, QLocale.Brazil),
}
MESES = {
    "es": "ene feb mar abr may jun jul ago sep oct nov dic".split(),
    "en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(),
    "pt": "jan fev mar abr mai jun jul ago set out nov dez".split(),
}

actual = "es"
faltan = set()  # Lo que se pidió y no está en TEXTOS: las pruebas exigen que quede vacío.
_archivo = None  # Dónde se recuerda el idioma elegido.


def poner(codigo):
    """Cambia el idioma de los textos, los números y los calendarios."""
    global actual
    actual = codigo if codigo in IDIOMAS else "es"
    QLocale.setDefault(IDIOMAS[actual])
    if _archivo:
        _archivo.write_text(actual, encoding="utf-8")


def recordar_en(carpeta):
    """Empieza con el idioma de la última vez o, si es la primera, con el del equipo."""
    global _archivo
    archivo = Path(carpeta) / "idioma.txt"
    codigo = archivo.read_text(encoding="utf-8").strip() if archivo.exists() else QLocale.system().name()[:2]
    poner(codigo if codigo in IDIOMAS else "en")
    _archivo = archivo


def t(texto, **datos):
    """El texto en el idioma actual, con sus datos puestos."""
    if texto not in TEXTOS:
        faltan.add(texto)
    elif actual != "es":
        texto = TEXTOS[texto][("en", "pt").index(actual)]
    return texto.format(**datos) if datos else texto


def miles(numero):
    """50000 -> 50.000, o 50,000 en inglés."""
    return f"{round(numero or 0):,}" if actual == "en" else f"{round(numero or 0):,}".replace(",", ".")


# español: (inglés, portugués)
TEXTOS = {
    # La ventana
    "Clientes fieles": ("Loyal Customers", "Clientes fiéis"),
    "Clientes fieles (datos de ejemplo)": ("Loyal Customers (sample data)", "Clientes fiéis (dados de exemplo)"),
    "Clientes<br>fieles": ("Loyal<br>customers", "Clientes<br>fiéis"),
    "Registrar": ("Register", "Registrar"),
    "Consumos": ("Invoices", "Faturas"),
    "Clientes": ("Customers", "Clientes"),
    "Canales": ("Channels", "Canais"),
    "Informes": ("Reports", "Relatórios"),
    "Ver con datos de ejemplo": ("Try it with sample data", "Ver com dados de exemplo"),
    # Lo que se repite
    "Agregar": ("Add", "Adicionar"),
    "Editar": ("Edit", "Editar"),
    "Eliminar": ("Delete", "Excluir"),
    "Guardar": ("Save", "Salvar"),
    "Cancelar": ("Cancel", "Cancelar"),
    "Desde": ("From", "De"),
    "Hasta": ("To", "Até"),
    "Este mes": ("This month", "Este mês"),
    "Últimos 30 días": ("Last 30 days", "Últimos 30 dias"),
    "Este año": ("This year", "Este ano"),
    "Fecha": ("Date", "Data"),
    "Placa": ("Plate", "Placa"),
    "Cliente": ("Customer", "Cliente"),
    "Canal": ("Channel", "Canal"),
    "Código": ("Code", "Código"),
    "Total": ("Total", "Total"),
    "Facturas": ("Invoices", "Faturas"),
    "Comisión": ("Commission", "Comissão"),
    "Productos": ("Products", "Produtos"),
    "Repuestos": ("Parts", "Peças"),
    "Terceros": ("Third parties", "Terceiros"),
    "Servicio propio": ("Own service", "Serviço próprio"),
    "Sin Cliente": ("No customer", "Sem cliente"),
    "Sin Canal": ("No channel", "Sem canal"),
    # La tarjeta
    "Tarjeta": ("Card", "Cartão"),
    "Tarjeta de visitas": ("Loyalty card", "Cartão de visitas"),
    "Escribe la placa para ver su tarjeta.": ("Type the plate to see the card.", "Digite a placa para ver o cartão."),
    "Tarjeta llena: esta factura tiene 10 % menos.": ("Card full: 10% off this invoice.", "Cartão cheio: esta fatura tem 10% de desconto."),
    "Hoy llena la tarjeta. Desde la próxima, 10 % menos.": ("Today fills the card. From the next visit, 10% off.", "Hoje completa o cartão. A partir da próxima, 10% de desconto."),
    "Primera visita. En {n} visitas llena la tarjeta.": ("First visit. {n} visits fill the card.", "Primeira visita. Em {n} visitas completa o cartão."),
    "Lleva 1 visita. Le faltan {n} para llenarla.": ("1 visit so far. {n} more to fill it.", "Já tem 1 visita. Faltam {n} para completar."),
    "Lleva {v} visitas. Le faltan {n} para llenarla.": ("{v} visits so far. {n} more to fill it.", "Já tem {v} visitas. Faltam {n} para completar."),
    # Registrar
    "Registrar una factura": ("Register an invoice", "Registrar uma fatura"),
    "Fecha de la factura": ("Invoice date", "Data da fatura"),
    "Canal que lo trajo": ("Channel that sent them", "Canal que o trouxe"),
    "Servicio de terceros": ("Third-party service", "Serviço de terceiros"),
    "Subtotal": ("Subtotal", "Subtotal"),
    "Descuento": ("Discount", "Desconto"),
    "Guardar factura": ("Save invoice", "Salvar fatura"),
    "El dueño de la placa": ("The owner of the plate", "O dono da placa"),
    "Ninguno, llegó solo": ("None, they came on their own", "Nenhum, veio por conta própria"),
    "Falta la placa del vehículo.": ("The licence plate is missing.", "Falta a placa do veículo."),
    "La factura está en cero: escribe al menos un valor.": ("The invoice is empty: type at least one amount.", "A fatura está zerada: digite pelo menos um valor."),
    "Factura de {placa} guardada: {total}.": ("Invoice for {placa} saved: {total}.", "Fatura de {placa} salva: {total}."),
    "Factura de {placa} guardada: {total}, con su 10 % de descuento.": ("Invoice for {placa} saved: {total}, with 10% off.", "Fatura de {placa} salva: {total}, com 10% de desconto."),
    # Consumos
    "Propio": ("Own", "Próprio"),
    "Eliminar factura": ("Delete invoice", "Excluir fatura"),
    "1 factura": ("1 invoice", "1 fatura"),
    "{n} facturas": ("{n} invoices", "{n} faturas"),
    "No hay facturas en esas fechas.": ("There are no invoices between those dates.", "Não há faturas nessas datas."),
    "¿Eliminar la factura de {placa}?": ("Delete the invoice for {placa}?", "Excluir a fatura de {placa}?"),
    "Es del {fecha}, por {total}. El cliente pierde ese sello.": ("It is from {fecha}, for {total}. The customer loses that stamp.", "É de {fecha}, no valor de {total}. O cliente perde esse selo."),
    # Clientes
    "Buscar por nombre o código": ("Search by name or code", "Buscar por nome ou código"),
    "Visitas": ("Visits", "Visitas"),
    "Última visita": ("Last visit", "Última visita"),
    "Agregar cliente": ("Add customer", "Adicionar cliente"),
    "Editar cliente": ("Edit customer", "Editar cliente"),
    "1 cliente": ("1 customer", "1 cliente"),
    "{n} clientes": ("{n} customers", "{n} clientes"),
    "Ningún cliente coincide.": ("No customer matches.", "Nenhum cliente corresponde."),
    "Aún no hay clientes. Se crean solos al registrar una placa nueva.": ("No customers yet. They are created when you register a new plate.", "Ainda não há clientes. Eles são criados ao registrar uma placa nova."),
    "¿Eliminar a {nombre}?": ("Delete {nombre}?", "Excluir {nombre}?"),
    "Sus facturas se conservan, pero pierde su tarjeta.": ("The invoices are kept, but the card is lost.", "As faturas são mantidas, mas o cartão se perde."),
    # Canales
    "Tipo": ("Type", "Tipo"),
    "Cuenta bancaria": ("Bank account", "Conta bancária"),
    "Agregar canal": ("Add channel", "Adicionar canal"),
    "Editar canal": ("Edit channel", "Editar canal"),
    "Cada canal gana el 10 % de las facturas que trae.": ("Each channel earns 10% of the invoices it brings.", "Cada canal ganha 10% das faturas que traz."),
    "Un canal es quien te recomienda, como un parqueadero vecino. Agrega el primero.": ("A channel is whoever recommends you, like a nearby car park. Add the first one.", "Um canal é quem recomenda você, como um estacionamento vizinho. Adicione o primeiro."),
    "¿Eliminar {nombre}?": ("Delete {nombre}?", "Excluir {nombre}?"),
    "Las facturas que trajo se conservan, pero ya no suman comisión.": ("The invoices it brought are kept, but no longer earn commission.", "As faturas que trouxe são mantidas, mas não somam mais comissão."),
    # Formularios
    "Nombre": ("Name", "Nome"),
    "Parqueadero Central": ("Central Car Park", "Estacionamento Central"),
    "Parqueadero, lavadero…": ("Car park, car wash…", "Estacionamento, lava-rápido…"),
    "Para pagarle la comisión": ("To pay the commission", "Para pagar a comissão"),
    "Vacío para asignar uno": ("Leave empty to get one", "Vazio para atribuir um"),
    "Falta: {campo}.": ("Missing: {campo}.", "Falta: {campo}."),
    # Informes
    "Vendido": ("Sold", "Vendido"),
    "Descuentos": ("Discounts", "Descontos"),
    "Comisiones": ("Commissions", "Comissões"),
    "Ninguna factura de estas fechas llegó por un canal.": ("No invoice between these dates came through a channel.", "Nenhuma fatura destas datas veio por um canal."),
    "Guardar en Excel": ("Save to Excel", "Salvar no Excel"),
    "El archivo lleva tres hojas: consumos, comisiones y clientes.": ("The file has three sheets: invoices, commissions and customers.", "O arquivo tem três planilhas: faturas, comissões e clientes."),
    "Comisión de cada canal": ("Commission of each channel", "Comissão de cada canal"),
    "Guardar informe": ("Save report", "Salvar relatório"),
    "informe_{desde}_{hasta}.xlsx": ("report_{desde}_{hasta}.xlsx", "relatorio_{desde}_{hasta}.xlsx"),
    "No se pudo guardar: ese archivo está abierto en Excel. Ciérralo y prueba otra vez.": ("It could not be saved: that file is open in Excel. Close it and try again.", "Não foi possível salvar: esse arquivo está aberto no Excel. Feche-o e tente de novo."),
    "Informe guardado en {ruta}": ("Report saved to {ruta}", "Relatório salvo em {ruta}"),
}
