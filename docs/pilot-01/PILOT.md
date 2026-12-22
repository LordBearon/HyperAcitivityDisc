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

<a id="p3"></a>

## P3 · revision 8 · 22 december 2026

Produktägaren godkände P2 för fortsatt metodpilot. [Källa 0f1c7c2](https://github.com/LordBearon/HyperAcitivityDisc/blob/0f1c7c208b3e8e24b3fe630fd0c41c0ec026a729/docs/pilot-01/project.json). Samtliga 80 P2-objekt och 149 relationer är identiska med revision 7. De 38 reserverade koderna från det avskilda utkastet är fortsatt spärrade. PILOT-01 och metodkort v0.3 är oförändrade.

### Avgränsning och kontroll

Tre Epics samlar användarutfallen. En Epic kan gå över båda leveransdelarna. Varje Story hör till exakt en Epic och en föreslagen del. Antalet Stories styrs av självständiga utfall. Produktägaren har beslutat om minimiinnehåll i V15. Övrig fördelning är ett förslag.

| Kontroll | Facit | Observerat |
|---|---|---|
| Spårbarhet | Obruten väg till SRC, BEH, MAL, AKR samt AC per Story | 16 av 16 |
| Direkt täckning | Varje krav har både Story och identifierbart kriterium | 34 av 34, samtliga 30 AC har krav och Story |
| Första delen | Alla sex poster i BES-016.hadScope | 6 av 6 når LEV-004. Granskade innehållet separat, inklusive AC-036 för SVG av hjulet. |
| Delning | En definition per krav | 21 krav i båda delar, 10 i flera Epics. Antalen överlappar. |
| Läsbarhet | Accepterad modell och förlustfri omläsning på kopia | HTM:s modellvalidering, serialisering och återläsning stämmer. Ingen grafisk import körd. |
| validate och next | Ingen Task innan P6 | Inga fel eller varningar, 34 öppna TF-frågor. Inga kandidater. |

### Metodfynd MF-04 · Påverkan är bredare än acceptans

Direkta relationer lagras en gång. Krav → Story anger vilka flöden som berörs. Krav → AC preciserar vilket utfall som härletts från kravet. Story → AC anger sammanhang. Story → Epic använder Belongs to och Story → LEV använder Implements. Urvalet kan läsas från noder och riktade relationer utan specialfunktion för delleverans. Inga nya profilspecifika fält för P3.

Motfall på kopia. Ta bort FK-011 → AC-046. validate gav fortfarande noll fel och impact nådde AC-046 via US-024, trots att den specifika kopplingen saknades. Direkt kontroll avslöjade bortfallet. Kräv både korrekt par och rätt Story vid omprov. På samma sätt kan FK-018 nå första SVG-uttaget via det breda exportkravet. Gemensam aktivitet i SVG prövas särskilt i AC-051 senare. En träff i impact flyttar inte in en funktion i första delen.

FK-011 kräver AC-036 för första SVG-uttaget och senare AC-045, AC-046 och AC-051. Bedöm varje del med eget utfall och aktuell evidens i P5–P7. Behåll helkravet öppet tills alla tillämpliga delar och integrationer är styrkta. Motsvarande gäller återkommande kvalitetskrav. AC-050 och AC-053 är villkorade av att förslaget IFK-003 antas. Inga produktbevis finns.

### Oberoende omprov

Orkestratorn rättade följande före incheckning. Separat granskare bekräftade samtliga tre rättningar och de 30 kriteriernas direkta kopplingar.

- **AVV-005.** Gemensam aktivitet, aktörsinställning och varning kunde blockera varandra. Separata utfall i US-016, US-022 och US-023.
- **AVV-006.** En gemensam aktivitet kunde dubbleras i export utan att upptäckas. AC-051 och AC-052 kontrollerar identitet och aktörer separat för SVG och PowerPoint.
- **AVV-007.** Prioritering förlitade sig på textreferens till annat kriterium. AKR-002, FK-004 och IFK-004 är kopplade direkt till US-013 och AC-033 med eget facit.

Kompakt projektkälla 212 002 UTF-8-byte, indragen Git-fil 283 569 byte. Total tid och tokens ej uppmätta. Dokumentkontrollen ersätter inte P7, G1 eller produktprov.

<a id="p4"></a>

## P4 · revision 9–10 · 22 december 2026

[Revision 9](https://github.com/LordBearon/HyperAcitivityDisc/blob/4d6c4ee2f54762c5e7bb757ad2e7311685b0b892/docs/pilot-01/project.json) tog in V16–V18. [Revision 10](https://github.com/LordBearon/HyperAcitivityDisc/blob/07702d3bf50ccb7c00fc8581420c50705f8303d6/docs/pilot-01/project.json) omfattar även V19–V21. Tekniska val är förslag. Metodkort och följeorder har samma SHA-256 som vid pilotstart.

### Kontroller på arbetskopior

- Sex explicita vägar för MAL-005 samt samtliga sex ursprungliga V15-poster når avsedda objekt. TK-001–008 har direkta Story-, AC-, risk- och arkitekturkopplingar. Samtliga 16 Stories har samma kravurval direkt och via sina kriterier.
- 184 objekt, 669 länkar. 44 krav och 46 kriterier. validate gav inga fel eller varningar i dokumentfilen. 44 frågor gäller TF inför P5. next gav inga kandidater. Modellens JSON-omläsning stämde. Ingen grafisk import eller produktkörning.
- Beslutsvillkoret DEP-002 gäller dokumenterad regel, med 9, 10 och 11 maj mot slutdatum 10 maj i AC-032. Verified avser endast att produktägaren beslutat och att exemplen finns. G1 och funktionens faktiska utfall återstår.

**Arvsprov.** En isolerad metoduppgift per kontrollerad Story fick ärvt hårt villkor DEP-001 genom Epic. På kopia markerades enbart detta gemensamma villkor som uppfyllt utöver dokumenterade beslut. Följande utfall motsvarade förväntan. Ingen metoduppgift ingår i källan.

| Prov | Utfall efter simulerat uppfyllt DEP-001 |
|---|---|
| US-014 / US-019 | JSON tillgänglig för manuell bedömning. Lokal kopia blockerad av DEP-004 och DEP-007. |
| US-015 / US-021 | SVG fick mjuk varning DEP-003. PowerPoint blockerad av externt DEP-005. |
| US-013 / US-023 | Datumregel blockerade i revision 9. BES-021 och AC-032 uppfyller beslutspunkten i revision 10. |
| US-011 / US-022 | Exempelplan saknas ger en varning. Gemensam aktörsinställning blockerad av DEP-006. |

**MF-05 · Kontroll av följdändringar.** En separat simulering av HTM:s Work.finish på övergången 9→10 markerade 102 äldre objekt för omprövning. Vanlig validate på en färdig projektfil återskapar inte markeringarna. Det är ett brett påverkat urval, inte 102 konstaterade fel. Dokumentera alltid basrevision, jämför gamla och nya vägar och kontrollera påverkan på berörda prov före G1. Den riktade granskningen nedan täcker inte alla 102 individuellt. Inga tidigare produktbevis att återanvända.

### Oberoende kontroll

Orkestratorn rättade följande och den oberoende granskaren bekräftade omproven.

- AVV-008 · Gemensamt textkriterium kunde låsa separata uttag. AC-054–061 delar upp inmatning, fil, lokal lagring och exportflöden.
- AVV-009 · DEP-006 fick direkt ursprung i FK-014. AC-055 preciserar tecknen som ska återges.
- AVV-010 · AC-037 utesluter riktningslinje mellan samma aktivitets visningar. AC-063, AC-064 och AC-069 täcker två skilda aktiviteter i en överlämning eller paus. AC-065–068 gäller de fyra diagramuttagen.
- AVV-011 · FK-009 hänvisar nu till BES-022. AC-039 kräver start före slutdagen för datumvarning. Byte samma dag ska kunna passera.

### Externa underlag för riskbedömning

- [MDN · Window.localStorage](https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage) beskriver ospecificerat beteende för lokala file-URL:er. Kopian kan inte utlovas efter flytt av fil eller byte av miljö.
- [MDN · Storage.setItem](https://developer.mozilla.org/en-US/docs/Web/API/Storage/setItem) motiverar separat prov för nekad skrivning eller full lagring.
- [OWASP · HTML5 Security](https://cheatsheetseries.owasp.org/cheatsheets/HTML5_Security_Cheat_Sheet.html#local-storage) stöder avgränsningen att lokal lagring inte är åtkomstskydd och att sparat innehåll behöver valideras.

Kompakt JSON 284 262 UTF-8-byte. Indragen Git-fil 377 553 byte. Tid och tokens ej uppmätta. Inga ändringar i produktkod.

<a id="p5"></a>

## P5 · revision 11 · 22 december 2026

Bas [revision 10](https://github.com/LordBearon/HyperAcitivityDisc/tree/fa9f3da2f670e7a1e363534480d87b4fadff6a07/docs/pilot-01). Ursprungliga objekt och länkar kvarstår. Endast provdesign och valideringsplan har tillkommit i projektkällan. Inga produktbevis, tilldelningar eller beslut har lagts till. Rättelserna nedan gjordes i arbetsutkastet före versionsläggning.

| Dokumentkontroll | Facit | Observerat |
|---|---|---|
| Ursprung | 184 objekt och 669 tidigare länkar ska bevaras | Oförändrade. Totalt 253 objekt och 987 länkar |
| Direkt provtäckning | Varje AC samt AKR, FK, IFK, BR och TK har minst ett planerat prov | 46 av 46 AC och 44 av 44 krav har Verifies till TF. Varje BEH och MAL har Validates till respektive VAL |
| HTM W02, 31d7bad | Återimport av kopia med samma innehåll, inga tilldelningar | Delivery.parseJson gav identiskt projekt. validate gav noll fel, varningar och frågor. next gav noll uppgifter |
| Riktat urval | US-014 ska omfatta återläsning, avbrott, text och lokalt arbete | prepare gav TF-034, 035, 050, 054, 071, 074, 080 och 081 |
| Delat skydd | TK-008 ska nå alla åtta textprov | impact nådde TF-054–061 och ytterligare möjliga följdprov. Se urvalsprincip i [provdesignen](README.md#p5) |

### Oberoende omgranskning

Orkestratorn rättade följande fem fynd. Oberoende granskare bekräftade samtliga rättelser på projektkällan med SHA-256 `34c1c4ece5cc39b96d426135bd9293a02bb31d2e1574abe6870e660cf322e17a`. Kontrollen avser provens utformning inför G1.

- AVV-012 · Hög. En export som alltid inverterar vyn kunde passera båda exemplen. TF-065–068 kräver nu alla fyra kombinationer per uttag och kontroll av tabellens rader.
- AVV-013 · Hög. TF-043 började efter lagring. Nu ingår aktivering, faktisk ändring, neutral fråga utan innehåll och tre separata sätt att avsluta aktiveringen.
- AVV-014 · Medel. TF-039 prövar gemensam aktör vid överlämning 10 respektive 11 maj. Datumregeln är beslutad. Förväntad aktörsvarning vid gemensam dag kvarstår som förslag.
- AVV-015 · Medel. TF-042 kunde tillåta utebliven markering. Dagens datum inom perioden kräver exakt en rätt placerad markering.
- AVV-016 · Hög. TF-073 omfattar periodjämförelse, dagens datum och återgång. TF-077 kopplar AKR-006 till mötesledarens samtliga sex uttag. TF-076 är ett delprov.

**Metodavvikelse** · W03 utvecklades i separat HTM-gren innan pilotens kravmatris var färdig. Arbetet har stoppats. Ingen del av W03 är införd i denna pilot. W02 används för dokumentkontroll. P5 är ingen utvecklingsorder. MF-05 kvarstår inför P7.

Projektfilen omfattar 505 411 UTF-8-byte med indrag. Tid och tokens ej uppmätta. Ingen produktfunktion eller verksamhetseffekt har verifierats.
