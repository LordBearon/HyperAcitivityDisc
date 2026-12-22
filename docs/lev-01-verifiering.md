# LEV-01 · Verifiering av kandidat

Basen är cf39e4d. LEV-01 är aktiv. T-004–T-013 är integrerade på kandidatgrenen efter lokala tester och avgränsningskontroll per uppgift. T-014 är pågående. Oberoende granskning, acceptans och release återstår.

## Reproduktion

Använd Node 22 eller senare, Python 3.12 och PyYAML. Kör `python tools/work.py validate`, `python -m unittest discover -s tests`, `npm run build` och `npm test`. Bygget skapar `dist/hyperactivitydisc.html`. För webbläsarproven behövs dessutom Playwright för Python och Chromium.

- `python tests/offline.py` kör ett isolerat HTTP-prov med avstängd nätåtkomst. Playwright svarar direkt på startsidans adress med den byggda filen. Inga externa resurser krävs.
- `python tests/offline.py --file` provar direktöppning på en dator som tillåter file://. Det provet kunde inte genomföras i den hanterade miljön. Chromium gav ERR_BLOCKED_BY_ADMINISTRATOR vid navigering.

## Lokalt resultat

Matrisen har 204 noder. Alla 17 Python-tester och 29 JavaScript-tester i 8 filer passerade. Lint och deterministiskt bygge passerade. Chromium med 1440 × 960 pixlar klarade HTTP-provet utan externa anrop. Tabellen anger vilka delar som provats maskinellt. Den ger ingen slutlig acceptans av hela testfall.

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

Vid granskning används respektive uppgifts föräldrarevision som bas för `work.py slice T-xxx --profile review --base <bas>`. Registrera evidens och eventuella avvikelser i matrisen efter oberoende granskning. Behåll LEV-01 aktiv tills öppna prov och produktägarens acceptans har hanterats.

## T-015 · Omprov efter granskning av 016c3e4

Produktägaren meddelade att de egna kontrollerna var godkända. Exakt provomfattning angavs inte. Följande omprov kördes i Chromium över lokal HTTP vid 1440 × 960.

- AVV-001. Nekad nedladdning behöll osparat läge. Nästa import krävde bekräftelse och avböjt byte behöll spåret. Efter lyckad hämtning kan användaren själv bekräfta sparad fil.
- AVV-002. Medurs drag från 10 januari 2028 genom 179°, 181° och 240° stannade i 2028. Återläst startdag var 10 september.
- AVV-003. Referenser för 1 januari och 31 december i samma spår separerades med 102 px i höjdled.
- AVV-004. Med 50 samtidiga aktiviteter på 5 spår låg första referensen inom arbetsytan med 16 px hög textruta mot tidigare 5 px. Överblick och lässtorlek kan växlas.

Ordinarie webbläsarprov passerade. T-014 kvarstår för separat granskning och återstående validering. Direkt file://-öppning var fortsatt blockerad i denna miljö.
