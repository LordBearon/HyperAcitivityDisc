# HyperActivityDisc · PILOT-01

Arbetsgruppen behöver se vad som händer samtidigt, vilka som berörs och vad som måste föregå annat för att kunna prioritera tillsammans. Huvudmålet är MAL-005. Hur gruppen gör i dag och vad som tar mest tid är ännu okänt.

## Läsordning

1. [Status och öppna beslut](STATUS.md)
2. [Projektkälla](project.json) · HTM requirements, schema 1, revision 5. Sök på code. Följ edges från sourceId till targetId eller bakåt. Endast denna fil styr sakuppgifterna. Orkestratorn ansvarar för återföring.
3. [Pilotprotokoll](PILOT.md)

## Behovsvy · härledd ur revision 5

| Källa | Behov | Föreslagen uppföljning |
|---|---|---|
| SRC-001, SRC-003 | BEH-001 · Orientera sig i tid | MAL-001 · Rätt period och datum |
| SRC-001, SRC-003, SRC-005 | BEH-002 · Förstå samtidighet och ansvar | MAL-002 · Inga missade parallella aktiviteter |
| SRC-001 | BEH-003 · Förklara en aktivitets sammanhang | MAL-003 · Rätt tolkning av samband |
| SRC-002, SRC-003 | BEH-004 · Behålla kontroll över planen | MAL-004 · Återuppta utan ofrivillig lagring |
| SRC-004, SRC-001 | BEH-005 · Prioritera tillsammans | MAL-005 · Motiverad prioritering |
| SRC-004 | BEH-006 · Ta med planen till mötet | MAL-006 · Användbara mötesunderlag |
| SRC-005 | BEH-007 · Underhålla arbetsgruppens plan | MAL-007 · Redigera från två startlägen |

Alla mätgränser är förslag. Basvärden saknas. Föreslagen mätning sker vid första användarprov och efter första verkliga planeringstillfället. Approved gäller enskilda produktbeslut. Härledda krav är utkast. Critical föreslås för skydd av arbete, sparfil, frivillig lagring och installationsfrihet. High är preliminärt för övriga krav. Leverans och obligatoriskhet återstår.

## Beslut och krav · P2

- **BES-001 · V1 B · Manuell prioritering** — Gruppen ska själv kunna ange prioritet per aktivitet vid visuell jämförelse. Automatisk konfliktanalys av resurser ingår inte i detta beslut.
- **BES-002 · V2 B · Redigerbar tabell** — Exportera hjul och Gantt som skalbara bilder i PowerPoint och aktivitetstabellen som redigerbar tabell. Helt redigerbara diagramformer krävs inte.
- **BES-003 · V3 C · Jämförelse och kontinuitet** — Två årshjul för jämförelse och ett sammanhängande Gantt över 24 månader för förlopp över årsskiftet.
- **BES-004 · V4 · Visa avvikande datum** — Markera överlapp eller omvänd ordning vid ett angivet beroende. Gruppen bedömer själv om planen behöver ändras. Ingen automatisk omplanering eller blockering på grund av markeringen.
- **BES-005 · V5 · En nivå** — En huvudaktivitet kan ha flera direkta delaktiviteter. Dessa kan inte i sin tur ha egna delaktiviteter.
- **BES-006 · V6 · Valbar aktörsvarning** — Låt användaren visa eller dölja en separat varning om samma aktör deltar i samtidiga aktiviteter. Parallella projekt är tillåtna. Varningen innebär ingen bedömning av kapacitet.
- **BES-007 · V7 · Gemensam inställning** — Flera aktörer ska kunna anges utan obligatoriska rollval per aktivitet. Hantera gemensamt arbetssätt via meny eller inställningar. Exakta rollalternativ är öppna.
- **BES-008 · V8 · Tillåt överlapp inom spår** — Flera aktiviteter i samma spår får pågå samtidigt. Spåret medför inget krav på tidsföljd. Gränsfallet med byte samma dag vid ett uttryckligt beroende är ännu öppet.
- **BES-009 · V9 · Fyra prioritetsval** — Använd Hög, Normal, Låg eller Ej angiven. Ej angiven är skilt från Normal.
- **BES-010 · V8 · Parallella bågar i aktörsspåret** — Årshjulet visar överlappande aktiviteter i samma aktörsspår som parallella bågar inom det spåret. Beslutet gäller årshjulet och lämnar Gantts utformning öppen.

| ID | Krav | Härlett från | Status |
|---|---|---|---|
| AKR-001 | Växla tidsperspektiv | MAL-001 | Utkast |
| AKR-002 | Se samtidighet | MAL-002 | Utkast |
| AKR-003 | Följa samband | MAL-003 | Utkast |
| AKR-004 | Återuppta på egna villkor | MAL-004 | Utkast |
| AKR-005 | Dokumentera prioritering | MAL-005, BES-001 | Utkast |
| AKR-006 | Använda underlag utanför appen | MAL-006 | Utkast |
| AKR-007 | Förvalta planen | MAL-007 | Utkast |
| FK-001 | Årshjul | AKR-001, BES-003 | Utkast |
| FK-002 | Gantt | AKR-001, BES-003 | Utkast |
| FK-003 | Dagens datum | AKR-001 | Utkast |
| FK-004 | Aktiviteter och spår | AKR-002, AKR-007, BES-007, BES-008 | Utkast |
| FK-005 | Delaktiviteter | AKR-003, BES-005 | Utkast |
| FK-006 | Beroenden | AKR-003, BES-004 | Utkast |
| FK-007 | Prioritet | AKR-005, AKR-007, BES-009 | Utkast |
| FK-008 | Sparfil | AKR-004, AKR-007, FK-007, FK-004, FK-005, FK-006 | Utkast |
| FK-009 | Lokal lagring | AKR-004 | Utkast |
| FK-010 | Komplett aktivitetstabell | AKR-006 | Utkast |
| FK-011 | SVG | AKR-006, FK-010, FK-001, FK-002, IFK-004, FK-015 | Utkast |
| FK-012 | PowerPoint | AKR-006, FK-010, BES-002, FK-001, FK-002, IFK-004, FK-015 | Utkast |
| IFK-001 | Installationsfri användning | AKR-004 | Utkast |
| BR-001 | Aktivt val för lagring | AKR-004, FK-009 | Utkast |
| IFK-002 | Bevara pågående arbete | AKR-004, FK-008 | Förslag |
| IFK-003 | Lokal behandling | AKR-004, AKR-006 | Förslag |
| BR-002 | En aktivitet över periodgräns | AKR-001, AKR-006, FK-001, FK-002, FK-010 | Förslag |
| FK-013 | Samtidighet för en aktör | BES-006, AKR-002, FK-004 | Utkast |
| BR-003 | Varningar är rådgivande | FK-013, FK-006, BES-004, BES-006 | Utkast |
| FK-014 | Gemensamt aktörsval | BES-007, AKR-007 | Utkast |
| IFK-004 | Läsbara överlapp | BES-008, AKR-002, FK-001, FK-002 | Utkast |
| FK-015 | Parallella aktivitetsbågar | BES-010, IFK-004, FK-001 | Utkast |

### Prövning av målvägar

- Prioritering kräver både överblick, förståelse av samband och möjlighet att ange prioritet. Enbart visning räcker inte. Gruppen avgör vad som går först.
- Båda tvåårsvyerna behövs. Hjul stödjer jämförelse och Gantt visar kontinuitet. Pröva 20 december–10 januari som en enda aktivitet i tabellen.
- Båda exportformaten krävs för alla tre underlag. Vid trängsel i PowerPoint föreslås flera bilder med upprepade tabellrubriker för att undvika bortfall.
- Återupptagning kan ske via fil eller efter aktivt val via lokal lagring. Filvägen måste fungera även när lokal lagring saknas. Båda funktionerna ingår.
- Alla krav saknar ännu Task. Leveransindelning, prov och uppgifter följer i P3–P6.

### V4–V9 · scenarier att pröva

A pågår 1–10 maj. B pågår 5–15 maj om inget annat anges. A → B betyder att A ska föregå B. Besluten avser vad som visas i appen. Varningar i exporter är ännu inte specificerade.

| Situation | Datumvarning | Aktörsvarning |
|---|---|---|
| Olika aktörer, inget beroende | Nej | Nej |
| Samma aktör, inget beroende | Nej | Bara om påslagen |
| Olika aktörer, A → B | Överlapp | Nej |
| Samma aktör, A → B | Överlapp även med aktörsvarning av | Bara om påslagen |
| A → B, B pågår 20–25 april | Fel ordning trots att datumen inte överlappar | Nej |

Pröva även samtliga fall i ett och samma spår. Båda aktiviteterna ska gå att urskilja. I samma aktörsspår i årshjulet ska A och B synas som två parallella bågar under 5–10 maj, även med aktörsvarningen avstängd. Bågarna behåller respektive start- och slutdatum. Kontrollera även att båda syns i årshjulets SVG- och PowerPoint-export. Parallella rader i Gantt är fortfarande ett förslag.

Kontrollera vid återläsning att Ej angiven inte blivit Normal. Pröva även att ett gemensamt menyval för aktörer får genomslag utan upprepade dialoger.

Samtliga planer kan sparas utan att något datum flyttas. En huvudaktivitet kan innehålla flera delaktiviteter på samma nivå. Att två aktiviteter har en förälder gemensamt anger ingen inbördes tidsordning.

## Systemgräns

Arbetsgruppen står för innehåll och prioriteringsbeslut. Appen ska möjliggöra redigering, visualisering, sparande, återläsning och export. Webbläsaren hanterar filval och frivillig lokal lagring. Mottagande program behöver kunna visa exporterna. GitHub innehåller projektunderlag. Verkliga verksamhetsplaner hör inte hemma i det publika repot.

## Styrning

PILOT-01 · Följeorder för Chat v0.3 följd av AI-driven krav- och leveransstyrning v0.3, daterad 22 december 2026. Bifogade original används oförändrade. Produktägaren beslutar om vägval och tilldelning. Mandatet gäller utredning och dokumentation fram till beslut före utveckling. Ingen produktkod, prototyp, merge eller publicering.
