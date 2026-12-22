# HyperActivityDisc · PILOT-01

Arbetsgruppen behöver se vad som händer samtidigt, vilka som berörs och vad som måste föregå annat för att kunna prioritera tillsammans. Huvudmålet är MAL-005. Hur gruppen gör i dag och vad som tar mest tid är ännu okänt.

## Läsordning

1. [Status och öppna beslut](STATUS.md)
2. [Projektkälla](project.json) · HTM requirements, schema 1, revision 1. Sök på code. Följ edges från sourceId till targetId eller bakåt. Endast denna fil styr sakuppgifterna. Orkestratorn ansvarar för återföring.
3. [Pilotprotokoll](PILOT.md)

## Behovsvy · härledd ur revision 1

| Källa | Behov | Föreslagen uppföljning |
|---|---|---|
| SRC-001, SRC-003 | BEH-001 · Orientera sig i tid | MAL-001 · Rätt period och datum |
| SRC-001, SRC-003, SRC-005 | BEH-002 · Förstå samtidighet och ansvar | MAL-002 · Inga missade parallella aktiviteter |
| SRC-001 | BEH-003 · Förklara en aktivitets sammanhang | MAL-003 · Rätt tolkning av samband |
| SRC-002, SRC-003 | BEH-004 · Behålla kontroll över planen | MAL-004 · Återuppta utan ofrivillig lagring |
| SRC-004, SRC-001 | BEH-005 · Prioritera tillsammans | MAL-005 · Motiverad prioritering |
| SRC-004 | BEH-006 · Ta med planen till mötet | MAL-006 · Användbara mötesunderlag |
| SRC-005 | BEH-007 · Underhålla arbetsgruppens plan | MAL-007 · Redigera från två startlägen |

Alla mätgränser är förslag. Basvärden saknas. Föreslagen mätning sker vid första användarprov och efter första verkliga planeringstillfället. Draft anger arbetsstatus. High är tills vidare samma standardvärde för alla poster. Prioritet, obligatoriskhet och leveransindelning beslutas senare.

## Systemgräns

Arbetsgruppen står för innehåll och prioriteringsbeslut. Appen ska möjliggöra redigering, visualisering, sparande, återläsning och export. Webbläsaren hanterar filval och frivillig lokal lagring. Mottagande program behöver kunna visa exporterna. GitHub innehåller projektunderlag. Verkliga verksamhetsplaner hör inte hemma i det publika repot.

## Styrning

PILOT-01 · Följeorder för Chat v0.3 följd av AI-driven krav- och leveransstyrning v0.3, daterad 22 december 2026. Bifogade original används oförändrade. Produktägaren beslutar om vägval och tilldelning. Mandatet gäller utredning och dokumentation fram till beslut före utveckling. Ingen produktkod, prototyp, merge eller publicering.
