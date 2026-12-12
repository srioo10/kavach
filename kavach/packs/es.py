"""Spain and Latin America (Spanish): Correos customs fees, DGT fines, tax refunds, "Hola mamá" new number,
bank card blocks. Sources: docs/packs/es.md."""

LANGS = [("es", r"\b(usted|hola|gracias|su|tu|tienes|tiene|los|las|del|datos|cuenta|paquete|envío|pedido|tarjeta|multa|aduana)\b|ción\b")]

# Only a "no" right before the lure's verb counts ("no lo compartas"): "no" is in most Spanish sentences
# ("si no paga hoy ...").
NEGATIONS = [(r"\b(no|nunca|jam[áa]s)\s+(?:lo |la |te |se )?$", "before")]

GAP = r"\W+(?:\w+\W+){0,%d}?"

LURES = {
    # INCIBE: "su paquete no se ha podido entregar ... porque no se han pagado las tasas de aduana (2.64€)",
    # "La entrega de su paquete ha sido suspendida debido a que falta el número de la calle"
    "sms.parcel_fee": {
        "es": r"\b(paquete|pedido|env[íi]o)\b" + GAP % 6
              + r"(no se ha podido entregar|suspendid[oa]|retenid[oa]|pendiente de pago)"
              r"|\btasas? (?:de )?aduanas?\b|\bfalta el n[úu]mero de (?:la )?calle\b",
    },
    # INCIBE (DGT): "DGT: Último recordatorio antes del aumento de su multa pendiente de pago". The fact id is
    # India's name for a traffic fine; it is kept stable and means any traffic fine.
    "sms.echallan": {
        "es": r"\bmulta\b" + GAP % 4 + r"(pendiente|impagada|sin pagar|de tr[áa]fico)\b|\bDGT\b" + GAP % 8
              + r"(multa|sanci[óo]n)\b",
    },
    # INCIBE (Agencia Tributaria): "Tienes un reembolso de impuestos de (xx,xx €)", "devolución de impuestos ... IRPF"
    "sms.tax_refund": {
        "es": r"\b(reembolso|devoluci[óo]n)\b" + GAP % 4 + r"(impuestos?|irpf|renta|hacienda)\b",
    },
    # INCIBE: "Hola Mama, mi telefono se ha roto, este es mi nuevo número"
    "sms.new_number": {
        "es": r"\b(mam[áa]|pap[áa])\b[^.!?\n]{0,60}?\b(nuevo n[úu]mero|n[úu]mero nuevo|(?:tel[ée]fono|m[óo]vil) se (?:me )?"
              r"(?:ha )?roto|he perdido (?:el|mi) (?:m[óo]vil|tel[ée]fono))"
              r"|\beste es mi (?:nuevo n[úu]mero|n[úu]mero nuevo)\b",
    },
    # INCIBE (banks): "No puedes utilizar su Tarjeta. Tienes que activar el nuevo sistema de seguridad"
    "sms.account_blocked": {
        "es": r"\b(cuenta|tarjeta)\b" + GAP % 4 + r"(bloquead[oa]|suspendid[oa]|desactivad[oa]|restringid[oa])\b"
              r"|\bno puedes? utilizar (?:su|tu) tarjeta\b|\bactivar el nuevo sistema de seguridad\b",
    },
    # INCIBE: they ask for "información confidencial, como números de tarjetas de crédito o contraseñas"
    "sms.asks_otp": {
        "es": r"\b(comparte|env[íi]a|env[íi]anos|dime|d[íi]ganos|facilita|facil[íi]tenos|ind[íi]canos|reenv[íi]a)\b"
              + GAP % 4 + r"(c[óo]digo|clave|contrase[ñn]a|pin|cvv)\b",
    },
    # INCIBE: smishing may ask for "la descarga de una aplicación"
    "sms.install_app": {"es": r"\b(descarga|desc[áa]rgate|instala|inst[áa]late)\b" + GAP % 4 + r"(aplicaci[óo]n|app|apk)\b"},
    # INCIBE: "reclamos con premios y sorteos"
    "sms.reward": {"es": r"\b(has|ha) ganado\b|\bpremio\b"},
}

# Checked Dec 12 2026: each resolves to the brand's own site (some answer 403 to scripts; santander.com.ar only
# resolved in DNS). Santander's other countries are listed so their real sites are not read as look-alikes.
OFFICIAL = {
    "correos.es": "Correos", "dgt.es": "DGT", "agenciatributaria.gob.es": "Agencia Tributaria",
    "agenciatributaria.es": "Agencia Tributaria", "seg-social.es": "Seguridad Social",
    "bancosantander.es": "Banco Santander", "bbva.es": "BBVA", "caixabank.es": "CaixaBank", "bizum.es": "Bizum",
    "sat.gob.mx": "SAT (Mexico)", "correos.cl": "Correos de Chile", "santander.com.mx": "Santander México",
    "santander.cl": "Santander Chile", "santander.com.ar": "Santander Argentina",
}
BRANDS = ["correos", "dgt", "agenciatributaria", "bbva", "caixabank", "bizum", "santander"]
SUFFIXES = {"gob.es", "com.es", "gob.mx", "com.mx", "com.ar", "gob.ar"}
TLDS = ["es", "mx", "ar", "cl"]
