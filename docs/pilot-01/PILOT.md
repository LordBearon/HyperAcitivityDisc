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
