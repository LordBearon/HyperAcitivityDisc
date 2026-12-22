# HyperActivityDisc · PILOT-01

HyperActivityDisc ska hjälpa en person att förbereda och förklara en plan och ge gruppen en gemensam grund för prioritering. MAL-008 gäller kommunikation och MAL-005 gäller prioriteringsbeslut. Nuvarande arbetssätt och tidsåtgång är okända.

**P3 · revision 8** · [Leveransvy](#plan) · [Krav med delar i båda leveranserna](#delar) · [Granskning](PILOT.md#p3)

## Läsordning

1. [Status och öppna beslut](STATUS.md)
2. [Projektkälla](project.json) · HTM requirements, schema 1, revision 8. Sök på code. Följ edges från sourceId till targetId eller bakåt. Endast denna fil styr sakuppgifterna. Orkestratorn ansvarar för återföring.
3. [Pilotprotokoll](PILOT.md)

<a id="plan"></a>

## Leveransvy · P3

Produktägaren äger omfattning och acceptans. Orkestratorn ansvarar för underlaget. Samtliga Stories och kriterier är förslag. G1 är inte bedömd. DEP, TF och T tillkommer i P4–P6. Inga uppgifter är tilldelade. Ordningen kan ändras utan att ID:n ändras.

V15 anger grundflöde, årshjul i SVG och Gantt. Första delen nedan föreslår också beroenden för att MAL-005 ska kunna prövas. Ganttperioder och växling mellan aktörer är ännu öppna.

- **EP-004 · Förvalta en egen plan** — Planeraren kan skapa, strukturera och återuppta samma plan.
- **EP-005 · Förstå och prioritera** — Gruppen kan jämföra tid, aktörer och samband och registrera sitt val.
- **EP-006 · Kommunicera utanför verktyget** — Mottagaren kan läsa underlaget och redigera PowerPoint-tabellen.

BEH/MAL visar nummerpar från direkta användarkrav, exempelvis 005/005 för BEH-005 och MAL-005. Delade förmågor kan även stödja fler mål. Tabellen länkar vidare till fulltext. Det gemensamma förslaget IFK-003 redovisas under tabellen.

| Ord | LEV / EP | Story och utfall | BEH/MAL | Krav utöver IFK-003 | AC |
|---:|---|---|---|---|---|
| 100 | LEV-004 / EP-004 | [US-010](#us-010) · Bygga en redigerbar plan | 007/007 | AKR-007, FK-004, IFK-001 | AC-024, AC-025 |
| 200 | LEV-004 / EP-005 | [US-011](#us-011) · Förklara en tät månad i årshjulet | 001/001, 002/002, 005/005, 008/008 | AKR-001, AKR-002, AKR-008, BR-002, FK-001, FK-003, FK-015, FK-016, FK-017, IFK-004, IFK-005 | AC-026, AC-027, AC-028, AC-029 |
| 300 | LEV-004 / EP-005 | [US-012](#us-012) · Kontrollera planen längs en tidsaxel | 001/001, 002/002, 005/005 | AKR-001, AKR-002, BR-002, FK-002, FK-003, IFK-004 | AC-030, AC-031 |
| 400 | LEV-004 / EP-005 | [US-013](#us-013) · Avgöra vad som behöver ske först | 002/002, 003/003, 005/005 | AKR-002, AKR-003, AKR-005, BR-003, FK-004, FK-006, FK-007, IFK-004 | AC-032, AC-033 |
| 500 | LEV-004 / EP-004 | [US-014](#us-014) · Fortsätta arbetet från en JSON-fil | 004/004, 007/007 | AKR-004, AKR-007, BR-001, FK-008, IFK-002 | AC-034, AC-035 |
| 600 | LEV-004 / EP-006 | [US-015](#us-015) · Dela ett läsbart årshjul | 006/006 | AKR-006, FK-011, FK-015, FK-016, IFK-005 | AC-036 |
| 700 | LEV-005 / EP-005 | [US-016](#us-016) · Följa en gemensam aktivitet mellan aktörer | 002/002, 005/005 | AKR-002, FK-004, FK-015, FK-018 | AC-037 |
| 710 | LEV-005 / EP-004 | [US-022](#us-022) · Anpassa aktörshanteringen för hela planen | 007/007 | AKR-007, FK-004, FK-014 | AC-038 |
| 720 | LEV-005 / EP-005 | [US-023](#us-023) · Undersöka samtidig medverkan | 002/002, 005/005 | AKR-002, BR-003, FK-006, FK-013, FK-015 | AC-039 |
| 800 | LEV-005 / EP-004 | [US-017](#us-017) · Bryta ut arbetet under en huvudaktivitet | 003/003, 005/005 | AKR-003, FK-005, FK-006, FK-008 | AC-040 |
| 900 | LEV-005 / EP-005 | [US-018](#us-018) · Jämföra år och följa ett årsskifte | 001/001, 005/005 | AKR-001, BR-002, FK-001, FK-002, FK-003 | AC-041, AC-042 |
| 1000 | LEV-005 / EP-004 | [US-019](#us-019) · Styra en lokal kopia | 004/004 | AKR-004, BR-001, FK-008, FK-009 | AC-043, AC-044 |
| 1100 | LEV-005 / EP-006 | [US-020](#us-020) · Dela tidsplanen som SVG | 006/006 | AKR-006, FK-011, IFK-004 | AC-045 |
| 1110 | LEV-005 / EP-006 | [US-024](#us-024) · Lämna ut en komplett aktivitetslista | 006/006 | AKR-006, BR-002, FK-010, FK-011 | AC-046 |
| 1120 | LEV-005 / EP-006 | [US-025](#us-025) · Dela ett hjul med gemensamma aktiviteter | 006/006 | AKR-006, FK-011, FK-016, FK-018 | AC-051 |
| 1200 | LEV-005 / EP-006 | [US-021](#us-021) · Presentera och bearbeta i PowerPoint | 006/006 | AKR-006, BR-002, FK-010, FK-012, FK-015, FK-016, FK-018, IFK-004, IFK-005 | AC-047, AC-048, AC-049, AC-052 |

- **AC-050 · LEV-004.** Förslag enligt IFK-003. Upprepa varje tillämpligt flöde i aktuell del utan nätanslutning. Samma planinnehåll och exporter ska kunna tas fram. Ingen planinformation överförs till externa tjänster.
- **AC-053 · LEV-005.** Förslag enligt IFK-003. Utan nät ska de tillkommande flödena inklusive samtliga exportformat ge samma innehåll. Ingen planinformation överförs till externa tjänster. Upprepa även tidigare lokala flöden efter utökning.

<a id="delar"></a>

### Krav som berör båda delarna

Varje cell visar endast direkta kriteriekopplingar. Samma ID betecknar ett enda kriterium. En senare koppling kan avse både en utökning och en regression av tidigare beteende. Ett godkänt kriterium skulle enbart styrka det angivna utfallet. För kravets helhet krävs alla tillämpliga delar och senare prov. Denna vy visar planerad täckning.

| Krav | LEV-004 | LEV-005 |
|---|---|---|
| AKR-001 · Växla tidsperspektiv | AC-026, AC-030 | AC-041, AC-042 |
| AKR-002 · Se samtidighet | AC-027, AC-031, AC-033 | AC-037, AC-039 |
| AKR-003 · Följa samband | AC-032 | AC-040 |
| AKR-004 · Återuppta på egna villkor | AC-034 | AC-043 |
| AKR-006 · Använda underlag utanför appen | AC-036 | AC-045, AC-046, AC-047, AC-048, AC-049, AC-051, AC-052 |
| AKR-007 · Förvalta planen | AC-024, AC-025, AC-034 | AC-038 |
| FK-001 · Årshjul | AC-026 | AC-041 |
| FK-002 · Gantt | AC-030 | AC-042 |
| FK-003 · Dagens datum | AC-026, AC-030 | AC-041, AC-042 |
| FK-004 · Aktiviteter och spår | AC-024, AC-025, AC-033 | AC-037, AC-038 |
| FK-006 · Beroenden | AC-032, AC-033 | AC-039, AC-040 |
| FK-008 · Sparfil | AC-034, AC-035 | AC-040, AC-044 |
| FK-011 · SVG | AC-036 | AC-045, AC-046, AC-051 |
| BR-001 · Aktivt val för lagring | AC-034 | AC-043, AC-044 |
| IFK-003 · Lokal behandling | AC-050 | AC-053 |
| BR-002 · En aktivitet över periodgräns | AC-026, AC-030 | AC-041, AC-042, AC-046, AC-049 |
| BR-003 · Varningar är rådgivande | AC-032, AC-033 | AC-039 |
| IFK-004 · Identifiera samtidiga aktiviteter | AC-027, AC-031, AC-033 | AC-045, AC-048 |
| FK-015 · Parallella bågar inom ett aktörsspår | AC-027, AC-036 | AC-037, AC-039, AC-047 |
| FK-016 · Namn och numrerad lista | AC-028, AC-036 | AC-047, AC-051 |
| IFK-005 · Läsbar plan i normal omfattning | AC-028, AC-029, AC-036 | AC-047 |

### LEV-004 · Egen plan och gemensam genomgång

Ett användbart första flöde enligt V15. Innehållet per krav framgår av kriterierna i denna del.

<a id="us-010"></a>

**US-010 · Bygga en redigerbar plan**

Planeraren öppnar filen, namnger spår och placerar aktiviteter i dem. Om en ändring avbryts kan arbetet fortsätta från senast bekräftade uppgifter.

- **AC-024 · Starta med tom plan** (AKR-007, FK-004, IFK-001) — Öppna en enda fil i webbläsaren utan installation. Skapa två fritt namngivna spår och två samtidiga aktiviteter i samma spår. Båda kan väljas var för sig.
- **AC-025 · Ändra en aktivitet** (AKR-007, FK-004) — Ange flera aktörer utan rolltvång. Ändra datum och aktör på A, avbryt och kontrollera att A och B är oförändrade. Bekräfta sedan ändringen. Endast A ändras.

<a id="us-011"></a>

**US-011 · Förklara en tät månad i årshjulet**

Planeraren går från helår till kvartal och fördjupar en månad. När etiketter trängs följer läsaren hänvisningarna eller öppnar månadens detaljer och återgår till samma urval.

- **AC-026 · År och kvartal** (AKR-001, BR-002, FK-001, FK-003) — Växla mellan helår och varje kvartal. 30 mars–2 april visas med rätt utsnitt i Q1 och Q2 och en gång i året. Med idag 7 maj syns markeringen i Q2. I Q1 framgår datumet utan felplacerad markering.
- **AC-027 · Skilja samtidiga bågar** (AKR-002, FK-015, IFK-004) — A 1–10 maj och B 5–15 maj visar parallella bågar 5–10 maj i samma aktörsspår utan extra spår. Den 7 maj kan båda identifieras med rätt namn, datum, spår, gemensam aktör X och var sin ytterligare aktör. Två omkastade aktörer ger två fel.
- **AC-028 · Läsa utan klick** (AKR-008, FK-016, IFK-005) — Med 50 aktiviteter på först 5 och sedan 10 spår kan alla identifieras utan klick. När namnet inte ryms leder ett unikt nummer till rätt fullständigt namn i listan.
- **AC-029 · Fördjupa och återgå** (AKR-008, FK-017, IFK-005) — Fokusera en tät maj via varje erbjuden väg, månadsklick eller zoom. För båda provstorlekarna går varje särad aktivitet att följa till rätt ursprungsbåge. Stäng fördjupningen. År, urval, datum och aktörer är oförändrade.

<a id="us-012"></a>

**US-012 · Kontrollera planen längs en tidsaxel**

Gruppen följer en aktivitet från hjulet till Gantt. Vid byte till en period utan träff kan den återgå till föregående period och hitta samma aktivitet.

- **AC-030 · Byta tidsskala** (AKR-001, BR-002, FK-002, FK-003) — Välj år, kvartal och månad. 30 mars–2 april har rätt synligt utsnitt och oförändrade grunddatum. Markera dagens position endast i en period som innehåller den. Vid tom period går det att återgå utan dataförlust.
- **AC-031 · Läsa samtidighet i Gantt** (AKR-002, IFK-004) — För A 1–10 maj och B 5–15 maj i samma spår med gemensam aktör X och var sin ytterligare aktör ska namn, tidsintervall, spår och aktörer gå att särskilja även i Gantt. Ett byte mellan vyerna får inte byta aktörerna eller skapa extra aktiviteter.

<a id="us-013"></a>

**US-013 · Avgöra vad som behöver ske först**

Gruppen jämför två samtidiga aktiviteter, granskar en angiven förutsättning och registrerar sitt val. Gruppen kan behålla datumen även när ordningen behöver diskuteras.

- **AC-032 · Följa ett beroende** (AKR-003, BR-003, FK-006) — Ange att A ska föregå B. Välj först A, sedan B. Rätt efterföljare respektive föregångare och riktning visas. Vid överlapp eller helt omvänd ordning syns en datumavvikelse även med olika aktörer. Korrekt åtskilda datum ger ingen avvikelse.
- **AC-033 · Sätta och ompröva prioritet** (AKR-002, AKR-005, BR-003, FK-004, FK-006, FK-007, IFK-004) — A 1–10 maj och B 5–15 maj delar aktör X och har var sin ytterligare aktör. A ska föregå B. Bekräfta att X visas på båda, att övriga aktörer hör till rätt aktivitet och att överlappet är 5–10 maj. När gruppen anger var sin prioritet syns rätt värde på rätt aktivitet. Prova Hög, Normal, Låg och återgång till Ej angiven. Normal förblir skilt från Ej angiven. Avbryt en ändring utan att förlora tidigare val. Inga datum flyttas och sparande tillåts.

<a id="us-014"></a>

**US-014 · Fortsätta arbetet från en JSON-fil**

Planeraren sparar, öppnar i en ny session och fortsätter redigera. Avbruten eller misslyckad inläsning ska lämna den pågående planen användbar.

- **AC-034 · Återläsa och redigera** (AKR-004, AKR-007, BR-001, FK-008) — Med lokal lagring avstängd, ladda ned JSON och läs in i ny session. Jämför namn, datum, spår, aktörer, alla fyra prioritetsvärden och beroenderiktning med originalet. Ändra A, spara igen och öppna på nytt. Ändringen består och B är oförändrad. Ingen beständig webbläsarkopia har skapats.
- **AC-035 · Återhämta avbruten import** (FK-008, IFK-002) — Med en osparad ändring, avbryt filval, välj en trasig fil och avböj ersättning med en giltig plan i separata försök. Efter varje försök är ändringen kvar. En giltig plan kan därefter läsas in efter bekräftelse.

<a id="us-015"></a>

**US-015 · Dela ett läsbart årshjul**

Planeraren tar med översikten som SVG. Om exporten avbryts kan användaren försöka igen från samma urval.

- **AC-036 · Fristående årshjul i SVG** (AKR-006, FK-011, FK-015, FK-016, IFK-005) — Öppna SVG utanför appen för helår och för valt kvartal. Vid 50 aktiviteter på 5 respektive 10 spår kan varje synlig aktivitet identifieras. Parallella bågar och hänvisningar till namn kan läsas utan klick. Avbruten export ändrar varken urval eller plan.

### LEV-005 · Fördjupning och fler presentationsformat

Kompletterar föregående del. Senare kriterier får inte räknas som levererade i första delen.

<a id="us-016"></a>

**US-016 · Följa en gemensam aktivitet mellan aktörer**

Planeraren granskar en aktivitet med två aktörer och växlar perspektiv. Vid återgång ska en gemensam aktivitet fortfarande kunna skiljas från två samtidiga arbeten.

- **AC-037 · Gemensam båge och växling** (AKR-002, FK-004, FK-015, FK-018) — För två intilliggande aktörsspår visas en sammanhängande båge. I åtskilda spår kan användaren växla mellan berörda aktörer utan att tilldela mellanliggande aktörer aktiviteten. Samma ID och datum består. En annan samtidig aktivitet förblir urskiljbar. Återgång lämnar ursprunglig spårordning intakt.

<a id="us-022"></a>

**US-022 · Anpassa aktörshanteringen för hela planen**

Planeraren väljer ett gemensamt arbetssätt. Vid avbrott består föregående inställning. Exakt val behöver förankras före G1.

- **AC-038 · Gemensamt aktörsval** (AKR-007, FK-004, FK-014) — Ändra en gemensam inställning för aktörshantering. Den slår igenom för två befintliga och en ny aktivitet utan separata omval. Återställ inställningen utan att förlora aktörskopplingar.

<a id="us-023"></a>

**US-023 · Undersöka samtidig medverkan**

Gruppen söker samtidiga åtaganden för en aktör. Om samtidigheten är avsiktlig kan gruppen dölja informationen och fortsätta utan att flytta aktiviteter.

- **AC-039 · Skilja två typer av varning** (AKR-002, BR-003, FK-006, FK-013, FK-015) — Visa och dölj samtidighetsvarning för X på två överlappande aktiviteter i olika spår utan beroende. Lägg till ett beroende. När aktörsvarningen stängs av är datumavvikelsen kvar. I samma spår syns båda bågarna oavsett inställning. Enbart gemensamt spår ger ingen varning. Sparande tillåts.

<a id="us-017"></a>

**US-017 · Bryta ut arbetet under en huvudaktivitet**

Planeraren visar och döljer delaktiviteter och öppnar samma struktur efter ett avbrott. Delar ska gå att skilja från förutsättningar.

- **AC-040 · En nivå med bibehållna samband** (AKR-003, FK-005, FK-006, FK-008) — Lägg två delar under A och ett separat beroende till B. Fäll ihop och öppna igen. Delarna syns under A utan att få inbördes beroende. En del kan inte själv få en del. Spara till JSON och återläs. Förälder, delar, datum och riktning mot B består.

<a id="us-018"></a>

**US-018 · Jämföra år och följa ett årsskifte**

Gruppen jämför två årshjul och följer ett förlopp över årsskiftet i Gantt. Vid återgång till ett år finns hela aktiviteten kvar.

- **AC-041 · Två årshjul** (AKR-001, BR-002, FK-001, FK-003) — 20 december–10 januari syns i båda årens hjul med rätt utsnitt. Bara hjulet som innehåller idag markerar dagens position. Återgång skapar ingen kopia.
- **AC-042 · Sammanhängande 24 månader** (AKR-001, BR-002, FK-002, FK-003) — Aktiviteten 20 december–10 januari visas som ett obrutet intervall på en sammanhängande 24-månadersaxel. Dagens datum har högst en tidsposition. Återgång till månad ändrar inte aktivitetens datum.

<a id="us-019"></a>

**US-019 · Styra en lokal kopia**

Planeraren väljer lokalt sparande, avslutar och återkommer. Vid ny start kan användaren öppna eller radera kopian. Om lagring inte fungerar återstår JSON.

- **AC-043 · Öppna med nytt aktivt val** (AKR-004, BR-001, FK-009) — Aktivera lagring, ändra planen och starta en ny session. Före öppning visas en neutral fråga utan namn eller innehåll. Öppning ger senaste sparade versionen. Ändra igen utan att aktivera. Nästa start visar efter öppning den tidigare sparade versionen.
- **AC-044 · Radera eller välj filvägen** (BR-001, FK-008, FK-009) — Radera utan att öppna. Lokal kopia saknas och erbjuds inte igen. Tidigare JSON kan fortfarande läsas. Vid otillgänglig lagring visas inget falskt sparbesked och aktuell plan kan laddas ned.

<a id="us-020"></a>

**US-020 · Dela tidsplanen som SVG**

Mötesledaren exporterar den valda Ganttperioden och kan göra om uttaget om det avbryts.

- **AC-045 · Gantt i SVG** (AKR-006, FK-011, IFK-004) — Öppna Gantt-SVG utanför appen. Vald period, intervall och aktörskopplingar stämmer med Gantt, även för samtidiga aktiviteter. Ny export efter avbrott ger samma innehåll.

<a id="us-024"></a>

**US-024 · Lämna ut en komplett aktivitetslista**

Planeraren granskar en period men behöver ge mottagaren hela listan. Efter avbrutet uttag kan tabellen exporteras på nytt med samma period vald.

- **AC-046 · Tabell i SVG** (AKR-006, BR-002, FK-010, FK-011) — Exportera tabellen med Q1 valt. I SVG finns även aktiviteter utanför Q1. Varje aktivitet, inklusive delaktiviteter, gemensamt arbete och intervall över årsskifte, finns exakt en gång.

<a id="us-025"></a>

**US-025 · Dela ett hjul med gemensamma aktiviteter**

När en aktivitet berör flera aktörer behöver mottagaren förstå vilka som deltar utan tillgång till appen. Växla mellan intilliggande och åtskilda spår och exportera på nytt.

- **AC-051 · Gemensam aktivitet i SVG** (AKR-006, FK-011, FK-016, FK-018) — Öppna exporter för båda spårplaceringarna. Vid intilliggande spår framgår en sammanhängande båge. I båda fallen identifieras ett arbete med två korrekta aktörer, utan koppling till mellanliggande spår. Ingen aktivitet räknas dubbelt.

<a id="us-021"></a>

**US-021 · Presentera och bearbeta i PowerPoint**

Mötesledaren öppnar presentationen och ändrar en tabellcell. En lång tabell får fortsätta på fler bilder utan att aktiviteter försvinner. Avbruten export kan göras om.

- **AC-047 · Årshjul i PowerPoint** (AKR-006, FK-012, FK-015, FK-016, IFK-005) — Öppna i PowerPoint. Förstora hjulet som skalbar bild. Vid 50 aktiviteter på 5 respektive 10 spår kan separata bågar och alla namn eller hänvisningar avläsas utan interaktion.
- **AC-048 · Gantt i PowerPoint** (AKR-006, FK-012, IFK-004) — Förstora Gantt som skalbar bild i PowerPoint. Intervall, samtidighet och kopplingar till aktörer motsvarar vald period.
- **AC-049 · Redigerbar fullständig tabell** (AKR-006, BR-002, FK-010, FK-012) — Ändra en tabellcell direkt i PowerPoint. Jämför hela tabellen mot källan även när den kräver flera bilder. Varje aktivitet förekommer en gång oavsett valt kvartal. Ändringen påverkar inte appens plan.
- **AC-052 · Gemensam aktivitet i PowerPoint** (AKR-006, FK-012, FK-018) — Kontrollera hjulet med två intilliggande och sedan åtskilda aktörsspår. En gemensam båge vid intilliggande spår och entydig koppling till båda aktörerna vid båda placeringarna. Ingen extra aktivitet eller felaktigt tilldelad aktör i tabellen.

## Behovsvy · härledd ur revision 8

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

## Utgångspunkt för P3

Första delen ska omfatta skapa, prioritera, granska årshjul och återuppta via JSON. Dessutom ingår SVG-export av årshjulet samt en Ganttvy. Vilka Ganttperioder som ingår är öppet. V15 avgör inte när SVG-export av Gantt eller tabell ska levereras. Urvalet finns i BES-016.hadScope. Det är ett minimikrav på innehåll. Planeringsordning och arbetsuppgifter är ännu öppna.

En aktivitet i två intilliggande aktörsspår kan visas med en gemensam båge (FK-018). Två olika samtidiga aktiviteter i samma aktörsspår kräver separata parallella bågar (FK-015). Den ena regeln får inte dölja den andra.

### Förslag till visuell fördjupning · FK-017

När användaren väljer maj ligger årshjulet kvar. De täta etiketterna flyttas ut i läsordning. Varje etikett får en tunn linje till sin ursprungliga båge. Bågens datum och spår ligger stilla. Vid återgång samlas etiketterna igen. Övergången kan även ske utan rörelse. Den statiska exporten ska gå att läsa med nummer och lista.

### V4–V9 · scenarier att pröva

A pågår 1–10 maj. B pågår 5–15 maj om inget annat anges. A → B betyder att A ska föregå B. Besluten avser vad som visas i appen. Varningar i exporter är ännu inte specificerade.

| Situation | Datumvarning | Aktörsvarning |
|---|---|---|
| Olika aktörer, inget beroende | Nej | Nej |
| Samma aktör, inget beroende | Nej | Bara om påslagen |
| Olika aktörer, A → B | Överlapp | Nej |
| Samma aktör, A → B | Överlapp även med aktörsvarning av | Bara om påslagen |
| A → B, B pågår 20–25 april | Fel ordning trots att datumen inte överlappar | Nej |

Pröva även samtliga fall i samma spår enligt AC-027 och AC-039. Parallella rader i Gantt är ett förslag.

## Systemgräns

Planeraren och arbetsgruppen står för innehåll och prioriteringsbeslut. Appen ska möjliggöra redigering, visualisering, sparande, återläsning och export. Webbläsaren hanterar filval och frivillig lokal lagring. Mottagande program behöver kunna visa exporterna. GitHub innehåller projektunderlag. Verkliga verksamhetsplaner hör inte hemma i det publika repot.

## Styrning

PILOT-01 · Följeorder för Chat v0.3 följd av AI-driven krav- och leveransstyrning v0.3, daterad 22 december 2026. Bifogade original används oförändrade. Produktägaren beslutar om vägval och tilldelning. Mandatet gäller utredning och dokumentation fram till beslut före utveckling. Ingen produktkod, prototyp, merge eller publicering.
