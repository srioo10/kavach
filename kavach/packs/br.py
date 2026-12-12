"""Brazil (Portuguese): Pix sent by mistake, taxed-parcel fees, fake bank call centre, WhatsApp code theft.
Sources: docs/packs/br.md."""

LANGS = [("pt", r"\b(você|voce|não|nao|seu|sua|olá|oi|obrigad[oa]|encomenda|conta|pagamento)\b|ção\b|ções\b")]

# Bank SMS end with "Não compartilhe este código". Only a "não" right before the lure's verb counts, since "não" is
# in most sentences.
NEGATIONS = [(r"\b(não|nao|nunca|jamais)\s+$", "before")]

GAP = r"\W+(?:\w+\W+){0,%d}?"

LURES = {
    # Febraban: scammers on WhatsApp ask for the "código de segurança" that the app sends by SMS
    "sms.asks_otp": {
        "pt": r"\b(informe|envie|passe|me passa|manda|mande|compartilhe|forneça|forneca|confirme)\b" + GAP % 4
              + r"(c[óo]digo|senha|token)\b",
    },
    # Febraban "golpe do Pix errado": they send a Pix, then ask for it back to another key
    "sms.sent_by_mistake": {
        "pt": r"\b(pix|transfer[êe]ncia|dep[óo]sito)\b" + GAP % 4 + r"(errad[oa]|por engano|sem querer)\b"
              r"|\b(estorno|devolu[çc][ãa]o) do pix\b",
    },
    # Receita Federal and Correios: they never send payment links; scams say the parcel was "taxada"
    "sms.parcel_fee": {
        "pt": r"\b(encomenda|pacote|objeto|remessa)\b" + GAP % 6
              + r"(taxad[oa]|tributad[oa]|retid[oa]|aguardando pagamento|bloquead[oa])\b"
              r"|\btaxa (?:de )?(?:importa[çc][ãa]o|libera[çc][ãa]o|alf[âa]ndega|despacho)\b",
    },
    # Receita Federal "É golpe?" topics: misuse of your CPF, fake IOF charges
    "sms.tax_refund": {
        "pt": r"\brestitui[çc][ãa]o\b|\bCPF\b" + GAP % 4 + r"(irregular|suspenso|cancelado|bloqueado|pendente)\b"
              r"|\bcobran[çc]a\b" + GAP % 2 + r"IOF\b",
    },
    # Febraban "falsa central": irregularities in the account, cloned card, suspicious transactions
    "sms.account_blocked": {
        "pt": r"\b(conta|cart[ãa]o)\b" + GAP % 4
              + r"(bloquead[oa]|suspens[oa]|clonad[oa]|invadid[oa]|fraudad[oa]|desativad[oa])\b"
              r"|\b(compra|transa[çc][ãa]o|movimenta[çc](?:ão|ões|ao|oes)) suspeitas?\b"
              r"|\birregularidades? na (?:sua )?conta\b",
    },
    # Febraban "mão fantasma": a link to install an app that lets them into the phone
    "sms.install_app": {"pt": r"\b(instale|instalar|baixe|baixar)\b" + GAP % 4 + r"(aplicativo|app|apk)\b"},
    # Febraban "falsa venda": promotions that do not exist
    "sms.reward": {"pt": r"\bvoc[êe] (?:ganhou|foi sorteado)\b|\bpr[êe]mio\b"},
}

# Checked Dec 12 2026: each resolves to the brand's own site (the banks answer 403 to scripts). gov.br covers
# Receita Federal, Banco Central (bcb.gov.br) and Caixa (caixa.gov.br).
OFFICIAL = {
    "gov.br": "Brazilian government (gov.br)", "correios.com.br": "Correios", "bb.com.br": "Banco do Brasil",
    "itau.com.br": "Itaú", "bradesco.com.br": "Bradesco", "santander.com.br": "Santander Brasil",
    "nubank.com.br": "Nubank",
}
BRANDS = ["correios", "receita", "caixa", "bradesco", "itau", "nubank", "santander"]
SUFFIXES = {"com.br", "gov.br", "org.br", "net.br"}
TLDS = ["br"]
