# HyperActivityDisc · PILOT-01

HyperActivityDisc ska hjälpa en person att förbereda och förklara en plan och ge gruppen en gemensam grund för prioritering. MAL-008 gäller kommunikation och MAL-005 gäller prioriteringsbeslut. Nuvarande arbetssätt och tidsåtgång är okända.

**P5 · revision 11** · [Provdesign](#p5) · [Förutsättningar](#p4) · [Leveransvy](#plan) · [Krav med delar i båda leveranserna](#delar) · [Granskning](PILOT.md#p5)

## Läsordning

1. [Status och öppna beslut](STATUS.md)
2. [Projektkälla](project.json) · HTM requirements, schema 1, revision 11. Sök på code. Följ edges från sourceId till targetId eller bakåt. Endast denna fil styr sakuppgifterna. Orkestratorn ansvarar för återföring.
3. [Pilotprotokoll](PILOT.md)

<a id="p4"></a>

## P4 · Tekniska förutsättningar

Alla TK, ADR, DEP och riskåtgärder är förslag. Tekniska val preciseras före berörd uppgift. V16–V17 och V19–V21 kommer från produktägaren. V18 är ett delegerat val. Inga produktprov är genomförda.

### Arkitekturalternativ

- **ADR-001 · Källstruktur och leveransfil** (TK-001) — Föreslår separata källmoduler i Git för plan, vyer, lagring och export. Sammanställ en fristående HTML vid leverans. Alternativet är att underhålla HTML direkt. Moduler gör det lättare att verifiera delarna var för sig. Inget byggverktyg är valt.
- **ADR-002 · Gemensam planmodell** (TK-002, TK-004) — Föreslår en plan i minnet med stabila ID:n och versionsmärkt JSON. Skapa vyer från planen i stället för att lagra separata aktivitetskopior per vy. Det minskar risken för motstridiga datum. Avvisa okända senare format utan delimport.
- **ADR-003 · Samma datumregler överallt** (TK-003) — Föreslår inkluderande kalenderdagar vid visning. En endagsaktivitet syns en dag. Jämför start- och slutdag separat för datumvarningen enligt V20 så att samma dag accepteras.
- **ADR-004 · Session och återstart** (TK-005) — Föreslår aktivering i arbetsminnet, skild från planfil och lokal kopia. Följ V21. Tidigare kopia får inte öppnas eller ersättas automatiskt vid planbyte. Vid upptäckt av nyare kopia avbryt överskrivning och erbjud JSON.
- **ADR-005 · Grafik och dokument** (TK-006, TK-007, TK-008) — Föreslår gemensam geometri för interaktiv grafik och statisk SVG. Använd separata presentationsregler för tabell och sidbrytning i PowerPoint. Skärmbilder uppfyller inte kraven på skalbarhet och redigerbarhet. Pröva mottagarens program innan formatbibliotek väljs.

### Villkor före start

Hårt villkor blockerar berört arbete tills det är styrkt. Mjukt villkor ger en varning. EP-villkor ärvs av alla berörda Stories och deras framtida uppgifter. DEP-002 är uppfyllt genom beslut och dokumenterade gränsfall. Övriga villkor är öppna.

| ID | Typ | Berör | Ägare | Villkor |
|---|---|---|---|---|
| DEP-001 | Internt, hårt | EP-004, EP-005, EP-006 | Orkestrator | Fastställ ID:n, kalenderdatum, aktörskopplingar och hur senare fält kan tillkomma utan dataförlust. Jämför samma exempel i hjul, Gantt, JSON och tabell innan berörda uppgifter startar. |
| DEP-002 | Internt, hårt | US-012, US-013, US-023 | Produktägare | Beslutsvillkoret om byte samma dag är uppfyllt genom BES-021 och gränsfallen i AC-032. Detta avser enbart regeln. |
| DEP-003 | Externt, mjukt | US-011, US-012, US-015 | Produktägare | Ett avidentifierat exempel på faktisk täthet och tänkt visningsstorlek förbättrar läsprovet. Utgå annars från den beslutade syntetiska profilen och redovisa återstående validering. |
| DEP-004 | Externt, hårt | US-019 | Orkestrator | Identifiera avsedd webbläsare, profil och start från lokal fil samt möjlighet att prova nekad lagring. Avgränsa garantin till stödda förhållanden. Kravet gäller den frivilliga lokala kopian, inte JSON-flödet. |
| DEP-005 | Externt, hårt | US-021 | Produktägare | Ange målversion eller mottagarmiljö och tillgång till program för kontroll av vektorgrafik, redigerbara celler och flera bilder. SVG får planeras separat. |
| DEP-006 | Internt, hårt | US-022 | Produktägare | Bestäm vad det gemensamma menyvalet ändrar och hur återställning fungerar. En aktivitet ska kunna ha flera aktörer utan rolltvång även om inställningen ännu inte är klar. |
| DEP-007 | Internt, hårt | US-019 | Produktägare | Sessionsgränsen är beslutad i BES-022. Precisera hur användaren varnas innan en redan sparad annan plan ersätts vid aktivt återval. Återstart och planbyte ingår i AC-043. |

### Tekniska krav och ursprung

- **TK-001 · En fil vid överlämning** (IFK-001, IFK-003) — Öppna en lokal HTML-fil utan installation. Föreslagen offlineprofil kräver att nödvändiga resurser följer med och att planinnehåll inte skickas ut. Prova även export utan nät.
- **TK-002 · En aktivitet, samma identitet** (FK-004, FK-005, FK-006, FK-008, FK-018, FK-019) — En aktivitet har ett stabilt ID. Aktörer, spår, högst en förälder och riktade beroenden refereras med ID. Namn och vyposition är inte nycklar. Flera visningar får inte ge extra tabellposter.
- **TK-003 · Kalenderdagar och perioder** (BR-002, FK-003, FK-006, FK-013, FK-019) — Använd kalenderdatum utan klockslag. Bevara hela intervallet. Visa endast skärningen med vald period. Dagens datum hämtas från lokal kalender och omprövas vid ny dag eller återgång. Håll datumavvikelse och aktörsvarning åtskilda.
- **TK-004 · Läs in planen utan dataförlust** (BR-003, FK-008, IFK-002) — Validera formatversion, obligatoriska fält, unika ID:n, kalenderdatum, relationer och hierarkidjup innan den öppna planen ersätts. Vid avbrott, okänd version, saknad referens eller fel behåll planen och ange orsak. Kräv bekräftelse före ersättning av osparat arbete. Tillåt avsiktliga överlapp.
- **TK-005 · Avgränsa lokal lagring** (BES-014, BR-001, FK-009) — Håll aktiveringen skild från planen. Återställ till av vid öppning, omladdning och genomfört planbyte. Läs inget planinnehåll i gränssnittet före öppningsval. Validera lokal kopia på samma sätt som JSON. Vid nekad åtkomst eller skrivfel behåll planen i minnet, markera osparat och erbjud JSON. Bekräfta radering först efter kontroll av den egna kopian. Rör inga andra lagringsposter.
- **TK-006 · Läsbar översikt och fördjupning** (FK-015, FK-016, FK-017, FK-018, FK-019, IFK-004, IFK-005) — Bågar, etiketter och hänvisningar ska peka på samma aktivitets-ID. Fördjupning får ändra placering av etiketter utan att flytta perioder. Nummer och namn ska stämma även i en statisk bild. Prova 5 och 10 spår med 50 aktiviteter.
- **TK-007 · Exportera samma planurval** (FK-010, FK-011, FK-012, FK-020) — Lås planrevision och period för varje uttag. Hjul och Gantt följer valt utsnitt. Tabellen använder hela planen och räknar varje ID en gång. SVG ska kunna öppnas fristående. PowerPoint ska ge skalbara diagram och redigerbara tabellceller. Avbrott får inte ändra planen.
- **TK-008 · Plantext förblir text** (FK-008, FK-011, FK-012, SRC-002) — Behandla inmatad, importerad och lokalt återläst text som data i gränssnitt och exporter. Skapa inga aktiva element eller externa resurslänkar ur fältvärden. Kontrollera korrekt återgivning av specialtecken i varje format.

### Risker och motåtgärder

Orkestratorn följer upp, produktägaren beslutar om kvarvarande risk. Kritiska risker ska följa berörda arbetsunderlag.

- **RISK-001 · Förlorat arbete** (kritisk, TK-004) — Trasig, nyare eller ofullständig plan ersätter arbetskopian. Validera separat och prova avbrott med osparad ändring. Återläsning får inte utlovas för en okänd formatversion.
- **RISK-002 · Oavsiktlig lokal exponering** (kritisk, TK-005) — En tidigare kopia kan bli synlig på delad dator. Visa neutral fråga, håll sparande avstängt vid ny session och erbjud radering. En neutral fråga är inget åtkomstskydd. Även sparade JSON-filer måste hanteras av användaren.
- **RISK-003 · Falskt sparbesked** (kritisk, TK-001, TK-005) — Lagring kan nekas, bli full eller vara otillgänglig efter flytt av HTML. Märk planen osparad vid fel och behåll filvägen. Skilj initierad hämtning från verifierad fil på disk.
- **RISK-004 · Fel prioriteringsunderlag** (hög, TK-002, TK-003, TK-006) — Sammanblandning av parallella aktiviteter eller omvänd beroenderiktning kan ge fel beslut. Kontrollera aktörspar och byt riktning i ett motfall. Varningar får aldrig styra datumen.
- **RISK-005 · Feltolkad presentation** (hög, TK-006, TK-007) — Export kan dölja bågar, dubblera aktiviteter eller omvandla tabellen till bild. Kontrollera både identitet och läsbarhet i fristående mottagare. Upprepa tidigare SVG-prov när gemensamma aktiviteter tillkommer.
- **RISK-006 · Aktivt innehåll i planfält** (kritisk, TK-004, TK-008) — Import eller export kan tolka text som instruktioner. Validera strukturen, använd formatets textrepresentation och kontrollera lokalt att inga externa resurser hämtas.

<a id="plan"></a>

## Kravmatris · leveransordning

Produktägaren äger omfattning och acceptans. Orkestratorn ansvarar för underlaget. Samtliga Stories och kriterier är förslag. G1 är inte bedömd. Prov är planerade. Uppgifter tillkommer i P6. Inga uppgifter är tilldelade. Ordningen kan ändras utan att ID:n ändras.

LEV-004 omfattar helår i Gantt, beroenden, datumvarningar och överlämningar. Årshjulet har egna kvartalsvyer. Månad, kvartal och 24 månader i Gantt samt delaktiviteter följer i LEV-005.

- **EP-004 · Förvalta en egen plan** — Planeraren kan skapa, strukturera och återuppta samma plan.
- **EP-005 · Förstå och prioritera** — Gruppen kan jämföra tid, aktörer och samband och registrera sitt val.
- **EP-006 · Kommunicera utanför verktyget** — Mottagaren kan läsa underlaget och redigera PowerPoint-tabellen.

BEH/MAL visar nummerpar från direkta användarkrav, exempelvis 005/005 för BEH-005 och MAL-005. Delade förmågor kan även stödja fler mål. Tabellen länkar vidare till fulltext. Det gemensamma förslaget IFK-003 redovisas under tabellen.

| Ord | LEV / EP | Story | BEH/MAL | Krav utöver IFK-003 | AC | DEP inkl. ärvda | Planerade prov |
|---:|---|---|---|---|---|---|---|
| 100 | LEV-004 / EP-004 | [US-010](#us-010) · Bygga en redigerbar plan | 007/007 | AKR-007, FK-004, IFK-001, TK-001, TK-002, TK-008 | AC-024, AC-025, AC-056 | DEP-001 | [TF-024](#tf-024), [TF-025](#tf-025), [TF-050](#tf-050), [TF-056](#tf-056), [TF-074](#tf-074), [TF-080](#tf-080) |
| 200 | LEV-004 / EP-005 | [US-011](#us-011) · Förklara en tät månad i årshjulet | 001/001, 002/002, 005/005, 008/008 | AKR-001, AKR-002, AKR-008, BR-002, FK-001, FK-003, FK-015, FK-016, FK-017, IFK-004, IFK-005, TK-001, TK-003, TK-006 | AC-026, AC-027, AC-028, AC-029 | DEP-001, DEP-003 | [TF-026](#tf-026), [TF-027](#tf-027), [TF-028](#tf-028), [TF-029](#tf-029), [TF-050](#tf-050), [TF-070](#tf-070), [TF-073](#tf-073), [TF-082](#tf-082), [TF-083](#tf-083) |
| 300 | LEV-004 / EP-005 | [US-012](#us-012) · Kontrollera ett år i Gantt | 001/001, 002/002, 005/005 | AKR-001, AKR-002, BR-002, FK-002, FK-003, FK-006, FK-019, IFK-004, TK-001, TK-003 | AC-030, AC-031, AC-069 | DEP-001, DEP-002, DEP-003 | [TF-030](#tf-030), [TF-031](#tf-031), [TF-050](#tf-050), [TF-069](#tf-069), [TF-070](#tf-070), [TF-082](#tf-082), [TF-083](#tf-083) |
| 400 | LEV-004 / EP-005 | [US-013](#us-013) · Avgöra vad som behöver ske först | 002/002, 003/003, 005/005 | AKR-002, AKR-003, AKR-005, BR-003, FK-004, FK-006, FK-007, FK-008, FK-019, IFK-004, TK-001, TK-003 | AC-032, AC-033, AC-063, AC-064 | DEP-001, DEP-002 | [TF-032](#tf-032), [TF-033](#tf-033), [TF-050](#tf-050), [TF-063](#tf-063), [TF-064](#tf-064), [TF-073](#tf-073), [TF-082](#tf-082) |
| 500 | LEV-004 / EP-004 | [US-014](#us-014) · Fortsätta arbetet från en JSON-fil | 004/004, 007/007 | AKR-004, AKR-007, BR-001, FK-008, FK-019, IFK-002, TK-001, TK-002, TK-004, TK-008 | AC-034, AC-035, AC-054 | DEP-001 | [TF-034](#tf-034), [TF-035](#tf-035), [TF-050](#tf-050), [TF-054](#tf-054), [TF-071](#tf-071), [TF-074](#tf-074), [TF-080](#tf-080), [TF-081](#tf-081) |
| 600 | LEV-004 / EP-006 | [US-015](#us-015) · Dela ett läsbart årshjul | 006/006 | AKR-006, FK-011, FK-015, FK-016, FK-020, IFK-005, TK-001, TK-006, TK-007, TK-008 | AC-036, AC-057, AC-065 | DEP-001, DEP-003 | [TF-036](#tf-036), [TF-050](#tf-050), [TF-057](#tf-057), [TF-065](#tf-065), [TF-076](#tf-076), [TF-084](#tf-084) |
| 700 | LEV-005 / EP-005 | [US-016](#us-016) · Följa en gemensam aktivitet mellan aktörer | 002/002, 005/005 | AKR-002, FK-004, FK-015, FK-018, TK-001, TK-002, TK-006 | AC-037 | DEP-001 | [TF-037](#tf-037), [TF-053](#tf-053) |
| 710 | LEV-005 / EP-004 | [US-022](#us-022) · Anpassa aktörshanteringen för hela planen | 007/007 | AKR-007, FK-004, FK-014, TK-001 | AC-038 | DEP-001, DEP-006 | [TF-038](#tf-038), [TF-053](#tf-053) |
| 720 | LEV-005 / EP-005 | [US-023](#us-023) · Undersöka samtidig medverkan | 002/002, 005/005 | AKR-002, BR-003, FK-006, FK-013, FK-015, TK-001, TK-003 | AC-039 | DEP-001, DEP-002 | [TF-039](#tf-039), [TF-053](#tf-053) |
| 800 | LEV-005 / EP-004 | [US-017](#us-017) · Bryta ut arbetet under en huvudaktivitet | 003/003, 005/005 | AKR-003, FK-005, FK-006, FK-008, TK-001, TK-002 | AC-040 | DEP-001 | [TF-040](#tf-040), [TF-053](#tf-053), [TF-075](#tf-075), [TF-078](#tf-078) |
| 900 | LEV-005 / EP-005 | [US-018](#us-018) · Följa förlopp över periodgränser | 001/001, 005/005 | AKR-001, BR-002, FK-001, FK-002, FK-003, TK-001, TK-003 | AC-041, AC-042, AC-062 | DEP-001 | [TF-041](#tf-041), [TF-042](#tf-042), [TF-053](#tf-053), [TF-062](#tf-062) |
| 1000 | LEV-005 / EP-004 | [US-019](#us-019) · Styra en lokal kopia | 004/004 | AKR-004, BR-001, FK-008, FK-009, TK-001, TK-004, TK-005, TK-008 | AC-043, AC-044, AC-055 | DEP-001, DEP-004, DEP-007 | [TF-043](#tf-043), [TF-044](#tf-044), [TF-053](#tf-053), [TF-055](#tf-055), [TF-072](#tf-072), [TF-079](#tf-079) |
| 1100 | LEV-005 / EP-006 | [US-020](#us-020) · Dela tidsplanen som SVG | 006/006 | AKR-006, FK-011, FK-020, IFK-004, TK-001, TK-007, TK-008 | AC-045, AC-058, AC-066 | DEP-001 | [TF-045](#tf-045), [TF-053](#tf-053), [TF-058](#tf-058), [TF-066](#tf-066), [TF-077](#tf-077) |
| 1110 | LEV-005 / EP-006 | [US-024](#us-024) · Lämna ut en komplett aktivitetslista | 006/006 | AKR-006, BR-002, FK-010, FK-011, TK-001, TK-002, TK-007, TK-008 | AC-046, AC-059 | DEP-001 | [TF-046](#tf-046), [TF-053](#tf-053), [TF-059](#tf-059), [TF-077](#tf-077) |
| 1120 | LEV-005 / EP-006 | [US-025](#us-025) · Dela ett hjul med gemensamma aktiviteter | 006/006 | AKR-006, FK-011, FK-016, FK-018, TK-001, TK-006, TK-007, TK-008 | AC-051, AC-061 | DEP-001 | [TF-051](#tf-051), [TF-053](#tf-053), [TF-061](#tf-061), [TF-077](#tf-077) |
| 1200 | LEV-005 / EP-006 | [US-021](#us-021) · Presentera och bearbeta i PowerPoint | 006/006 | AKR-006, BR-002, FK-010, FK-012, FK-015, FK-016, FK-018, FK-020, IFK-004, IFK-005, TK-001, TK-002, TK-006, TK-007, TK-008 | AC-047, AC-048, AC-049, AC-052, AC-060, AC-067, AC-068 | DEP-001, DEP-005 | [TF-047](#tf-047), [TF-048](#tf-048), [TF-049](#tf-049), [TF-052](#tf-052), [TF-053](#tf-053), [TF-060](#tf-060), [TF-067](#tf-067), [TF-068](#tf-068), [TF-077](#tf-077) |

- **AC-050 · LEV-004.** Förslag enligt IFK-003. Upprepa varje tillämpligt flöde i aktuell del utan nätanslutning. Samma planinnehåll och exporter ska kunna tas fram. Ingen planinformation överförs till externa tjänster.
- **AC-053 · LEV-005.** Förslag enligt IFK-003. Utan nät ska de tillkommande flödena inklusive samtliga exportformat ge samma innehåll. Ingen planinformation överförs till externa tjänster. Upprepa även tidigare lokala flöden efter utökning.

<a id="delar"></a>

### Krav som berör båda delarna

Varje cell visar endast direkta kriteriekopplingar. Samma ID betecknar ett enda kriterium. En senare koppling kan avse både en utökning och en regression av tidigare beteende. Ett godkänt kriterium skulle enbart styrka det angivna utfallet. För kravets helhet krävs alla tillämpliga delar och senare prov. Denna vy visar planerad täckning.

| Krav | LEV-004 | LEV-005 |
|---|---|---|
| AKR-001 · Växla tidsperspektiv | AC-026, AC-030 | AC-041, AC-042, AC-062 |
| AKR-002 · Se samtidighet | AC-027, AC-031, AC-033 | AC-037, AC-039 |
| AKR-003 · Följa samband | AC-032, AC-063 | AC-040 |
| AKR-004 · Återuppta på egna villkor | AC-034 | AC-043 |
| AKR-006 · Använda underlag utanför appen | AC-036 | AC-045, AC-046, AC-047, AC-048, AC-049, AC-051, AC-052 |
| AKR-007 · Förvalta planen | AC-024, AC-025, AC-034 | AC-038 |
| FK-001 · Årshjul | AC-026 | AC-041 |
| FK-002 · Gantt | AC-030 | AC-042, AC-062 |
| FK-003 · Dagens datum | AC-026, AC-030 | AC-041, AC-042, AC-062 |
| FK-004 · Aktiviteter och spår | AC-024, AC-025, AC-033 | AC-037, AC-038 |
| FK-006 · Beroenden | AC-032, AC-033, AC-063, AC-069 | AC-039, AC-040 |
| FK-008 · Sparfil | AC-034, AC-035, AC-064 | AC-040, AC-044 |
| FK-011 · SVG | AC-036, AC-065 | AC-045, AC-046, AC-051, AC-066 |
| BR-001 · Aktivt val för lagring | AC-034 | AC-043, AC-044 |
| IFK-003 · Lokal behandling | AC-050 | AC-053 |
| BR-002 · En aktivitet över periodgräns | AC-026, AC-030 | AC-041, AC-042, AC-046, AC-049, AC-062 |
| BR-003 · Varningar är rådgivande | AC-032, AC-033 | AC-039 |
| IFK-004 · Identifiera samtidiga aktiviteter | AC-027, AC-031, AC-033 | AC-045, AC-048 |
| FK-015 · Parallella bågar inom ett aktörsspår | AC-027, AC-036 | AC-037, AC-039, AC-047 |
| FK-016 · Namn och numrerad lista | AC-028, AC-036 | AC-047, AC-051 |
| IFK-005 · Läsbar plan i normal omfattning | AC-028, AC-029, AC-036 | AC-047 |
| TK-001 · En fil vid överlämning | AC-024, AC-050 | AC-053 |
| TK-002 · En aktivitet, samma identitet | AC-025, AC-034 | AC-037, AC-040, AC-046, AC-049 |
| TK-003 · Kalenderdagar och perioder | AC-026, AC-030, AC-032 | AC-039, AC-041, AC-042 |
| TK-004 · Läs in planen utan dataförlust | AC-034, AC-035 | AC-043, AC-044 |
| TK-006 · Läsbar översikt och fördjupning | AC-027, AC-028, AC-029, AC-036 | AC-037, AC-047, AC-051, AC-052 |
| TK-007 · Exportera samma planurval | AC-036, AC-065 | AC-045, AC-046, AC-047, AC-048, AC-049, AC-051, AC-052, AC-066, AC-067, AC-068 |
| TK-008 · Plantext förblir text | AC-054, AC-056, AC-057 | AC-055, AC-058, AC-059, AC-060, AC-061 |
| FK-020 · Välja linjer vid export | AC-065 | AC-066, AC-067, AC-068 |

### LEV-004 · Egen plan och gemensam genomgång

Ett användbart första flöde enligt V15. Innehållet per krav framgår av kriterierna i denna del.

<a id="us-010"></a>

**US-010 · Bygga en redigerbar plan**

Planeraren öppnar filen, namnger spår och placerar aktiviteter i dem. Om en ändring avbryts kan arbetet fortsätta från senast bekräftade uppgifter.

- **AC-024 · Starta med tom plan** (AKR-007, FK-004, IFK-001, TK-001) — Öppna en enda fil i webbläsaren utan installation. Skapa två fritt namngivna spår och två samtidiga aktiviteter i samma spår. Båda kan väljas var för sig.
- **AC-025 · Ändra en aktivitet** (AKR-007, FK-004, TK-002) — Ange flera aktörer utan rolltvång. Ändra datum och aktör på A, avbryt och kontrollera att A och B är oförändrade. Bekräfta sedan ändringen. Endast A ändras.
- **AC-056 · Text vid redigering** (TK-008) — Ange citattecken, & och vinkelparenteser. Innehållet förblir text och ger inga externa hämtningar.

<a id="us-011"></a>

**US-011 · Förklara en tät månad i årshjulet**

Planeraren går från helår till kvartal och fördjupar en månad. När etiketter trängs följer läsaren hänvisningarna eller öppnar månadens detaljer och återgår till samma urval.

- **AC-026 · År och kvartal** (AKR-001, BR-002, FK-001, FK-003, TK-003) — Växla mellan helår och varje kvartal. 30 mars–2 april visas med rätt utsnitt i Q1 och Q2 och en gång i året. Med idag 7 maj syns markeringen i Q2. I Q1 framgår datumet utan felplacerad markering.
- **AC-027 · Skilja samtidiga bågar** (AKR-002, FK-015, IFK-004, TK-006) — A 1–10 maj och B 5–15 maj visar parallella bågar 5–10 maj i samma aktörsspår utan extra spår. Den 7 maj kan båda identifieras med rätt namn, datum, spår, gemensam aktör X och var sin ytterligare aktör. Två omkastade aktörer ger två fel.
- **AC-028 · Läsa utan klick** (AKR-008, FK-016, IFK-005, TK-006) — Med 50 aktiviteter på först 5 och sedan 10 spår kan alla identifieras utan klick. När namnet inte ryms leder ett unikt nummer till rätt fullständigt namn i listan.
- **AC-029 · Fördjupa och återgå** (AKR-008, FK-017, IFK-005, TK-006) — Fokusera en tät maj via varje erbjuden väg, månadsklick eller zoom. För båda provstorlekarna går varje särad aktivitet att följa till rätt ursprungsbåge. Stäng fördjupningen. År, urval, datum och aktörer är oförändrade.

<a id="us-012"></a>

**US-012 · Kontrollera ett år i Gantt**

Gruppen följer en aktivitet från hjulet till helårets tidsaxel. Vid byte till ett tomt år kan den återgå till föregående år och hitta samma aktivitet.

- **AC-030 · Helår i Gantt** (AKR-001, BR-002, FK-002, FK-003, TK-003) — Visa ett kalenderår. Aktiviteten 20 december–10 januari har rätt utsnitt i varje år, med oförändrade datum. Markera dagens position endast i rätt år. Vid tomt år går det att återgå utan dataförlust.
- **AC-031 · Läsa samtidighet i Gantt** (AKR-002, IFK-004) — För A 1–10 maj och B 5–15 maj i samma spår med gemensam aktör X och var sin ytterligare aktör ska namn, tidsintervall, spår och aktörer gå att särskilja även i Gantt. Ett byte mellan vyerna får inte byta aktörerna eller skapa extra aktiviteter.
- **AC-069 · Överlämning och paus på tidsaxeln** (FK-006, FK-019) — Visa från slut 10 maj till start 14 maj mellan spår och till start 1 juni för en fortsättning inom ett spår. Kontrollera båda i Gantt. Glappet visas utan att staplarna förlängs. Dölj linjer och kontrollera att datum och beroenden kvarstår.

<a id="us-013"></a>

**US-013 · Avgöra vad som behöver ske först**

Gruppen följer en överlämning, bedömer ordning och anger prioritet. Efter ett avbrott kan gruppen åter visa sambandet från endera aktiviteten. Inga datum flyttas av en varning.

- **AC-032 · Följa ett beroende** (AKR-003, BR-003, FK-006, TK-003) — Ange att A ska föregå B. Välj först A, sedan B. Rätt efterföljare respektive föregångare och riktning visas. Vid start före föregångarens slutdag eller helt omvänd ordning syns en datumavvikelse även med olika aktörer. Korrekt åtskilda datum ger ingen avvikelse. Slutar A den 10 maj accepteras B:s start den 10 eller 11 maj. Start den 9 maj ger en rådgivande varning.
- **AC-033 · Sätta och ompröva prioritet** (AKR-002, AKR-005, BR-003, FK-004, FK-006, FK-007, IFK-004) — A 1–10 maj och B 5–15 maj delar aktör X och har var sin ytterligare aktör. A ska föregå B. Bekräfta att X visas på båda, att övriga aktörer hör till rätt aktivitet och att överlappet är 5–10 maj. När gruppen anger var sin prioritet syns rätt värde på rätt aktivitet. Prova Hög, Normal, Låg och återgång till Ej angiven. Normal förblir skilt från Ej angiven. Avbryt en ändring utan att förlora tidigare val. Inga datum flyttas och sparande tillåts.
- **AC-063 · Överlämning mellan spår** (AKR-003, FK-006, FK-019) — A i grupp 1 slutar 10 maj och B i grupp 2 börjar 14 maj. Visa sambandet A → B i årshjulet. Följ linjen från A:s slut till B:s start utan att tillskriva ett passerat spår arbete. Dölj linjen och kontrollera att datum och beroende består.
- **AC-064 · Paus inom samma spår** (FK-008, FK-019) — En förberedelse slutar 10 maj. Fortsättningen börjar 1 juni i samma spår. I årshjulet visar linjen samband men gör inte 11–31 maj till arbetstid. Båda aktiviteterna behåller sin identitet och riktning. En fristående aktivitet får ingen automatisk linje.

<a id="us-014"></a>

**US-014 · Fortsätta arbetet från en JSON-fil**

Planeraren sparar, öppnar i en ny session och fortsätter redigera. Avbruten eller misslyckad inläsning ska lämna den pågående planen användbar.

- **AC-034 · Återläsa och redigera** (AKR-004, AKR-007, BR-001, FK-008, FK-019, TK-002, TK-004) — Med lokal lagring avstängd, ladda ned JSON och läs in i ny session. Jämför namn, datum, spår, aktörer, alla fyra prioritetsvärden och beroenderiktning med originalet. Ändra A, spara igen och öppna på nytt. Ändringen består och B är oförändrad. Ingen beständig webbläsarkopia har skapats. Kontrollera särskilt förberedelse och fortsättning med paus inom ett spår.
- **AC-035 · Återhämta avbruten import** (FK-008, IFK-002, TK-004) — Med en osparad ändring, avbryt filval, välj en trasig fil och avböj ersättning med en giltig plan i separata försök. Efter varje försök är ändringen kvar. En giltig plan kan därefter läsas in efter bekräftelse.
- **AC-054 · Text i JSON** (TK-008) — Namn med citattecken, & och vinkelparenteser återges oförändrade efter sparande och JSON-import utan aktiva element eller externa hämtningar.

<a id="us-015"></a>

**US-015 · Dela ett läsbart årshjul**

Planeraren tar med översikten som SVG. Om exporten avbryts kan användaren försöka igen från samma urval.

- **AC-036 · Fristående årshjul i SVG** (AKR-006, FK-011, FK-015, FK-016, IFK-005, TK-006, TK-007) — Öppna SVG utanför appen för helår och för valt kvartal. Vid 50 aktiviteter på 5 respektive 10 spår kan varje synlig aktivitet identifieras. Parallella bågar och hänvisningar till namn kan läsas utan klick. Avbruten export ändrar varken urval eller plan.
- **AC-057 · Text i årshjulets SVG** (TK-008) — Öppna årshjulets SVG med citattecken, & och vinkelparenteser i namn. Återgivningen är korrekt utan aktiva element eller externa hämtningar.
- **AC-065 · Årshjul i SVG med eller utan samband** (FK-011, FK-020, TK-007) — Exportera med linjer när vyn döljer dem och utan linjer när vyn visar dem. Kontrollera överlämning och paus i det öppnade diagrammet. Valet påverkar endast exporten. Datum, vy och antal aktiviteter är oförändrade.

### LEV-005 · Fördjupning och fler presentationsformat

Kompletterar föregående del. Senare kriterier får inte räknas som levererade i första delen.

<a id="us-016"></a>

**US-016 · Följa en gemensam aktivitet mellan aktörer**

Planeraren granskar en aktivitet med två aktörer och växlar perspektiv. Vid återgång ska en gemensam aktivitet fortfarande kunna skiljas från två samtidiga arbeten.

- **AC-037 · Gemensam båge och växling** (AKR-002, FK-004, FK-015, FK-018, TK-002, TK-006) — För två intilliggande aktörsspår visas en sammanhängande båge. I åtskilda spår markeras samma aktivitet i båda lägena. Växla fokus utan att flytta spåren och utan att tilldela mellanliggande aktörer aktiviteten. Samma ID och datum består. En annan samtidig aktivitet förblir urskiljbar. Återgång lämnar ursprunglig spårordning intakt. En gemensam aktivitet får ingen riktningslinje mellan sina egna visningar.

<a id="us-022"></a>

**US-022 · Anpassa aktörshanteringen för hela planen**

Planeraren väljer ett gemensamt arbetssätt. Vid avbrott består föregående inställning. Exakt val behöver förankras före G1.

- **AC-038 · Gemensamt aktörsval** (AKR-007, FK-004, FK-014) — Ändra en gemensam inställning för aktörshantering. Den slår igenom för två befintliga och en ny aktivitet utan separata omval. Återställ inställningen utan att förlora aktörskopplingar.

<a id="us-023"></a>

**US-023 · Undersöka samtidig medverkan**

Gruppen söker samtidiga åtaganden för en aktör. Om samtidigheten är avsiktlig kan gruppen dölja informationen och fortsätta utan att flytta aktiviteter.

- **AC-039 · Skilja två typer av varning** (AKR-002, BR-003, FK-006, FK-013, FK-015, TK-003) — Visa och dölj samtidighetsvarning för X på två överlappande aktiviteter i olika spår utan beroende. Lägg till ett beroende där efterföljaren börjar före föregångarens slutdag. När aktörsvarningen stängs av är datumavvikelsen kvar. I samma spår syns båda bågarna oavsett inställning. Enbart gemensamt spår ger ingen varning. Sparande tillåts.

<a id="us-017"></a>

**US-017 · Bryta ut arbetet under en huvudaktivitet**

Planeraren visar och döljer delaktiviteter och öppnar samma struktur efter ett avbrott. Delar ska gå att skilja från förutsättningar.

- **AC-040 · En nivå med bibehållna samband** (AKR-003, FK-005, FK-006, FK-008, TK-002) — Lägg två delar under A och ett separat beroende till B. Fäll ihop och öppna igen. Delarna syns under A utan att få inbördes beroende. En del kan inte själv få en del. Spara till JSON och återläs. Förälder, delar, datum och riktning mot B består.

<a id="us-018"></a>

**US-018 · Följa förlopp över periodgränser**

Jämför två årshjul och växla mellan månad, kvartal och 24 månader i Gantt. Vid återgång till ett år finns hela aktiviteten kvar.

- **AC-041 · Två årshjul** (AKR-001, BR-002, FK-001, FK-003, TK-003) — 20 december–10 januari syns i båda årens hjul med rätt utsnitt. Bara hjulet som innehåller idag markerar dagens position. Återgång skapar ingen kopia.
- **AC-042 · Sammanhängande 24 månader** (AKR-001, BR-002, FK-002, FK-003, TK-003) — Aktiviteten 20 december–10 januari visas som ett obrutet intervall på en sammanhängande 24-månadersaxel. Dagens datum har högst en tidsposition. Återgång till månad ändrar inte aktivitetens datum.
- **AC-062 · Månad och kvartal i Gantt** (AKR-001, BR-002, FK-002, FK-003) — Växla mellan månad, kvartal och år. 30 mars–2 april visas med rätt utsnitt i mars, april, Q1 och Q2. Dagens datum har rätt position när det ingår. Ingen extra aktivitet skapas.

<a id="us-019"></a>

**US-019 · Styra en lokal kopia**

Planeraren väljer lokalt sparande, avslutar och återkommer. Vid ny start kan användaren öppna eller radera kopian. Om lagring inte fungerar återstår JSON.

- **AC-043 · Öppna med nytt aktivt val** (AKR-004, BR-001, FK-009, TK-004, TK-005) — Aktivera lagring, ändra planen och starta en ny session. Före öppning visas en neutral fråga utan namn eller innehåll. Öppning ger senaste sparade versionen. Ändra igen utan att aktivera. Nästa start visar efter öppning den tidigare sparade versionen. Upprepa vid omladdning och byte från plan A till B. Redigering i B får inte ersätta sparad A utan nytt val.
- **AC-044 · Radera eller välj filvägen** (BR-001, FK-008, FK-009, TK-004, TK-005) — Radera utan att öppna. Lokal kopia saknas och erbjuds inte igen. Tidigare JSON kan fortfarande läsas. Vid otillgänglig lagring visas inget falskt sparbesked och aktuell plan kan laddas ned.
- **AC-055 · Text vid lokal återläsning** (TK-008) — Citattecken, & och vinkelparenteser återges som text vid lokal öppning utan externa hämtningar eller aktivt innehåll.

<a id="us-020"></a>

**US-020 · Dela tidsplanen som SVG**

Mötesledaren exporterar den valda Ganttperioden och kan göra om uttaget om det avbryts.

- **AC-045 · Gantt i SVG** (AKR-006, FK-011, IFK-004, TK-007) — Öppna Gantt-SVG utanför appen. Vald period, intervall och aktörskopplingar stämmer med Gantt, även för samtidiga aktiviteter. Ny export efter avbrott ger samma innehåll.
- **AC-058 · Text i Gantt i SVG** (TK-008) — Öppna Gantt i SVG med citattecken, & och vinkelparenteser i namn. Återgivningen är korrekt utan aktiva element eller externa hämtningar.
- **AC-066 · Gantt i SVG med eller utan samband** (FK-011, FK-020, TK-007) — Exportera med linjer när vyn döljer dem och utan linjer när vyn visar dem. Kontrollera överlämning och paus i det öppnade diagrammet. Valet påverkar endast exporten. Datum, vy och antal aktiviteter är oförändrade.

<a id="us-024"></a>

**US-024 · Lämna ut en komplett aktivitetslista**

Planeraren granskar en period men behöver ge mottagaren hela listan. Efter avbrutet uttag kan tabellen exporteras på nytt med samma period vald.

- **AC-046 · Tabell i SVG** (AKR-006, BR-002, FK-010, FK-011, TK-002, TK-007) — Exportera tabellen med Q1 valt. I SVG finns även aktiviteter utanför Q1. Varje aktivitet, inklusive delaktiviteter, gemensamt arbete och intervall över årsskifte, finns exakt en gång.
- **AC-059 · Text i tabell i SVG** (TK-008) — Öppna tabell i SVG med citattecken, & och vinkelparenteser i namn. Återgivningen är korrekt utan aktiva element eller externa hämtningar.

<a id="us-025"></a>

**US-025 · Dela ett hjul med gemensamma aktiviteter**

När en aktivitet berör flera aktörer behöver mottagaren förstå vilka som deltar utan tillgång till appen. Växla mellan intilliggande och åtskilda spår och exportera på nytt.

- **AC-051 · Gemensam aktivitet i SVG** (AKR-006, FK-011, FK-016, FK-018, TK-006, TK-007) — Öppna exporter för båda spårplaceringarna. Vid intilliggande spår framgår en sammanhängande båge. I båda fallen identifieras ett arbete med två korrekta aktörer, utan koppling till mellanliggande spår. Ingen aktivitet räknas dubbelt.
- **AC-061 · Text i SVG med gemensamt arbete** (TK-008) — Öppna SVG med gemensamt arbete med citattecken, & och vinkelparenteser i namn. Återgivningen är korrekt utan aktiva element eller externa hämtningar.

<a id="us-021"></a>

**US-021 · Presentera och bearbeta i PowerPoint**

Mötesledaren öppnar presentationen och ändrar en tabellcell. En lång tabell får fortsätta på fler bilder utan att aktiviteter försvinner. Avbruten export kan göras om.

- **AC-047 · Årshjul i PowerPoint** (AKR-006, FK-012, FK-015, FK-016, IFK-005, TK-006, TK-007) — Öppna i PowerPoint. Förstora hjulet som skalbar bild. Vid 50 aktiviteter på 5 respektive 10 spår kan separata bågar och alla namn eller hänvisningar avläsas utan interaktion.
- **AC-048 · Gantt i PowerPoint** (AKR-006, FK-012, IFK-004, TK-007) — Förstora Gantt som skalbar bild i PowerPoint. Intervall, samtidighet och kopplingar till aktörer motsvarar vald period.
- **AC-049 · Redigerbar fullständig tabell** (AKR-006, BR-002, FK-010, FK-012, TK-002, TK-007) — Ändra en tabellcell direkt i PowerPoint. Jämför hela tabellen mot källan även när den kräver flera bilder. Varje aktivitet förekommer en gång oavsett valt kvartal. Ändringen påverkar inte appens plan.
- **AC-052 · Gemensam aktivitet i PowerPoint** (AKR-006, FK-012, FK-018, TK-006, TK-007) — Kontrollera hjulet med två intilliggande och sedan åtskilda aktörsspår. En gemensam båge vid intilliggande spår och entydig koppling till båda aktörerna vid båda placeringarna. Ingen extra aktivitet eller felaktigt tilldelad aktör i tabellen.
- **AC-060 · Text i PowerPoint** (TK-008) — Öppna PowerPoint med citattecken, & och vinkelparenteser i namn. Återgivningen är korrekt utan aktiva element eller externa hämtningar.
- **AC-067 · Årshjul i PowerPoint med eller utan samband** (FK-012, FK-020, TK-007) — Exportera med linjer när vyn döljer dem och utan linjer när vyn visar dem. Kontrollera överlämning och paus i det öppnade diagrammet. Valet påverkar endast exporten. Datum, vy och antal aktiviteter är oförändrade.
- **AC-068 · Gantt i PowerPoint med eller utan samband** (FK-012, FK-020, TK-007) — Exportera med linjer när vyn döljer dem och utan linjer när vyn visar dem. Kontrollera överlämning och paus i det öppnade diagrammet. Valet påverkar endast exporten. Datum, vy och antal aktiviteter är oförändrade.

<a id="p5"></a>

## P5 · Provdesign och validering

Samtliga prov är utkast. En länk anger vad som ska prövas. Ett krav som delas över flera Stories bedöms per kriterium och leveransdel. Gemensamma TF-050 och TF-053 gäller respektive del. Varje prov förutsätter att berörda villkor i huvudvyn är hanterade. Förslag till krav och tekniska val kvarstår som förslag.

**Läsnyckel** · TF-024–069 motsvarar AC med samma nummer. Länkarna i projektkällan styr även om ordningen ändras. TF-070 och framåt är fördjupningar och sammansatta prov. UT är enhetsprov, IT integrationsprov, FT funktionsprov, ST systemprov, KVAL kvalitetsprov och UAT användaracceptansprov. Orkestratorn ansvarar för provdesignen. Produktägaren ansvarar för verksamhetsvalidering och beslut.

[Till kravmatrisen](#plan) · [Validering](#validering) · [Kontrollprotokoll](PILOT.md#p5)

| Prov och nivå | Förutsättning | Handling | Förväntat utfall |
|---|---|---|---|
| <a id="tf-024"></a>**TF-024** · FT · Starta med tom plan<br>AC-024 | Tom datorprofil och lokal leveransfil | Öppna filen och skapa två spår, lägg A och B på samma dagar i ett spår | Ingen installation. A och B är valbara var för sig och båda spårnamnen finns kvar. |
| <a id="tf-025"></a>**TF-025** · FT · Ändra en aktivitet<br>AC-025 | A och B heter båda Möte och har olika datum | Ange X och Y på A, avbryt datum- och aktörsbyte och gör om med bekräftelse | Första försöket lämnar båda orörda. Andra ändrar bara A, utan rollkrav. |
| <a id="tf-026"></a>**TF-026** · ST · År och kvartal<br>AC-026 | Idag 7 maj, aktivitet 30 mars–2 april | Växla år, Q1, Q2, Q3, Q4 och tillbaka | 30–31 mars respektive 1–2 april, inga träffar i Q3–Q4. En helårspost. Datum läsbart överallt, markör bara i år och Q2. |
| <a id="tf-027"></a>**TF-027** · FT · Skilja samtidiga bågar<br>AC-027 | A 1–10 maj med X/Y och B 5–15 maj med X/Z i samma spår | Läs bågarna den 7 maj och jämför med facit även efter omkastad inmatningsordning | Två parallella bågar 5–10 maj, inga nya spår. Rätt namn, period och aktörer per ID. Omkastade par räknas som två fel. |
| <a id="tf-028"></a>**TF-028** · ST · Läsa utan klick<br>AC-028 | Två planer med 50 namngivna aktiviteter på 5 respektive 10 spår, även endagsposter | Matcha utan klick varje synlig båge mot namn eller nummer i listan | 50 av 50 rätt i vardera planen, inga tvetydiga hänvisningar. Dokumentera visningsstorlek. |
| <a id="tf-029"></a>**TF-029** · FT · Fördjupa och återgå<br>AC-029 | Båda täta planerna i maj med känt urval | Öppna varje erbjuden fördjupning och återgå även efter avbruten navigering | Varje frigjord etikett pekar ut rätt båge. År, urval, datum och aktörer återställs. |
| <a id="tf-030"></a>**TF-030** · ST · Helår i Gantt<br>AC-030 | 20 december–10 januari, idag 7 maj första året | Öppna åren var för sig i Gantt, besök tomt år och återgå | 20–31 december och 1–10 januari, rätt originaldatum, idag endast i första året, inga dataförluster. |
| <a id="tf-031"></a>**TF-031** · IT · Läsa samtidighet i Gantt<br>AC-031 | Samma överlapp och aktörspar som i TF-027 | Byt från hjul till helårs-Gantt och tillbaka | Båda ID med korrekta namn, spår, datum och respektive X/Y och X/Z, inga dubbletter. |
| <a id="tf-032"></a>**TF-032** · FT · Följa ett beroende<br>AC-032 | A slutar 10 maj och ska föregå B med annan aktör | Välj båda ändarna, pröva B från 9, 10 och 11 maj samt helt i april | B visas som efterföljare, A som föregångare. Varning endast 9 maj och i april. Alla datum går att behålla. |
| <a id="tf-033"></a>**TF-033** · UAT · Sätta och ompröva prioritet<br>AC-033 | A och B enligt TF-027 med A före B | Ange fyra prioritetsvärden i tur och ordning, avbryt ett byte och spara | X och överlappet 5–10 maj kan ses på rätt aktiviteter. Hög, Normal, Låg och Ej angiven återges separat. Avbrott behåller senaste val. Inga datum flyttas. |
| <a id="tf-034"></a>**TF-034** · IT · Återläsa och redigera<br>AC-034 | Lokal lagring av, fyra prioritetsvärden på olika aktiviteter och paus i ett spår | Ladda ned JSON, öppna i ny session, ändra A, exportera och öppna igen | Namn, intervall, spår, aktörer, prioritet, samband och paus består. Endast A ändrad. Inga beständiga planposter i webbläsaren. |
| <a id="tf-035"></a>**TF-035** · FT · Återhämta avbruten import<br>AC-035 | Osparad ändring i A, giltig B och trasig fil | Avbryt filval, öppna trasig fil, avböj giltigt byte och bekräfta sist byte till B | A intakt efter varje avbrott. Fel förklaras utan delimport. Endast validerad B efter bekräftelse ersätter A. |
| <a id="tf-036"></a>**TF-036** · ST · Fristående årshjul i SVG<br>AC-036 | 50 aktiviteter på 5 respektive 10 spår, trängsel i maj | Avbryt export, exportera sedan år och Q2 till SVG och öppna i annan visare | Plan och urval intakta. Alla poster i utsnittet kan läsas utan klick inklusive parallella bågar och nummerlista. |
| <a id="tf-037"></a>**TF-037** · FT · Gemensam båge och växling<br>AC-037 | Gemensamt arbete för X och Y samt annan samtidig aktivitet | Lägg spåren intill varandra, separera dem och växla fokus fram och tillbaka | En sammanhängande båge intill, samma ID i båda lägena vid avstånd. Ingen självlänk, mellanaktör eller ändrad ordning. Den andra aktiviteten går att urskilja. |
| <a id="tf-038"></a>**TF-038** · FT · Gemensamt aktörsval<br>AC-038 | DEP-006 preciserat och två befintliga aktiviteter | Byt det gemensamma valet, skapa en tredje och återställ | Alla tre följer beslutad inställning utan omval. Inga aktörskopplingar förloras. Jämför mot beslutet för DEP-006. |
| <a id="tf-039"></a>**TF-039** · FT · Skilja två typer av varning<br>AC-039 | X i två samtidiga arbeten i olika spår | Växla aktörsvarning, lägg till överlappande beroende, stäng av varningen och prova även samma spår utan gemensam aktör. Låt även X lämna över 10 maj med ny start 10 respektive 11 maj | Aktörsvarning bara vid delad aktör och aktivt val. Datumvarning oberoende. Två bågar i samma spår och sparande tillåtet. Vid inkluderande kalenderdagar prövas 10 maj med endast aktörsvarning när den är på och 11 maj utan någon varning. Gemensam dag kräver bekräftad tolkning före bedömning. |
| <a id="tf-040"></a>**TF-040** · IT · En nivå med bibehållna samband<br>AC-040 | A med två delar och ett separat beroende till B | Försök lägga del under del, fäll ihop och öppna, återläs via JSON | Inget tredje djup. Delarna hör till A utan påhittad ordning. Datum och beroenderiktning till B består. |
| <a id="tf-041"></a>**TF-041** · FT · Två årshjul<br>AC-041 | Två kalenderår med ett arbete 20 december–10 januari | Visa båda hjulen och återgå till det första | Rätt utsnitt i varje hjul, endast ett idag och en aktivitet med oförändrade datum. |
| <a id="tf-042"></a>**TF-042** · FT · Sammanhängande 24 månader<br>AC-042 | Arbete 20 december–10 januari, idag 5 januari inom 24-månadersperioden | Visa sammanhängande Gantt över 24 månader och återgå till en månad | Ett obrutet intervall och exakt en markering på 5 januari i tvåårsperioden. Samma start och slut efter återgång. |
| <a id="tf-043"></a>**TF-043** · IT · Öppna med nytt aktivt val<br>AC-043 | Stödd miljö, A med igenkännbar text och ursprungsvärde | Aktivera, ändra A och starta om. Pröva öppning, omladdning och byte till B var för sig. Ändra utan återaktivering och öppna igen | Endast neutralt erbjudande om öppning eller radering, varken namn eller annat innehåll före öppning. Första ändringen finns kvar, inga senare ändringar skrivs i något av de tre fallen. |
| <a id="tf-044"></a>**TF-044** · IT · Radera eller välj filvägen<br>AC-044 | A som lokal kopia och separat JSON samt orelaterad lagringspost | Radera utan att öppna, starta om, läs JSON och prova nekad skrivning | Ingen fråga om borttagen A. Övrig post och JSON intakta. Vid fel finns arbetet kvar och filvägen erbjuds utan falskt sparbesked. |
| <a id="tf-045"></a>**TF-045** · ST · Gantt i SVG<br>AC-045 | Överlappande aktiviteter med kända aktörer i vald Ganttperiod | Avbryt uttag, exportera igen och öppna SVG separat | Period, intervall och aktörer matchar utsnittet även vid samtidighet. Avbrottet ändrar inget. |
| <a id="tf-046"></a>**TF-046** · ST · Tabell i SVG<br>AC-046 | Q1 valt med arbete i Q4, delaktivitet, gemensamt arbete och årsskifte | Öppna tabellens SVG externt och jämför hela ID-listan | Exakt en rad per aktivitet i planen även utanför Q1, utan bortfall eller dubletter. |
| <a id="tf-047"></a>**TF-047** · ST · Årshjul i PowerPoint<br>AC-047 | Båda täta planerna och mottagare enligt DEP-005 | Öppna PowerPoint och förstora årshjulet | Skalbart diagram, separata bågar och läsbara namn eller nummer för alla 50 arbeten i varje plan. |
| <a id="tf-048"></a>**TF-048** · ST · Gantt i PowerPoint<br>AC-048 | Gantt med samtidighet och bestämd period, DEP-005 klar | Förstora diagrammet i mottagarens PowerPoint | Skalbar grafik med rätt period, intervall och samtliga aktörspar. |
| <a id="tf-049"></a>**TF-049** · UAT · Redigerbar fullständig tabell<br>AC-049 | Lång tabell över flera bilder med Q1 valt, DEP-005 klar | Jämför samtliga rader med helplanen och ändra en cell i PowerPoint | Varje aktivitet en gång även utanför Q1. Cellen kan ändras direkt och källplanen är oförändrad. |
| <a id="tf-050"></a>**TF-050** · ST · Arbeta lokalt utan nät<br>AC-050 | Ren profil, LEV-004 och syntetisk plan med igenkännbar testtext | Upprepa alla sex flöden utan nät. Granska utgående anrop även med nät tillgängligt | Samma plan och exporter. Inga externa överföringar av planinnehåll eller hämtningar som krävs för funktion. |
| <a id="tf-051"></a>**TF-051** · ST · Gemensam aktivitet i SVG<br>AC-051 | Två aktörer på samma arbete i både angränsande och åtskilda spår | Öppna båda hjulens SVG utan appen | Gemensam båge vid närhet och entydig identitet i båda fallen, ingen extra aktivitet eller felaktig mellanaktör. |
| <a id="tf-052"></a>**TF-052** · ST · Gemensam aktivitet i PowerPoint<br>AC-052 | Samma två placeringar som TF-051, DEP-005 klar | Öppna hjul och tabell i PowerPoint | Gemensam båge vid närhet. Ett arbete med rätt två aktörer i båda fallen och en enda tabellrad. |
| <a id="tf-053"></a>**TF-053** · ST · Lokal användning vid utökning<br>AC-053 | LEV-005 inklusive tidigare arbetsflöden i stödd miljö | Upprepa alla flöden och sex exportkombinationer utan nät, kontrollera även anrop med nät | Samma data och exportinnehåll. Inga externa planöverföringar och ingen förlorad lokal funktion. |
| <a id="tf-054"></a>**TF-054** · IT · Text i JSON<br>AC-054 | Aktivitetsnamn med citattecken, & och vinkelparenteser samt kontroll av resursanrop | Spara och öppna JSON och jämför med inmatningen | Exakt samma tecken visas som text. Inga aktiva element eller externa hämtningar från namn. |
| <a id="tf-055"></a>**TF-055** · IT · Text vid lokal återläsning<br>AC-055 | Aktivitetsnamn med citattecken, & och vinkelparenteser samt kontroll av resursanrop | Öppna den lokala kopian efter aktivt val och jämför med inmatningen | Exakt samma tecken visas som text. Inga aktiva element eller externa hämtningar från namn. |
| <a id="tf-056"></a>**TF-056** · IT · Text vid redigering<br>AC-056 | Aktivitetsnamn med citattecken, & och vinkelparenteser samt kontroll av resursanrop | Skriv och redigera namnet i planen och jämför med inmatningen | Exakt samma tecken visas som text. Inga aktiva element eller externa hämtningar från namn. |
| <a id="tf-057"></a>**TF-057** · IT · Text i årshjulets SVG<br>AC-057 | Aktivitetsnamn med citattecken, & och vinkelparenteser samt kontroll av resursanrop | Öppna årshjulets SVG och jämför med inmatningen | Exakt samma tecken visas som text. Inga aktiva element eller externa hämtningar från namn. |
| <a id="tf-058"></a>**TF-058** · IT · Text i Gantt i SVG<br>AC-058 | Aktivitetsnamn med citattecken, & och vinkelparenteser samt kontroll av resursanrop | Öppna Gantt i SVG och jämför med inmatningen | Exakt samma tecken visas som text. Inga aktiva element eller externa hämtningar från namn. |
| <a id="tf-059"></a>**TF-059** · IT · Text i tabell i SVG<br>AC-059 | Aktivitetsnamn med citattecken, & och vinkelparenteser samt kontroll av resursanrop | Öppna tabellen i SVG och jämför med inmatningen | Exakt samma tecken visas som text. Inga aktiva element eller externa hämtningar från namn. |
| <a id="tf-060"></a>**TF-060** · IT · Text i PowerPoint<br>AC-060 | Aktivitetsnamn med citattecken, & och vinkelparenteser samt kontroll av resursanrop | Öppna alla tre underlagen i PowerPoint och jämför med inmatningen | Exakt samma tecken visas som text. Inga aktiva element eller externa hämtningar från namn. |
| <a id="tf-061"></a>**TF-061** · IT · Text i SVG med gemensamt arbete<br>AC-061 | Aktivitetsnamn med citattecken, & och vinkelparenteser samt kontroll av resursanrop | Öppna SVG med en gemensam aktivitet i åtskilda spår och jämför med inmatningen | Exakt samma tecken visas som text. Inga aktiva element eller externa hämtningar från namn. |
| <a id="tf-062"></a>**TF-062** · ST · Månad och kvartal i Gantt<br>AC-062 | 30 mars–2 april, idag 7 maj | Byt mellan mars, april, Q1, Q2 och år i Gantt | Rätt två dagar i varje delperiod, hela intervallet i året. Idag i Q2 och år, ingen dubblett. |
| <a id="tf-063"></a>**TF-063** · FT · Överlämning mellan spår<br>AC-063 | A i grupp 1 slutar 10 maj och B i grupp 2 börjar 14 maj | Visa och dölj A → B i hjulet | Från A:s slut till B:s start utan att tillskriva passerade spår arbete. Datum och beroende består. |
| <a id="tf-064"></a>**TF-064** · IT · Paus inom samma spår<br>AC-064 | Förberedelse slutar 10 maj och fortsättning börjar 1 juni i samma spår, plus fristående C | Visa paus i årshjulet och jämför vid återläsning | 11–31 maj är ingen arbetstid för paret. Två ID och rätt riktning. Ingen linje till C. |
| <a id="tf-065"></a>**TF-065** · IT · Årshjul i SVG med eller utan samband<br>AC-065 | Överlämning mellan spår och paus inom ett spår | Exportera årshjulets SVG fyra gånger. Kombinera synlig och dold vy med båda exportvalen. Öppna varje uttag separat | Linjer från slut till start för båda sambanden exakt när exportvalet är på. Oförändrade datum, vy och antal arbeten. När tabell finns jämför även alla dess rader före och efter. |
| <a id="tf-066"></a>**TF-066** · IT · Gantt i SVG med eller utan samband<br>AC-066 | Överlämning mellan spår och paus inom ett spår | Exportera Gantt i SVG fyra gånger. Kombinera synlig och dold vy med båda exportvalen. Öppna varje uttag separat | Linjer från slut till start för båda sambanden exakt när exportvalet är på. Oförändrade datum, vy och antal arbeten. När tabell finns jämför även alla dess rader före och efter. |
| <a id="tf-067"></a>**TF-067** · IT · Årshjul i PowerPoint med eller utan samband<br>AC-067 | Överlämning mellan spår och paus inom ett spår | Exportera årshjulet i PowerPoint fyra gånger. Kombinera synlig och dold vy med båda exportvalen. Öppna varje uttag separat | Linjer från slut till start för båda sambanden exakt när exportvalet är på. Oförändrade datum, vy och antal arbeten. När tabell finns jämför även alla dess rader före och efter. |
| <a id="tf-068"></a>**TF-068** · IT · Gantt i PowerPoint med eller utan samband<br>AC-068 | Överlämning mellan spår och paus inom ett spår | Exportera Gantt i PowerPoint fyra gånger. Kombinera synlig och dold vy med båda exportvalen. Öppna varje uttag separat | Linjer från slut till start för båda sambanden exakt när exportvalet är på. Oförändrade datum, vy och antal arbeten. När tabell finns jämför även alla dess rader före och efter. |
| <a id="tf-069"></a>**TF-069** · FT · Överlämning och paus på tidsaxeln<br>AC-069 | Överlämning 10–14 maj mellan spår och paus 10 maj–1 juni inom ett spår | Visa och dölj båda linjerna i Gantt | Rätt ändpunkter. Glappen förlänger inga staplar. Beroenden och datum finns kvar. |
| <a id="tf-070"></a>**TF-070** · UT · Datumgräns<br>AC-026, AC-030 | En dag 29 februari 2028 samt ett intervall som korsar årsskiftet | Skär mot vald period och flytta lokal dag över midnatt. Upprepa efter vila | En dag förblir synlig, inga förskjutningar eller kopior. Idag följer ny lokal dag. |
| <a id="tf-071"></a>**TF-071** · IT · Avvisa fel före byte<br>AC-035 | Osparat arbete samt filer med okänd version, saknat fält, dubblett-ID, 31 april och saknad referens | Öppna varje variant separat och därefter en giltig överlappande plan | Varje fel anges och inget byts delvis. Giltigt överlapp godtas efter bekräftelse. |
| <a id="tf-072"></a>**TF-072** · IT · Annan lokal plan<br>AC-043, AC-044 | DEP-004 och DEP-007 klara, sparad A och öppen B | Aktivera lagring på nytt, avböj ersättning och prova även en nyare lokal kopia | A förblir intakt, inget falskt sparbesked. B kan sparas som fil. Exakt överskrivningsregel följer DEP-007. |
| <a id="tf-073"></a>**TF-073** · UAT · Förklara en plan<br>AC-026, AC-027, AC-029, AC-033 | Planerare och kollega, tät maj med beroendet A före B | Jämför Q1 och Q2 med idag 7 maj, fördjupa maj enskilt och återgå till översikten. Låt kollegan hitta rätt par i översikten och låt gruppen ange och ändra prioritet | Idag syns i båda lägena med markör endast i Q2. Samma urval efter återgång. Rätt överlapp, aktör och riktning kan återges utan extra lista utanför planen. Gruppens val kan läsas tillbaka. |
| <a id="tf-074"></a>**TF-074** · UAT · Återuppta eget arbete<br>AC-024, AC-025, AC-034, AC-035 | Planerare med tom plan | Skapa A och B, återöppna via JSON, ändra A och avbryt ett nytt filbyte | Endast avsedd ändring består och planen går att fortsätta använda utan lokal aktivering. |
| <a id="tf-075"></a>**TF-075** · UAT · Skilja del från beroende<br>AC-040 | A har en del D och föregås av B | Låt användaren visa sammanhanget för A och återgå till översikt | D känns igen som del och B som föregångare. Inget beroende uppstår bara genom hierarkin. |
| <a id="tf-076"></a>**TF-076** · UAT · Läsa delat årshjul<br>AC-036, AC-065 | En mottagare utan appen och två Q2-uttag | Låt mottagaren identifiera överlämning, paus och samtidighet i bilden med linjer och jämföra bilden utan | Rätt par och riktning i första bilden, samma arbeten men inga linjer i andra. |
| <a id="tf-077"></a>**TF-077** · UAT · Läsbar helhet efter utökning<br>AC-045, AC-046, AC-047, AC-048, AC-049, AC-051 | Tät plan, årsskifte, gemensamt arbete, valda Q1-diagram och DEP-005 klar | Låt mötesledaren själv ta ut alla tre vyer i båda formaten, öppna samtliga sex uttag externt och jämför med en fryst lista per ID | Båda diagramtyper i båda formaten följer Q1. Båda tabellerna omfattar helplanen. Inga bortfall, extra poster eller felkopplingar. |
| <a id="tf-078"></a>**TF-078** · IT · Otillåtet djup i sparfil<br>AC-040 | Öppen giltig plan och JSON med del under del | Försök läsa in filen och öppna därefter giltig plan med en nivå | Fel för djupet utan delbyte. Giltigt hierarkidjup kan återläsas. |
| <a id="tf-079"></a>**TF-079** · IT · Lokal kopia går inte att läsa<br>AC-043, AC-044 | Skadad lokal kopia samt giltig JSON i stödd miljö | Välj öppna, återgå efter felet och läs in JSON | Ingen delvis öppnad plan och ingen automatisk skrivning. Filen återställer arbetet. |
| <a id="tf-080"></a>**TF-080** · ST · Plan från tom fil till återstart<br>AC-024, AC-034 | Tom plan med lokal lagring av | Skapa samtidiga namnlika arbeten, ladda ned, återöppna och byt aktörer på endast ett | Unika ID och korrekt aktör per aktivitet efter nytt filvarv. Ingen beroendeändring. |
| <a id="tf-081"></a>**TF-081** · KVAL · Skydd vid avbrott<br>AC-035 | Plan med osparad ändring och sparad jämförelsekopia av tidigare läge | Avbryt ett filbyte och försök sedan läsa en skadad kopia | Alla osparade värden och relationer återstår utan att tidigare fil ändras. |
| <a id="tf-082"></a>**TF-082** · ST · Samma prioritering i två vyer<br>AC-026, AC-030, AC-033 | Två samtidiga aktiviteter med namnlika aktörer och riktat beroende | Ändra prioritet och växla årshjul, Gantt och tillbaka | Rätt aktivitet har kvar sitt val. Båda vyerna återger samma intervall, aktörer och riktning. |
| <a id="tf-083"></a>**TF-083** · KVAL · Läsbarhet mellan vyerna<br>AC-027, AC-028, AC-031 | 50 aktiviteter på 5 respektive 10 spår med gemensamt aktörspar | Låt läsare matcha aktiviteter i hjulet mot listan och aktörsparet i Gantt | Inget bortfall i hjulet, inga förväxlade aktörer i någondera vyn. |
| <a id="tf-084"></a>**TF-084** · KVAL · Läsbar fristående bild<br>AC-036 | Årshjul med 50 aktiviteter på 5 och 10 spår | Öppna SVG på avsedd visningsstorlek och matcha namn utan interaktion | 50 av 50 rätt i vardera årsbilden. Anteckna skärmstorlek och tveksamma hänvisningar enligt DEP-003. |

<a id="validering"></a>

### Validera mot verksamhetens behov

Basvärden saknas. Prova först med användare och upprepa efter första verkliga planeringstillfället. Spara avvikelser per del och bedöm hela målet först när samtliga tillämpliga delar kan observeras. Mätförslagen i respektive MAL är öppna för produktägaren.

| Plan | Behov och mål | Upplägg |
|---|---|---|
| VAL-001 | BEH-001 → MAL-001 | Låt en planerare visa dagens läge i varje tillgänglig period, även utanför urvalet. Jämför med kalenderfacit. Komplettera med två år och korta Ganttperioder i LEV-005. |
| VAL-002 | BEH-002 → MAL-002 | Låt två läsare var för sig ange alla arbeten den 7 maj med rätt spår och aktörer. Jämför per ID och räkna även extra svar. |
| VAL-003 | BEH-003 → MAL-003 | Pröva riktningen mellan två arbeten i LEV-004. Bedöm hela målet först när även en del kan skiljas från ett beroende i LEV-005. |
| VAL-004 | BEH-004 → MAL-004 | Låt planeraren återuppta via fil utan lokal aktivering. Utöka med frivillig kopia, återöppning och radering i LEV-005. Jämför plan och beständiga poster. |
| VAL-005 | BEH-005 → MAL-005 | Använd motfallet i MAL-005. Prova först med hjul och därefter separat med Gantt. Dokumentera gruppens motivering, de fyra svaren och återlästa val per aktivitet. |
| VAL-006 | BEH-006 → MAL-006 | Ge mottagaren enbart hjul-SVG först. Komplettera med övriga fem uttag i LEV-005. Stäm av samtliga mot källplanen före helhetsbedömning. |
| VAL-007 | BEH-007 → MAL-007 | Låt samma person ändra ett arbete från tom start och efter återläsning. Jämför de två resultaten med avsedd ändring. |
| VAL-008 | BEH-008 → MAL-008 | Låt planeraren reda ut en tät månad. Be sedan en kollega peka ut samma arbeten utan muntlig hjälp och jämför namn, tid och spår. |

### Urval för omprov

Följ ändrade krav, kriterier och villkor till berörda prov i både föregående och aktuell revision. Dokumentera motiv även för bortval. Vid osäkerhet om gemensamt format, identitet, datum eller dataskydd breddas urvalet. Vid okänd påverkan prövas samtliga tillämpliga flöden.

- Ändrad textbehandling berör TF-054–061. Ett fel i ett enskilt uttag kräver även kontroll av gemensam textbehandling.
- Ändrad linjeexport berör TF-065–068. Kontrollera även att plan och tabell är oförändrade.
- Ändrat datumvillkor berör TF-032, TF-039, TF-063–064, TF-069 och TF-070. Skilj regeln om samma dag från frågan om aktörsvarning.
- Ändrad sessionsgräns berör TF-043–044, TF-055, TF-072 och TF-079. Upprepa TF-034–035 för att skydda filvägen.

Inga tidigare produktbevis finns att återanvända. Efter framtida ändringar ska bevis granskas mot rätt version, miljö, testfall och berörda revisioner.

[Till kravmatrisen](#plan)

## Behovsvy · härledd ur revision 11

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
- **BES-008 · V8 · Tillåt överlapp inom spår** — Flera aktiviteter i samma spår får pågå samtidigt. Spåret medför inget krav på tidsföljd. För uttrycklig överlämning gäller BES-021.
- **BES-009 · V9 · Fyra prioritetsval** — Använd Hög, Normal, Låg eller Ej angiven. Ej angiven är skilt från Normal.
- **BES-010 · V8 · Parallella bågar i aktörsspåret** — Årshjulet visar överlappande aktiviteter i samma aktörsspår som parallella bågar inom det spåret. Beslutet gäller årshjulet och lämnar Gantts utformning öppen.
- **BES-011 · V10 · Eget arbete och kommunikation** — Utgå från 5–10 spår och upp till 50 aktiviteter som provprofil för både eget arbete och presentation. Ingen hård maxgräns eller beslutad gräns för samtidighet.
- **BES-012 · V11 · Översikt och fördjupning** — Visa namn där de ryms, annars nummer med matchande lista. Vid månadsklick eller zoom ska täta aktiviteter kunna skiljas åt med synlig förankring i hjulet. Exakt rörelse och utformning är öppna.
- **BES-013 · V12 · JSON och frivillig lokal kopia** — JSON är ordinarie sparfil. Tillåt aktivering av lokal lagring för den aktuella sessionen. En ny session börjar med automatisk lagring avstängd. Erbjud radering av lokal kopia.
- **BES-014 · V13 · Neutral återstart** — Erbjud öppning eller radering av lokal kopia utan att visa planens namn eller innehåll före val. Automatisk lagring förblir av tills den aktiveras igen.
- **BES-015 · V14 · Gemensam aktivitet** — För två intilliggande aktörsspår ska det gå att visa en gemensam aktivitetsbåge över båda. För åtskilda spår ska användaren kunna växla. Växlingen preciseras i BES-019.
- **BES-016 · V15 · Första omfattning** — Första delen ska omfatta skapa, prioritera, granska årshjul och återuppta via JSON. Dessutom ingår SVG-export av årshjulet samt en Ganttvy. Fördelningen preciseras i BES-017. V15 avgör inte när SVG-export av Gantt eller tabell ska levereras.
- **BES-017 · V16 · Helår först** — Gantt visar helår i första delen. Månad, kvartal och 24 månader tillkommer i nästa. Årshjulets kvartal påverkas inte.
- **BES-018 · V17 · Överlämning och paus** — Visa beroenden och rådgivande datumvarningar i första delen. En linje ska kunna visas från slutet på ett arbete till starten på nästa, inom eller mellan spår. Delaktiviteter följer senare.
- **BES-019 · V18 · Behåll spårordningen** — Markera samma aktivitet i de två åtskilda spåren och låt användaren växla fokus mellan dem utan att flytta spår. Gemensam markering visar identitet. Riktningslinjer reserveras för olika aktiviteter. Detta undviker omplacering och gör det lätt att följa arbetet.
- **BES-020 · V19 · Eget exportval** — Visa överlämningar och pauser i årshjul och Gantt. Vid export av diagram ska användaren kunna ta med eller utelämna linjer oberoende av aktuell visning.
- **BES-021 · V20 · Överlämning samma dag** — När efterföljaren börjar samma kalenderdag som föregångaren slutar visas ingen datumvarning. Tidigare start ger datumvarning. Valet påverkar inte om en aktör deltar samtidigt.
- **BES-022 · V21 · Nytt lagringsval** — Automatiskt lokalt sparande ska vara avstängt vid öppning, efter omladdning och efter byte till annan plan. Den sparade kopian kan öppnas eller raderas. Återaktivering kräver nytt aktivt val.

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
| FK-019 | Visa slut till start | AKR-003, BES-018, BES-020 | Utkast |
| FK-020 | Välja linjer vid export | AKR-006, FK-019, BES-020 | Utkast |

¹ Länkarna anger ursprung (Derives), utom de fyra märkta med (S) där raden är avsedd att uppfylla hela villkoret (Satisfies). Markeringen anger relationstyp, inte verifiering.

### Prövning av målvägar

- Prioritering kräver både överblick, förståelse av samband och möjlighet att ange prioritet. Enbart visning räcker inte. Gruppen avgör vad som går först.
- Båda tvåårsvyerna behövs. Hjul stödjer jämförelse och Gantt visar kontinuitet. Pröva 20 december–10 januari som en enda aktivitet i tabellen.
- Båda exportformaten krävs för alla tre underlag. Vid trängsel i PowerPoint föreslås flera bilder med upprepade tabellrubriker för att undvika bortfall.
- Återupptagning kan ske via fil eller efter aktivt val via lokal lagring. Filvägen måste fungera även när lokal lagring saknas. Båda funktionerna ingår.
- Alla krav saknar ännu Task. Se prov under P5. Uppgifter planeras i P6.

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

BES-016 anger det minsta innehållet. Fördelningen har preciserats genom V16–V18.

En aktivitet i två intilliggande aktörsspår kan visas med en gemensam båge (FK-018). Två olika samtidiga aktiviteter i samma aktörsspår kräver separata parallella bågar (FK-015). Den ena regeln får inte dölja den andra.

### Förslag till visuell fördjupning · FK-017

När användaren väljer maj ligger årshjulet kvar. De täta etiketterna flyttas ut i läsordning. Varje etikett får en tunn linje till sin ursprungliga båge. Bågens datum och spår ligger stilla. Vid återgång samlas etiketterna igen. Övergången kan även ske utan rörelse. Den statiska exporten ska gå att läsa med nummer och lista.

### V4–V9 · scenarier att pröva

A pågår 1–10 maj. B pågår 5–15 maj om inget annat anges. A → B betyder att A ska föregå B. Besluten avser vad som visas i appen. V19 gäller sambandslinjer. Varningssymboler i exporter är fortfarande öppna.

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
