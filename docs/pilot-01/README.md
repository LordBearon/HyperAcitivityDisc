# HyperActivityDisc · PILOT-01

HyperActivityDisc ska hjälpa en person att förbereda och förklara en plan och ge gruppen en gemensam grund för prioritering. MAL-008 gäller kommunikation och MAL-005 gäller prioriteringsbeslut. Nuvarande arbetssätt och tidsåtgång är okända.

**P2 · revision 7** · [Granskning och metodfynd](PILOT.md#p2-revision-7)

## Läsordning

1. [Status och öppna beslut](STATUS.md)
2. [Projektkälla](project.json) · HTM requirements, schema 1, revision 7. Sök på code. Följ edges från sourceId till targetId eller bakåt. Endast denna fil styr sakuppgifterna. Orkestratorn ansvarar för återföring.
3. [Pilotprotokoll](PILOT.md)

## Behovsvy · härledd ur revision 7

| Källa | Behov | Föreslagen uppföljning |
|---|---|---|
| SRC-001, SRC-003 | BEH-001 · Orientera sig i tid | MAL-001 · Rätt period och datum |
| SRC-001, SRC-003, SRC-005 | BEH-002 · Förstå samtidighet och ansvar | MAL-002 · Inga missade parallella aktiviteter |
| SRC-001 | BEH-003 · Förklara en aktivitets sammanhang | MAL-003 · Rätt tolkning av samband |
| SRC-002, SRC-003 | BEH-004 · Behålla kontroll över planen | MAL-004 · Återuppta utan ofrivillig lagring |
| SRC-004, SRC-001 | BEH-005 · Prioritera tillsammans | MAL-005 · Motiverad prioritering |
| SRC-004 | BEH-006 · Ta med planen till mötet | MAL-006 · Användbara mötesunderlag |
| SRC-005 | BEH-007 · Underhålla arbetsgruppens plan | MAL-007 · Redigera från två startlägen |
| SRC-010, SRC-011 | BEH-008 · Förbereda och kommunicera planen | MAL-008 · Samma plan fungerar enskilt och gemensamt |

Provprofilen är beslutad. Övriga mätgränser är förslag. Basvärden saknas. Föreslagen mätning sker vid första användarprov och efter första verkliga planeringstillfället. Approved gäller enskilda produktbeslut. Härledda krav är utkast. Critical föreslås för skydd av arbete, sparfil, frivillig lagring och installationsfrihet. High är preliminärt för övriga krav. Leveransindelningen är ett förslag. Obligatoriskhet per del återstår.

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
- **BES-011 · V10 · Eget arbete och kommunikation** — Utgå från 5–10 spår och upp till 50 aktiviteter som provprofil för både eget arbete och presentation. Ingen hård maxgräns eller beslutad gräns för samtidighet.
- **BES-012 · V11 · Översikt och fördjupning** — Visa namn där de ryms, annars nummer med matchande lista. Vid månadsklick eller zoom ska täta aktiviteter kunna skiljas åt med synlig förankring i hjulet. Exakt rörelse och utformning är öppna.
- **BES-013 · V12 · JSON och frivillig lokal kopia** — JSON är ordinarie sparfil. Tillåt aktivering av lokal lagring för den aktuella sessionen. En ny session börjar med automatisk lagring avstängd. Erbjud radering av lokal kopia.
- **BES-014 · V13 · Neutral återstart** — Erbjud öppning eller radering av lokal kopia utan att visa planens namn eller innehåll före val. Automatisk lagring förblir av tills den aktiveras igen.
- **BES-015 · V14 · Gemensam aktivitet** — För två intilliggande aktörsspår ska det gå att visa en gemensam aktivitetsbåge över båda. För åtskilda spår ska användaren kunna växla. Exakt växling är öppen.
- **BES-016 · V15 · Första omfattning** — Första delen ska omfatta skapa, prioritera, granska årshjul och återuppta via JSON. Dessutom ingår SVG-export av årshjulet samt en Ganttvy. Vilka Ganttperioder som ingår är öppet. V15 avgör inte när SVG-export av Gantt eller tabell ska levereras.

| ID | Krav | Ingående länkar¹ | Status |
|---|---|---|---|
| AKR-001 | Växla tidsperspektiv | MAL-001, MAL-005 | Utkast |
| AKR-002 | Se samtidighet | MAL-002, MAL-005 | Utkast |
| AKR-003 | Följa samband | MAL-003, MAL-005 | Utkast |
| AKR-004 | Återuppta på egna villkor | MAL-004 | Utkast |
| AKR-005 | Dokumentera prioritering | MAL-005, BES-001 | Utkast |
| AKR-006 | Använda underlag utanför appen | MAL-006 | Utkast |
| AKR-007 | Förvalta planen | MAL-007 | Utkast |
| FK-001 | Årshjul | AKR-001, BES-003 | Utkast |
| FK-002 | Gantt | AKR-001, BES-003 | Utkast |
| FK-003 | Dagens datum | AKR-001 | Utkast |
| FK-004 | Aktiviteter och spår | AKR-002, AKR-007, BES-007, BES-008 | Utkast |
| FK-005 | Delaktiviteter | AKR-003, BES-005 (S) | Utkast |
| FK-006 | Beroenden | AKR-003, BES-004 | Utkast |
| FK-007 | Prioritet | AKR-005, AKR-007, BES-009 (S) | Utkast |
| FK-008 | Sparfil | AKR-004, AKR-007, FK-007, FK-004, FK-005, FK-006, BES-013 | Utkast |
| FK-009 | Välja och ta bort lokal kopia | AKR-004, BES-013, BES-014 | Utkast |
| FK-010 | Komplett aktivitetstabell | AKR-006 | Utkast |
| FK-011 | SVG | AKR-006, FK-010, FK-001, FK-002, IFK-004, FK-015, FK-016, FK-018 | Utkast |
| FK-012 | PowerPoint | AKR-006, FK-010, BES-002 (S), FK-001, FK-002, IFK-004, FK-015, FK-016, FK-018 | Utkast |
| IFK-001 | Installationsfri användning | AKR-004 | Utkast |
| BR-001 | Aktivt val för lagring | AKR-004, FK-009, BES-013 | Utkast |
| IFK-002 | Bevara pågående arbete | AKR-004, FK-008 | Förslag |
| IFK-003 | Lokal behandling | AKR-004, AKR-006 | Förslag |
| BR-002 | En aktivitet över periodgräns | AKR-001, AKR-006, FK-001, FK-002, FK-010 | Förslag |
| FK-013 | Samtidighet för en aktör | BES-006, AKR-002, FK-004 | Utkast |
| BR-003 | Varningar är rådgivande | FK-013, FK-006, BES-004, BES-006 | Utkast |
| FK-014 | Gemensamt aktörsval | BES-007, AKR-007 | Utkast |
| IFK-004 | Identifiera samtidiga aktiviteter | BES-008, AKR-002, FK-001, FK-002 | Utkast |
| FK-015 | Parallella bågar inom ett aktörsspår | BES-010 (S), IFK-004, FK-001 | Utkast |
| AKR-008 | Förbereda och förklara i samma plan | MAL-008, BES-011, BES-012 | Utkast |
| FK-016 | Namn och numrerad lista | AKR-008, BES-012 | Utkast |
| FK-017 | Fokusera en månad | AKR-008, BES-012, FK-015 | Utkast |
| IFK-005 | Läsbar plan i normal omfattning | BES-011, AKR-008 | Utkast |
| FK-018 | Gemensam aktivitet i årshjulet | BES-015, AKR-002 | Utkast |

¹ Länkarna anger ursprung (Derives), utom de fyra märkta med (S) där raden är avsedd att uppfylla hela villkoret (Satisfies). Markeringen anger relationstyp, inte verifiering.

### Prövning av målvägar

- Prioritering kräver både överblick, förståelse av samband och möjlighet att ange prioritet. Enbart visning räcker inte. Gruppen avgör vad som går först.
- Båda tvåårsvyerna behövs. Hjul stödjer jämförelse och Gantt visar kontinuitet. Pröva 20 december–10 januari som en enda aktivitet i tabellen.
- Båda exportformaten krävs för alla tre underlag. Vid trängsel i PowerPoint föreslås flera bilder med upprepade tabellrubriker för att undvika bortfall.
- Återupptagning kan ske via fil eller efter aktivt val via lokal lagring. Filvägen måste fungera även när lokal lagring saknas. Båda funktionerna ingår.
- Alla krav saknar ännu Task. Prov och uppgifter följer i P5–P6.

## MAL-005 · prioritera med hjälp av planen

Gruppen kan välja vad som behöver ske först, förklara hur samtidighet och en gemensam aktör påverkar valet och respektera ett uttryckligt beroende. En registrerad prioritet ensam visar inte att målet nåtts.

| Förmåga i prioriteringsprovet | Väg från MAL-005 | Villkor |
|---|---|---|
| Jämför tidsintervall | AKR-001 → FK-001 eller FK-002 | Minst en vy i just detta prov |
| Hitta gemensam aktör och samtidighet | AKR-002 → FK-004 | Krävs |
| Skilj aktiviteterna åt | AKR-002 → IFK-004 | Krävs |
| Läs beroendets riktning | AKR-003 → FK-006 | Krävs |
| Ange och läs tillbaka prioritet | AKR-005 → FK-007 | Krävs |

Förslag till validering vid första grupprovet och efter första egna planeringsperioden. Basvärde okänt. A 1–10 maj och B 5–15 maj delar aktör X. A måste föregå B. Be gruppen ange ordning, överlapp, berörd aktör och följd för B. Facit är A före B, 5–10 maj, X och att B:s start behöver omprövas. Kräv fyra rätt av fyra och kontrollera att gruppens egna prioriteringar kan anges och återges för rätt aktivitet. Byt beroenderiktning i ett motfall. Ordningen ska då vändas. Mät tid och extra underlag separat. Ingen automatisk datumflytt eller bestämd prioritetsskala ingår i facit.

En valbar aktörsvarning får vara avstängd. Den ersätter inte uppgifter om aktörer. P2 granskar om rätt krav finns. Utfallet mäts senare med en användargrupp.

## Avgränsning före P3

Första delen ska omfatta skapa, prioritera, granska årshjul och återuppta via JSON. Dessutom ingår SVG-export av årshjulet samt en Ganttvy. Vilka Ganttperioder som ingår är öppet. V15 avgör inte när SVG-export av Gantt eller tabell ska levereras. Urvalet finns i BES-016.hadScope. Det är ett minimikrav på innehåll. Planeringsordning och arbetsuppgifter är ännu öppna.

En aktivitet i två intilliggande aktörsspår kan visas med en gemensam båge (FK-018). Två olika samtidiga aktiviteter i samma aktörsspår kräver separata parallella bågar (FK-015). Den ena regeln får inte dölja den andra.

### Förslag till visuell fördjupning · FK-017

När användaren väljer maj ligger årshjulet kvar. De täta etiketterna flyttas ut i läsordning. Varje etikett får en tunn linje till sin ursprungliga båge. Bågens datum och spår ligger stilla. Vid återgång samlas etiketterna igen. Föreslå också direkt växling utan rörelse. Den statiska exporten ska gå att läsa med nummer och lista.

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

Planeraren och arbetsgruppen står för innehåll och prioriteringsbeslut. Appen ska möjliggöra redigering, visualisering, sparande, återläsning och export. Webbläsaren hanterar filval och frivillig lokal lagring. Mottagande program behöver kunna visa exporterna. GitHub innehåller projektunderlag. Verkliga verksamhetsplaner hör inte hemma i det publika repot.

## Styrning

PILOT-01 · Följeorder för Chat v0.3 följd av AI-driven krav- och leveransstyrning v0.3, daterad 22 december 2026. Bifogade original används oförändrade. Produktägaren beslutar om vägval och tilldelning. Mandatet gäller utredning och dokumentation fram till beslut före utveckling. Ingen produktkod, prototyp, merge eller publicering.
