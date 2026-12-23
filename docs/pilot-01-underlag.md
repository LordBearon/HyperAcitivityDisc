# HyperActivityDisc · Migrerat underlag från PILOT-01 (revision 11)

Detta dokument bevarar källreferat (`SRC`), mätbara mål (`MAL`), mellanliggande användarkrav (`AKR`),
detaljerade utdrag för förkortade matrisnoder samt öppna förankringspunkter från den tidigare
HTM-matrisen (`docs/pilot-01/project.json`, revision 11). Den normativa krav- och leveransmodellen
ligger nu i `matrix/*.yaml` enligt [metod v0.6.5](AI-driven_krav-_och_leveransstyrning_v0.6.5.md).

## Förankrade beslut efter migrering (tidigare öppna i STATUS.md)

Följande historiska beslut finns i [arkitekturmatrisen](../matrix/03-arkitektur.yaml). Se aktuella beroenden där innan arbete påbörjas.

- **V22 · `IFK-002` (`BES-023`):** Godkänd — fullständig förhandsvalidering före byte + uttrycklig bekräftelse vid osparade ändringar.
- **V23 · `IFK-003` (`BES-024`):** Godkänd — 100 % offline-drift inkl. SVG- och PowerPoint-export utan externa anrop.
- **V24 · `FK-022` / `BR-002` (`BES-025`):** Godkänd — klippt periodutsnitt med bevarade originaldatum och exakt en rad i helplanens tabell.
- **V25 · Aktörsvarning på gemensam kalenderdag (`BES-026`):** Godkänd — visas vid varje gemensam kalenderdag (inkl. överlämningsdag) oberoende av beroenden, och kan slås av/på i både UI och export.
- **V26–V28 · Arkitektur, UI-design & direktmanipulering (`BES-027`, `BES-028`, `BES-029`):** `ARK-001`–`ARK-005` godkända; mörkt standardläge för UI och arbetsyta med toggle för light mode + offline tema-/typsnittsbank (`FK-025`); draggable aktiviteter i både årshjul och Gantt redan i `LEV-01` (`FK-024`).

## Källreferat (SRC-001–SRC-017)

### SRC-001 · Produktidé 22 december 2026

HyperActivityDisc ska presentera aktiviteter i årshjul för helår, enskilda Q1–Q4 och upp till två år samtidigt. Visa aktuellt datum, parallella spår och aktörer. Bryt ut beroenden och delaktiviteter. Gantt för år, kvartal och månader.

### SRC-002 · Användning och sparande

En enda fil öppnas i webbläsare utan installation. Återställ tidigare arbete från nedladdad fil, exempelvis JSON. Lagring i localStorage endast efter eget val.

### SRC-003 · Projektets startpunkt

README.md på fbcc8269c61fe65ce8e994753294206b73d27069 bekräftar årshjulsplanering med flera spår i installationsfri enfilsapp.

### SRC-004 · Arbetsgruppens prioritering och export

Arbetsgruppen behöver visualisera planen som stöd för prioritering. Årshjul, tabell med samtliga aktiviteter och Gantt ska alla kunna exporteras som SVG och PowerPoint.

### SRC-005 · Redigering och spår

Skapa och redigera i appen samt läsa in sparad plan. Spår namnges fritt. Aktörer knyts till aktiviteterna.

### SRC-006 · Beslutsrunda 1

Produktägaren valde V1 B, V2 B och V3 C den 22 december 2026.

### SRC-007 · Beslutsrunda 2

V4–V6. Verktyget är främst visuellt. Uppmärksamma överlapp och fel ordning vid beroenden. En nivå delaktiviteter. Separat valbar varning när en aktör deltar i samtidiga aktiviteter eftersom längre projekt kan pågå parallellt.

### SRC-008 · Beslutsrunda 3

V7–V9. Håll aktörshanteringen enkel med få klick och en gemensam inställning. Aktiviteter i samma spår kan behöva överlappa. Prioritet hög, normal, låg eller ej angiven.

### SRC-009 · Precisering av V8

Parallella bågar inom samma aktörslane i årshjulet.

### SRC-010 · Användning och omfattning

V10. Kommunikationsverktyg för både eget arbete och gemensamma möten. Normalt 5–10 spår och upp till 50 aktiviteter.

### SRC-011 · Läsbar översikt och visuell fördjupning

V11. Namn där de ryms, annars nummer med matchande lista. Vid månadsklick eller zoom ska täta aktiviteter kunna säras visuellt med tydlig koppling till ursprunget.

### SRC-012 · Sparval

V12. JSON som standard. Aktivering av lokal lagring för den aktuella sessionen och möjlighet att radera den lokala kopian.

### SRC-013 · Återstart och gemensam aktivitet

V13. Erbjud öppning eller radering utan att visa innehållet. V14. En gemensam aktivitetsbåge kan löpa över intilliggande aktörsspår. Hjälp annars användaren att växla.

### SRC-014 · Första delens omfattning

V15. Samtliga tre alternativ valdes. Grundflöde med JSON, SVG av årshjulet och Gantt ska alla ingå från början.

### SRC-015 · Omfattning och överlämningar

V16 helår först. V17 rekommendationen om beroenden och datumvarningar direkt, delar senare. Visa en linje från slut till start för överlämningar mellan arbetsgrupper eller förberedelse och fortsättning efter paus inom samma spår.

### SRC-016 · Visning av samma aktivitet

V18. Produktägaren delegerar valet med tydlighet, utseende och enkelhet som grund.

### SRC-017 · Val för samband, datum och lagring

V19 linjer i årshjul och Gantt med eget val vid export. V20 byte samma dag utan datumvarning. V21 nytt lagringsval vid öppning, omladdning och planbyte.

## Mätbara mål (MAL-001–MAL-008)

<a id="mal-001"></a>
### MAL-001 · Rätt period och datum

Jämför deltagarens svar med facit för helår, varje kvartal, två år i hjulet och år, kvartal, månad i Gantt. Föreslagen nivå är rätt period och korrekt placering av idag i samtliga fall, även när idag ligger utanför perioden.

- **Mätmetod:** Basvärde okänt. Mät enligt beskrivningen vid första användarprov och upprepa efter första verkliga planeringstillfället.

<a id="mal-002"></a>
### MAL-002 · Inga missade parallella aktiviteter

Jämför varje pågående aktivitets kombination av aktivitets-ID, spår och aktör med facit för vald dag. Räkna saknade, extra och felkopplade relationer. Förslag är noll fel. Två aktiviteter vars aktörer bytt plats ska ge två felkopplade aktiviteter.

- **Mätmetod:** Basvärde okänt. Mät enligt beskrivningen vid första användarprov och upprepa efter första verkliga planeringstillfället.

<a id="mal-003"></a>
### MAL-003 · Rätt tolkning av samband

Visa en aktivitet som har både en delaktivitet och ett externt förvillkor i planen. Låt deltagaren identifiera båda och ange riktningen. Förslag är två korrekta svar utan sammanblandning.

- **Mätmetod:** Basvärde okänt. Mät enligt beskrivningen vid första användarprov och upprepa efter första verkliga planeringstillfället.

<a id="mal-004"></a>
### MAL-004 · Återuppta utan ofrivillig lagring

Öppna filen utan installation, spara en plan, stäng och återläs i ny session. Jämför innehåll och kontrollera appens beständiga lagring före och efter aktivt val. Förslag är noll förlorade uppgifter och noll beständiga planposter utan medgivande.

- **Mätmetod:** Basvärde okänt. Mät enligt beskrivningen vid första användarprov och upprepa efter första verkliga planeringstillfället.

<a id="mal-005"></a>
### MAL-005 · Motivera vad som ska ske först

Gruppen kan välja vad som behöver ske först, förklara hur samtidighet och en gemensam aktör påverkar valet och respektera ett uttryckligt beroende. En registrerad prioritet ensam visar inte att målet nåtts.

- **Mätmetod:** Förslag till validering vid första grupprovet och efter första egna planeringsperioden. Basvärde okänt. A 1–10 maj och B 5–15 maj delar aktör X. A måste föregå B. Be gruppen ange ordning, överlapp, berörd aktör och följd för B. Facit är A före B, 5–10 maj, X och att B:s start behöver omprövas. Kräv fyra rätt av fyra och kontrollera att gruppens egna prioriteringar kan anges och återges för rätt aktivitet. Byt beroenderiktning i ett motfall. Ordningen ska då vändas. Mät tid och extra underlag separat. Ingen automatisk datumflytt eller bestämd prioritetsskala ingår i facit.
- **Mållogik (hadGoalLogic):** ``

<a id="mal-006"></a>
### MAL-006 · Användbara mötesunderlag

Öppna alla sex kombinationer av vy och format utanför appen. Jämför datum, etiketter och aktiviteter med källplanen vid avsedd visningsstorlek. Föreslagen nivå är sex läsbara utfall utan bortfall. Tabellen ska omfatta hela planen även om hjulet visar ett kvartal.

- **Mätmetod:** Basvärde okänt. Mät enligt beskrivningen vid första användarprov och upprepa efter första verkliga planeringstillfället.

<a id="mal-007"></a>
### MAL-007 · Redigera från två startlägen

Låt en deltagare skapa och ändra en aktivitet från tom plan och sedan ändra den efter återläsning. Kontrollera namn, datum, spår och aktörer mot avsett resultat i båda fallen. Förslag är två korrekta utfall utan externt verktyg.

- **Mätmetod:** Basvärde okänt. Mät enligt beskrivningen vid första användarprov och upprepa efter första verkliga planeringstillfället.

<a id="mal-008"></a>
### MAL-008 · Samma plan fungerar enskilt och gemensamt

Låt en person reda ut ett tätt månadsavsnitt och en annan identifiera samma aktiviteter från översikten utan muntlig vägledning. Föreslagen nivå är rätt namn, tid och spår för samtliga valda aktiviteter.

- **Mätmetod:** Basvärde okänt. Jämför identifierade aktiviteter med facit vid första enskilda prov och nästa presentation.

## Användarkrav från PILOT-01 (AKR-001–AKR-008)

- **AKR-001 · Växla tidsperspektiv:** Arbetsgruppen ska kunna jämföra perioder och sätta dagens datum i relation till planen.
- **AKR-002 · Se samtidighet:** Gruppen ska kunna skilja överlappande aktiviteter och deras aktörer åt även inom ett spår.
- **AKR-003 · Följa samband:** Gruppen ska kunna bryta ut delaktiviteter och beroenden och förstå deras olika betydelse.
- **AKR-004 · Återuppta på egna villkor:** Planeraren ska kunna använda och återställa planen utan installation eller krav på beständig webbläsarlagring.
- **AKR-005 · Dokumentera prioritering:** Gruppen ska kunna jämföra aktiviteter och registrera sitt prioriteringsbeslut på respektive aktivitet.
- **AKR-006 · Använda underlag utanför appen:** Mötesledaren ska kunna ta med samtliga tre representationer till SVG och PowerPoint.
- **AKR-007 · Förvalta planen:** Planeraren ska kunna skapa och ändra aktiviteter direkt i en tom eller återläst plan.
- **AKR-008 · Förbereda och förklara i samma plan:** Planeraren ska kunna granska täta aktiviteter på egen hand och återgå till en översikt som kan förstås utan interaktion.

## Omfattningsbeslut BES-016 (hadScope)

- {'code': 'FK-004', 'part': 'Skapa och ändra'}
- {'code': 'FK-007', 'part': 'Prioritera'}
- {'code': 'FK-001', 'part': 'Granska årshjul'}
- {'code': 'FK-008', 'part': 'Återuppta via JSON'}
- {'code': 'FK-011', 'part': 'Endast årshjulet är uttryckligen valt för SVG i denna del'}
- {'code': 'FK-002', 'part': 'Gantt för helår'}

## Fullständiga texter för sammanfattade matrisnoder

<a id="fk-009"></a>
### FK-009 · Välja och ta bort lokal kopia

Användaren kan slå på lokalt sparande för den aktuella sessionen. Efter aktivering och en ändring ska den senast lokalt sparade planen kunna öppnas vid nästa start. Vid öppning, omladdning och planbyte är automatiskt sparande avstängt. Om en kopia finns erbjuds öppna eller radera utan att namn eller innehåll visas innan öppning. Att öppna kopian återaktiverar inte sparandet. Efter radering kan kopian inte öppnas eller erbjudas vid nästa start. En tidigare nedladdad fil påverkas inte.

<a id="tf-039"></a>
### TF-039 · Skilja två typer av varning

X i två samtidiga arbeten i olika spår. Växla aktörsvarning, lägg till överlappande beroende, stäng av varningen och prova även samma spår utan gemensam aktör. Låt även X lämna över 10 maj med ny start 10 respektive 11 maj. Aktörsvarning bara vid delad aktör och aktivt val. Datumvarning oberoende. Två bågar i samma spår och sparande tillåtet. Vid inkluderande kalenderdagar prövas 10 maj med endast aktörsvarning när den är på och 11 maj utan någon varning. Gemensam dag kräver bekräftad tolkning före bedömning.

<a id="tf-073"></a>
### TF-073 · Förklara en plan

Planerare och kollega, tät maj med beroendet A före B. Jämför Q1 och Q2 med idag 7 maj, fördjupa maj enskilt och återgå till översikten. Låt kollegan hitta rätt par i översikten och låt gruppen ange och ändra prioritet. Idag syns i båda lägena med markör endast i Q2. Samma urval efter återgång. Rätt överlapp, aktör och riktning kan återges utan extra lista utanför planen. Gruppens val kan läsas tillbaka.

## Historiska pilotavvikelser (stängda före migrering)

Under PILOT-01 (revision 1–11) registrerades och stängdes 16 metod- och dokumentavvikelser (`AVV-001`–`AVV-016`).
Fullständig historik finns bevarad i git-historiken på branchen `docs/pilot-01` (`docs/pilot-01/PILOT.md`).
