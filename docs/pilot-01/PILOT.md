# Pilotprotokoll · P1 · 2026-12-22

Bas main fbcc8269c61fe65ce8e994753294206b73d27069. De två startrevisionerna berörde endast README.md. Projektkälla b449a83, revision 1. Källreferat SRC-001–002 från produktidén, SRC-003 från README och SRC-004–005 från första svarsrundan.

| Kontroll | Förväntat | Observation |
|---|---|---|
| HTM [work.py](https://github.com/LordBearon/HyperTraceMatrix/blob/31d7bad/tools/work.py) på omserialiserad kopia | Läsbar, inga strukturfel | validate gav inga fel, frågor eller varningar. Import i grafiskt gränssnitt återstår. |
| next | Inga uppgifter före P6 | Tom lista |
| impact SRC-004 | Prioritering och export | BEH-005, BEH-006, MAL-005 och MAL-006. Övriga behov låg utanför direkt härledning. |
| Oberoende kontroll | Alla 7 behov har mål | Bekräftat vid omgranskning. Se AVV-001. |

**AVV-001 · stängd före första incheckning.** MAL-002, risk för missvisande underlag vid G1. Facit är aktivitet A med aktör X och B med Y. Byt aktörerna. Separata listor över aktiviteter och aktörer gav fortfarande rätt mängder. Orkestratorn ändrade till jämförelse per aktivitet, spår och aktör. Oberoende granskare bekräftade två felkopplingar vid manuellt omprov. Avser endast mätmetoden.

Projektfil 18 395 UTF-8-byte inklusive radbrytningar. Total tid och tokens saknar tillförlitlig mätning. Inför P7 fryses samma plan och uppgifter för A nuvarande arbetssätt, B strikt filtrering och C fyra kontextlager med fri fördjupning. Använd samma modell och separat facit. Registrera tid, byte, tokens inklusive omtag, fel och täckning var för sig. Inget besparingsresultat ännu.

P7 återstår inklusive ändringsprov, negativa prov, budget, oberoende helhetsgranskning och överlämning. Inga produktprov eller acceptansbeslut.

## P2 · revision 2 · 22 december 2026

Projektkälla 36df237, 64 733 UTF-8-byte. Revision 1 bevarad som baslinje. SRC-006 avser produktägarens svar på tre vägval. Interaktiva svar i chatten dokumenteras först efter aktivt val.

På omserialiserad kopia gav validate noll fel och varningar. De 48 öppna frågorna gäller saknade leverans- och testkopplingar för 24 krav. next gav inga uppgifter.

Manuell kontroll av impact före incheckning fann två brister. Prioritetens påverkan på sparfilen och tvåårsvyernas påverkan på export saknades. PowerPoint-beslutet nådde samtidigt SVG via ett för brett användarkrav. Rättat i projektkällan och omprövat.

| Start | Faktiskt urval efter rättning, utöver startpunkten |
|---|---|
| BES-001 | AKR-005, FK-007, FK-008, IFK-002 |
| BES-002 | FK-012 |
| BES-003 | FK-001, FK-002, FK-011, FK-012, BR-002 |

Urvalen anger vad som ska bedömas vid ändring. Formellt ändringsprov i isolerad kopia och oberoende P2-granskning återstår.

## P2 · revision 3 · 22 december 2026

Projektkälla 75c5d42, 118 437 UTF-8-byte med tidigare baslinjer. SRC-007 ersätter antagandet att V6 skulle besvara rollfrågan. Separat beslut om roller återstår. V6 kompletterar V1 med valbar visning av samtidighet utan automatisk resursbedömning.

På omserialiserad kopia gav validate noll fel och varningar, 52 öppna frågor om leverans och test för 26 krav. next var tom. impact för BES-004 nådde FK-006, BR-003, FK-008 och IFK-002. BES-005 nådde FK-005, FK-008 och IFK-002. BES-006 nådde FK-013 och BR-003. Det är öppet om inställningen ska följa med i sparfilen.

Fem förväntade utfall finns i index för kommande provdesign. Inga produktprov körda.

## P2 · revision 4 · 22 december 2026

Projektkälla 25dce76, 180 149 UTF-8-byte med tidigare baslinjer. SRC-008 preciserar samtidig visning inom ett spår. V8 avgör inte när datumvarningen ska visas vid byte samma dag.

På omserialiserad kopia gav validate noll fel och varningar, 56 öppna frågor om leverans och test för 28 krav. next var tom. impact för BES-007 nådde aktörsval, sparande och aktörsvarning. BES-008 nådde även läsbarhetskravet och båda exportformaten. BES-009 nådde prioritet, sparande och importskydd. Manuell kontroll återstår av om prioritet ska synas i respektive export. Inga produktprov körda.

## P2 · revision 5 · 22 december 2026

SRC-009 preciserar V8. På omserialiserad kopia gav validate noll fel och varningar samt 58 öppna frågor om leverans och test för 29 krav. next var tom. impact för BES-010 nådde FK-015 och båda exportkraven FK-011 och FK-012. Ganttkravet FK-002 förblev utanför urvalet. Kontrollfallet 5–10 maj i index är planerat, inget produktprov har körts.

## Revision 6 · avskilt arbetsutkast

[931cca4](https://github.com/LordBearon/HyperAcitivityDisc/blob/931cca4209dc43022185b4f841910126d845a1d3/docs/pilot-01/project.json) innehåller V10–V12 och ett preliminärt P3-utkast. Två delprov fångade fel aktör på rätt båge och skrivskyddad återläsning. Omprov av AC-004 och AC-006 samt fördjupning och radering i AC-022 och AC-023 genomfördes på utkastet. V15 har sedan ändrat omfattningen. Utkastet är historiskt. Dess 38 planeringskoder är reserverade i usedCodes. Fortsätt inte från dess status eller fördelning av leveranser.

<a id="p2-revision-7"></a>

## P2 · revision 7 · kompletterande granskning

**Uppdrag och bas.** Utgångspunkt [revision 5](https://github.com/LordBearon/HyperAcitivityDisc/blob/03f71da7b98ad741c26a15a704dbfafc95585696/docs/pilot-01/project.json) med 112 relationer. Revision 7 behåller P2-delen av revision 6, tar in V13–V15 och lämnar P3 utanför aktiv källa. Inga produktprov. Inga beslut om G1 eller produktacceptans.

### 1 · Huvudmålet

I revision 5 gav impact MAL-005 sju träffar inklusive målet. Endast AKR-005 var nåbart bland användarkraven. Rättningen lägger till vägar till AKR-001, AKR-002 och AKR-003. Det ger 25 träffar inklusive själva målet. Följdverkningar på exempelvis export innebär inte att export är ett villkor i prioriteringsprovet.

Facit är sex specifika vägar via fyra användarkrav i [behovs- och kravvyn](README.md). Ett separat urvalstest prövar de två exakta kant-ID:na per väg i MAL-005.hadGoalLogic.paths. Båda ska finnas, vara Derives och ha obruten riktning från målet via avsett AKR till angiven förmåga. Följ även SRC-004 → BEH-005 → MAL-005 bakåt. Alternativ beslutsväg räcker inte för en bruten kravväg.

| Isolerat prov på kopia | Förväntad strukturell täckning | Utfall |
|---|---|---|
| Alla vägar | Ja | Ja |
| Enbart en av tidsvägarna bryts, provat var för sig | Ja för enskilt scenario | Ja, brytningen identifierad |
| Båda tidsvägarna bryts | Nej | Nej |
| Bryt sista länken till FK-004, FK-006, FK-007 eller IFK-004 var för sig | Nej i fyra fall | Nej i fyra fall |
| Avlägsna valbar FK-013 från urvalet | Ja | Ja |

HTM:s strukturkontroll rapporterade inga fel i dessa motfall. AVV-002 nedan beskriver varför en egen kontroll behövs. Ett komplett urval bevisar inte att en grupp kan prioritera.

### 2 · Alla 112 ursprungliga relationer

Kontrollerade riktning och betydelse enligt [W01, D04-A](https://github.com/LordBearon/HyperTraceMatrix/blob/31d7bad/docs/HTM-W01.md). Samtliga 112 kant-ID:n och ändpunkter är bevarade. Endast fyra typer ändrades. Senare P2-tillägg är 37 länkar och redovisas utanför nämnaren.

| Ursprungliga par | Antal | Bedömning |
|---|---:|---|
| SRC→BEH 12, SRC→BES 10, BEH→MAL 7, MAL→BES 9, MAL→AKR 7 | 45 | Ursprung och precisering. Behåll Derives. |
| BES→AKR 1, BES→BES 1, BES→BR 2, BES→IFK 1 | 5 | Härledda beslut eller delvillkor. BR-003 ensam visar exempelvis inte varningen. |
| AKR→FK 17, AKR→IFK 5, AKR→BR 3 | 25 | Kravdelar. Exempelvis kräver AKR-005 både jämförelse och prioritet. FK-007 ger inte båda. |
| FK→FK 14, FK→BR 6, FK→IFK 3 | 23 | Underlag för innehåll, regler och visning. En export härleds ur vyn. Ingen styrkt startspärr. |
| IFK→FK | 3 | Export och bågar preciserar delar av läsbarheten. Inget enskilt FK täcker både hjul och Gantt. |
| BES→FK | 11 | Sju härledningar kvar. Fyra specificerar hela villkoret enligt nedan. |
| **Summa** | **112** | **108 Derives, 4 Satisfies** |

Satisfies läses som att B uppfyller A i relationen A → B. Detta är avsedd kravtäckning. Ingen status ändrades till verifierad.

- BES-002 → FK-012 omfattar både skalbara PowerPoint-bilder och redigerbar tabell.
- BES-005 → FK-005 omfattar direkt undernivå och utesluter fler nivåer.
- BES-009 → FK-007 omfattar fyra värden där Ej angiven skiljs från Normal.
- BES-010 → FK-015 omfattar separata parallella bågar inom samma aktörsspår.

Övriga sju täcker delar av tvåårsperspektiv (2), datumvarning (1), aktörsvarning (1), gemensamma aktörsval (2) och samtidighet (1). Sammanhängande villkor finns också i andra krav. Depends on introducerar ett exekveringsvillkor, Belongs to ett medlemskap. Inget av dessa följer av att ett krav påverkar ett annat. Inga implementations-, test- eller valideringsobjekt ingår i denna jämförelse.

### 3 · Metodfynd om AND och OR

**MF-01.** [W01](https://github.com/LordBearon/HyperTraceMatrix/blob/31d7bad/docs/HTM-W01.md) och [W02](https://github.com/LordBearon/HyperTraceMatrix/blob/31d7bad/docs/HTM-W02.md) skiljer grafen från planeringsvillkoren. groups beskriver medlemmar, actor och mode. requires kopplar in gruppen i arbetsplanen. [Pythonläsaren](https://github.com/LordBearon/HyperTraceMatrix/blob/31d7bad/tools/work.py) och [modellkoden](https://github.com/LordBearon/HyperTraceMatrix/blob/31d7bad/src/work.js) kräver objekt-ID:n som medlemmar. Grupper kan inte vara medlemmar i andra grupper. En målpost är inte ett färdigt exekveringsbevis.

Metodprov i minnet med en fristående provuppgift och två villkor, ett uppfyllt och ett öppet. AND blockerade. OR utan låst alternativ gav ready. OR med bara det öppna alternativet valt blockerade. OR med bara det uppfyllda gav ready. Frikopplad grupp påverkade inte uppgiften. Grupp i grupp avvisades med Invalid group. Provdata sparades inte i projektet.

För MAL-005 används därför vanliga grafvägar och en lokal, deklarativ regel på målposten. Uttrycket är (FK-001 OR FK-002) AND FK-004 AND FK-006 AND FK-007 AND IFK-004. OR gäller läsning av tid i ett enskilt scenario. Både årshjul och Gantt ska finnas enligt V15. Valbar aktörsvarning får vara avstängd. Båda exportformaten är också beställda. Ompröva uttrycket vid ändrad betydelse eller ersatta kant-ID:n.

**MF-02.** hadGoalLogic och BES-016.hadScope är lokala tillägg. Det senare avgränsar sex befintliga FK utan att förvandla ett senare omfattningsbeslut till ursprung för äldre krav. Följ urvalet separat vid ändring. Båda tilläggen överlevde JSON-omläsning genom HTM:s Model.validate. Varken validate eller impact utvärderar dem som logik. Till dels kan verktyget visa samma träff via en annan väg. Ingen ny verktygsmotor har skapats.

### 4 · Baslinjer och kontext

Mätt med work.py encode, kompakt JSON i UTF-8-byte. Varje rad håller övrigt innehåll konstant. Kolumnen med all historik för revision 7 är en jämförelsekopia.

| Revision | Alla äldre ögonblicksbilder | Utan inbäddad historik | Skillnad |
|---|---:|---:|---:|
| 5 | 177 221 | 50 800 | 126 421 |
| 6 | 271 397 | 98 987 | 172 410 |
| 7 | 333 775 | 70 767 | 263 008 |

**MF-03.** Cirka 78,8 % mindre för hela revision 7 jämfört med upprepad historik. Detta påverkar fullständig filöverföring och förslag som innehåller hela källan. Riktade urval behöver inte ta med baslinjerna. Inga slutsatser om tokenkostnad eller effekt per leverans. Den indragna Git-filen är 91 884 byte.

Tillämpat arbetssätt för piloten är Git-revision före större beslut, tom baselines i den aktiva arbetsfilen och selektiv ögonblicksbild vid avtalad frysning eller fristående utbyte där Git saknas. Arkivera då även projekt-ID, revision och commit. Behåll rev, usedCodes och tidigare Git-objekt. Nackdelen är att en fristående fil inte innehåller historiken. Återläsning av Git-versionerna 03f71da och 931cca4 gav samma projekt som respektive kontrollkopia. För återstart hämtas den önskade revisionens project.json i separat kopia. Kontrollera projekt-ID och revision före jämförelse. Ersätt aldrig aktuell källa direkt med den äldre kopian.

### 5 · Fyra definitioner

| ID | Utgångsläge och rättning | Kontroll vid senare verifiering |
|---|---|---|
| MAL-005 | Beskriv gruppens utfall separat från metod och lösning. | Fyra facitsvar och observerbar återgivning av prioritet. Vänd beroendet för att avslöja gissning efter datum. |
| FK-009 | Beskriv vad användaren kan välja och återfå. Teknikvalet localStorage spåras till SRC-002. | Aktivt val, ändrad plan, neutral återstart, öppning utan återaktivering, radering och bevarad JSON. |
| IFK-004 | Ersätt enbart synlighet med korrekt identifiering i båda vyer. | Matcha namn, tid, spår och aktörer mot facit. Två omkastade aktörer ska ge två fel. |
| FK-015 | Behåll ägarens uttryckliga bågform för årshjulet. Ta bort styrning av beräkningsmetod och radier. | Två urskiljbara bågar 5–10 maj i samma spår, med oförändrade ändpunkter och antal spår även utan varning. |

### 6 · Oberoende kontroll och omprov

Orkestratorn ansvarade för rättningarna. Separat granskare i ren kontext kontrollerade projektfilerna mot källreferat, beslut, metod och egna motfall.

- **AVV-002 · hög · MAL-005.** Radering av AKR-005 → FK-007 gav fortsatt träff via BES-009. Ersatte kontroll av enbart nåbarhet med exakta vägar genom AKR. Granskaren bröt de tio unika länkarna en i taget. Rätt grenar upptäcktes i samtliga fall. Omprov godkänt.
- **AVV-003 · BES-016.** Fritext blandade ihop Ganttvy och SVG-export. Sex avgränsade poster i hadScope skiljer nu årshjulets SVG från Gantt. Omprov godkänt.
- **AVV-004 · FK-009, FK-011, FK-012, FK-015 och FK-018.** Förtydligade positivt sparutfall, format, omfattning och gemensam båge. Rättade teknikens källhänvisning. Omprov godkänt.

**Kontrollresultat.** 80 aktiva objekt och 149 länkar. 34 krav. validate gav noll fel och varningar, 68 öppna frågor om leverans och test. next gav inga uppgifter. JavaScript-modellens återläsning och Python-kontroller är genomförda. Grafisk webbläsarimport, produktprov, P7 och G1 återstår. Tidsåtgång och faktiska tokens saknar tillförlitligt mätvärde. P3 är pausad.
