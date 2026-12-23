# LEV-01 · Verifiering av kandidat

Historiskt provunderlag för PR #8. Aktuellt läge och evidens genereras med `python tools/work.py report` på vald revision. Se [metod v0.6.4](AI-driven_krav-_och_leveransstyrning_v0.6.4.md).

## Reproduktion

Använd Node 22 eller senare, Python 3.12 och PyYAML. Kör `python tools/work.py validate`, `python -m unittest discover -s tests`, `npm run build` och `npm test`. Bygget skapar `dist/hyperactivitydisc.html`. För webbläsarproven behövs dessutom Playwright för Python och Chromium.

- `python tests/offline.py` kör ett isolerat HTTP-prov med avstängd nätåtkomst. Playwright svarar direkt på startsidans adress med den byggda filen. Inga externa resurser krävs.
- `python tests/offline.py --file` provar direktöppning på en dator som tillåter file://. Samma flöden körs med nät av och på, med anropskontroll från start i varsin ren profil (TF-050). Vid det första provet i den hanterade miljön gav Chromium ERR_BLOCKED_BY_ADMINISTRATOR vid navigering.

## Lokalt resultat

Vid det första provet kördes Chromium vid 1440 × 960 via isolerad HTTP. Tabellen visar delprov. Fullständig acceptans kräver separata belägg.

| TF | Utförd kontroll | Kvar att bedöma |
|---|---|---|
| 024, 025, 054, 056 | Skapa, avbryt, validera och återläs specialtecken | Lokal start och namnlika aktiviteter i användarprov |
| 026, 027, 029, 030, 031, 070 | Kvartalsklipp, årsskifte, skottdag, aktörsidentitet, månadsfokus och återgång | Midnatt efter vila och läsprov |
| 028, 083, 084 | 50 objekt på 5 och 10 spår, båda vyer och numrerade SVG-namn | Läsare matchar 50 av 50 utan klick och jämför aktörspar. Ange skärmstorlek och eventuella tveksamheter enligt DEP-003 |
| 032, 033, 063, 064, 069, 082 | Riktning, prioritet, datumgränser, paus och överlämning, visa och dölj linjer | Följ relationerna visuellt i båda riktningar |
| 034, 035, 071, 080, 081 | JSON-varv, nekat byte och avvisade fel för version, obligatoriska fält, dubbletter, datum och referenser | Avbrutet systemfilval, återuppta efter bekräftat byte i ny lokal session |
| 036, 057, 065 | Avbryt export, XML-inläsning, helår och Q2 samt alla fyra kombinationer av vy- och exportlinjer | Kontrollera text, riktning, paus och tät bild i fristående visare |
| 050, 086 | Mörk start, ljust läge, palett och typsnitt via JSON, ingen lokal autosparning | Kontrollera SVG-tema, direkt filstart och nätlogg även med anslutning |
| 085 | Båda vyerna, flytt, spårbyte, start- och slutändring samt Esc utan ändring | Komplettera med manuell kontroll av datumtips |
| 073, 074, 076 | Delflöden ovan | Genomför användar- och mottagarprov enligt pilotunderlaget |

Registrera granskningsutfall i matrisen. LEV-01 är under granskning. Håll beslut om acceptans åtskilda från tekniska omprov.

## T-015 · Omprov efter granskning av 016c3e4

Produktägaren meddelade att de egna kontrollerna var godkända. Exakt provomfattning angavs inte. Följande omprov kördes i Chromium över lokal HTTP vid 1440 × 960.

- AVV-001. Nekad nedladdning behöll osparat läge. Nästa import krävde bekräftelse och avböjt byte behöll spåret. Efter lyckad hämtning kan användaren själv bekräfta sparad fil.
- AVV-002. Medurs drag från 10 januari 2028 genom 179°, 181° och 240° stannade i 2028. Återläst startdag var 10 september.
- AVV-003. Referenser för 1 januari och 31 december i samma spår separerades med 102 px i höjdled.
- AVV-004. Med 50 samtidiga aktiviteter på 5 spår låg första referensen inom arbetsytan med 16 px hög textruta mot tidigare 5 px. Överblick och lässtorlek kan växlas.

Ordinarie webbläsarprov passerade. T-014 kvarstår för separat granskning och återstående validering. Direkt file://-öppning var fortsatt blockerad i denna miljö.

## T-014 · Verifiering inklusive direkt file:// på pilotgren (49afd14)

Körd på kombinerad bas `d5b643a` (`delivery/lev-01` `3c8a6a1` + metodrevision `16a1035`) med kompletterade T-014-tester i `49afd14`.

- `npm run build`: OK (`dist/hyperactivitydisc.html`, 13 moduler, deterministiskt offlinebygge).
- `npm test`: OK (lint 24 JS/MJS-filer, 32/32 JS-tester PASS inkl. april-varning för TF-032 och namnlika aktiviteter för TF-025/TF-080).
- `python -m unittest discover -s tests`: OK (27/27 Python-tester PASS inkl. metodmotorn).
- `python tests/offline.py` (isolerad HTTP, `http://localhost/`, Chromium 1440 × 960): PASS. Omfattar 50 aktiviteter på 5 och 10 spår, båda vyer, 4 SVG-linjekombinationer, ljust/mörkt SVG-tema med Georgia-typsnitt och specialtecken (TF-057/TF-086), obekräftad nedladdning behåller importskydd (AVV-001/TF-035), drag/handtag/spårbyte/Esc i båda vyer (TF-085), paus/överlämning samt en begränsad kontroll med `offline=False` vid start och SVG-export av tom plan (delprov TF-050).
- `python tests/offline.py --file` (direkt `file://`-öppning av `dist/hyperactivitydisc.html`, Chromium 1440 × 960): PASS. Samma svit och begränsade nätkontroll utan `ERR_BLOCKED_BY_ADMINISTRATOR`. Den senare korrigeringen av testet kör hela sviten även online via file://; tidigare PASS är inte belägg för det utökade provet.
- `work.py check-scope T-014 --base d5b643a`: OK.

**Kvarstår för fullständig LEV-01-acceptans (ej tekniskt automatiserbart):** mänskliga läsprov 50 av 50 utan klick i 5 och 10 spår (TF-028/TF-083/TF-084 enligt DEP-003), användar- och mottagarprov utan appen enligt pilotunderlaget (TF-073/TF-074/TF-076), oberoende slutgranskning samt produktägarens baslinje- och G5-beslut.

