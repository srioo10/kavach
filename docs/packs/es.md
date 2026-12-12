# ES pack sources (Spain, some Latin America)

Read on Dec 12 2026. Only official sources. Quoted texts in the test file say which source they came from; the rest
were written by us.

| Source | What it gave the pack |
|---|---|
| INCIBE, "Smishing": https://www.incibe.es/ciudadania/tematicas/ingenieria-social-fraudes-online/smishing | Quoted lures: "Se ha iniciado sesión desde un nuevo DISPOSITIVO...", "A partir del [dd/mm/aaaa] No puedes utilizar su Tarjeta. Tienes que activar el nuevo sistema de seguridad", "Tienes un reembolso de impuestos de (xx,xx €). Verifica los datos en la web", "Se ha ordenado el pago de su devolución de impuestos pagados del IRPF", "La entrega de su paquete ha sido suspendida debido a que falta el número de la calle", "tasas de aduana (2.64€)"; prizes and draws; app downloads. `sms.account_blocked`, `sms.tax_refund`, `sms.parcel_fee`, `sms.reward`, `sms.install_app`, `sms.asks_otp` |
| INCIBE, "Correos no está enviando mensajes para comunicarte que existe una incidencia con tu paquete": https://www.incibe.es/ciudadania/avisos/correos-no-esta-enviando-mensajes-para-comunicarte-que-existe-una-incidencia-con | Quoted: "CORREOS, Estimado cliente, su paquete no se ha podido entregar el 07/06 porque no se han pagado las tasas de aduana (2.64€), Siga las instrucciones :". `sms.parcel_fee` |
| INCIBE, "Varias oleadas de SMS y correos fraudulentos suplantando a la DGT", Aug 19 2024: https://www.incibe.es/node/523680 (also https://www.incibe.es/node/517240) | Quoted: "DGT: Último recordatorio antes del aumento de su multa pendiente de pago". `sms.echallan` (the id is India's name for a traffic fine and is kept stable) |
| INCIBE, "¿Has recibido un mensaje desde un número desconocido que dice ser tu hijo?": https://www.incibe.es/ciudadania/avisos/has-recibido-un-mensaje-desde-un-numero-desconocido-que-dice-ser-tu-hijo | Quoted: "Hola Mama, mi telefono se ha roto, este es mi nuevo número, enviame un mensaje por WhatsApp en cuanto puedas." `sms.new_number` |

Official domains (each opened on Dec 12 2026 and landed on the brand's own site): correos.es, dgt.es,
agenciatributaria.gob.es and agenciatributaria.es (both land on sede.agenciatributaria.gob.es), seg-social.es,
bancosantander.es, bbva.es (403 to scripts), caixabank.es, bizum.es (lands on bizum.com), sat.gob.mx, correos.cl
(403), santander.com.mx (403), santander.cl (lands on banco.santander.cl), santander.com.ar (resolves in DNS, the
page did not load from here).

Not covered: Correos, DGT and Agencia Tributaria pages themselves were not fetched (INCIBE quotes their scams); Latin
American agencies other than SAT; Bizum "sent by mistake" wording (no official quote found).
