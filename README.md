# Rekenhulp watersysteem eenvoudig

Handig hulpmiddel bij het ontwerpen van een watersysteem: reken snel een watergang, duiker of stuw door, en zie meteen wat er verandert bij bijvoorbeeld een ander debiet. Gratis, zonder installatie of account.

**[Open de tool](https://hulsterhydrology.github.io/rekenhulp-watersysteem-eenvoudig/)**

[Bekijk de uitleg in 2 minuten](https://youtu.be/IKbZvTlhcZ0) (YouTube)

- **Watergang:** waterstand, verval, verhang en stroomsnelheid, met optioneel dwarsprofiel en drooglegging.
- **Duiker:** opstuwing, lucht en stroomsnelheid, met een vergelijking van andere maten.
- **Stuw:** waterstand, benodigde breedte of benodigde kruinhoogte.

De uitkomst is met één klik te kopiëren als A5-afbeelding voor in een rapport.

## Gebruiken

Open de link hierboven. Liever offline? Download `rekenhulp_watersysteem_eenvoudig.html` en dubbelklik erop. Je invoer wordt nergens naartoe gestuurd.

## Disclaimer en aansprakelijkheid

De tool is bedoeld voor een eerste, indicatieve berekening. Reken de uitkomst altijd na of laat een hydroloog controleren of die klopt, voordat je er een ontwerp, vergunning of besluit op baseert. Eisen van het waterschap gaan voor.

Gebruik is geheel op eigen risico. De tool wordt aangeboden zoals die is, zonder enige garantie. De maker is, voor zover de wet dat toelaat, niet aansprakelijk voor directe of indirecte schade door het gebruik van de tool of de uitkomsten.

De tool is niet gemaakt of goedgekeurd door Deltares, de Cultuurtechnische vereniging of een waterschap.

## Wat de tool niet doet

De berekening is stationair en gaat over één watergang, duiker of stuw. Voor netwerken, berging, hoogwatergolven of onregelmatige profielen is een model zoals SOBEK of D-HYDRO nodig.

## Controle

De formules en bronnen staan in de tool onder "Formules en grenzen". `toets/toets.py` rekent de rekenkern na met een andere methode en met voorbeelden uit het Cultuurtechnisch Vademecum. Nodig: Node.js en Python met numpy en scipy.

De tool is nog niet vergeleken met berekeningen in SOBEK zelf.

## Vragen of ideeën

Mail niels@hulsterhydrology.nl.

## Licentie

[MIT](LICENSE): vrij te gebruiken, aan te passen en te delen, zolang de licentietekst met de naam van de maker erbij blijft.

## Versies

- **0.9** (december 2026): eerste testversie.
