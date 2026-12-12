# BR pack sources

Read on Dec 12 2026. Only official sources. None of them quotes a full scam text, so every Brazilian test message
was written by us from these descriptions, and the test file says so.

| Source | What it gave the pack |
|---|---|
| Febraban, "Febraban faz alerta sobre o golpe do Pix errado", Aug 13 2024: https://portal.febraban.org.br/noticia/4165/pt-br | The scammer sends a Pix, "manda mensagem para a vítima dizendo que fez um Pix errado e pede o estorno", then uses MED to get it back too. Return only with the bank app's "Devolver". `sms.sent_by_mistake` |
| Febraban, "Saiba quais foram os 10 golpes mais aplicados contra clientes bancários em 2024", Apr 14 2025: https://portal.febraban.org.br/noticia/4279/pt-br/ | WhatsApp: they ask for the "código de segurança". Falsa central: "irregularidades na conta", cloned or defrauded card. Mão fantasma: a link to install an app. Falsa venda: promotions by SMS. `sms.asks_otp`, `sms.account_blocked`, `sms.install_app`, `sms.reward` |
| Receita Federal, "É Golpe?": https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/acoes-e-programas/e-golpe | Topics: fake SMS about parcel taxes, fake IOF charges, misuse of the CPF. `sms.parcel_fee`, `sms.tax_refund` |
| Receita Federal, "Golpe via SMS": https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/acoes-e-programas/e-golpe/golpe-por-carta/golpe-por-carta | Receita, shops and Correios never send payment links by SMS; taxes are paid in Correios "Minhas Importações". `sms.parcel_fee` |
| Correios, "Segurança": https://www.correios.com.br/falecomoscorreios/seguranca | Correios "não enviam mensagens com links diretos para pagamento"; distrust messages that charge fees by external links. `sms.parcel_fee` |

Official domains (each opened on Dec 12 2026 and landed on the brand's own site): gov.br (covers receita, bcb.gov.br,
caixa.gov.br), correios.com.br, nubank.com.br; bb.com.br, itau.com.br, bradesco.com.br, santander.com.br answer 403
to scripts but resolve to the banks' own servers.

Not covered: the "falso parente" new-number message. No official page we could fetch quotes its wording, so the pack
has no Portuguese `sms.new_number` pattern. Pix QR codes (EMVCo) are not parsed.
