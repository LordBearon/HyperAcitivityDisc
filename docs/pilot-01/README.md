# HyperActivityDisc · PILOT-01

HyperActivityDisc ska hjälpa en person att förbereda och förklara en plan och ge gruppen en gemensam grund för prioritering. MAL-008 och MAL-005 prövas tillsammans. Nuvarande arbetssätt och tidsåtgång är okända.

[Gå till leveransvyn](#leveransvy)

## Läsordning

1. [Status och öppna beslut](STATUS.md)
2. [Projektkälla](project.json) · HTM requirements, schema 1, revision 6. Sök på code. Följ edges från sourceId till targetId eller bakåt. Endast denna fil styr sakuppgifterna. Orkestratorn ansvarar för återföring.
3. [Pilotprotokoll](PILOT.md)

## Behovsvy · härledd ur revision 6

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
| FK-008 | Sparfil | AKR-004, AKR-007, FK-007, FK-004, FK-005, FK-006, BES-013 | Utkast |
| FK-009 | Lokal lagring | AKR-004, BES-013 | Utkast |
| FK-010 | Komplett aktivitetstabell | AKR-006 | Utkast |
| FK-011 | SVG | AKR-006, FK-010, FK-001, FK-002, IFK-004, FK-015, FK-016 | Utkast |
| FK-012 | PowerPoint | AKR-006, FK-010, BES-002, FK-001, FK-002, IFK-004, FK-015, FK-016 | Utkast |
| IFK-001 | Installationsfri användning | AKR-004 | Utkast |
| BR-001 | Aktivt val för lagring | AKR-004, FK-009, BES-013 | Utkast |
| IFK-002 | Bevara pågående arbete | AKR-004, FK-008 | Förslag |
| IFK-003 | Lokal behandling | AKR-004, AKR-006 | Förslag |
| BR-002 | En aktivitet över periodgräns | AKR-001, AKR-006, FK-001, FK-002, FK-010 | Förslag |
| FK-013 | Samtidighet för en aktör | BES-006, AKR-002, FK-004 | Utkast |
| BR-003 | Varningar är rådgivande | FK-013, FK-006, BES-004, BES-006 | Utkast |
| FK-014 | Gemensamt aktörsval | BES-007, AKR-007 | Utkast |
| IFK-004 | Läsbara överlapp | BES-008, AKR-002, FK-001, FK-002 | Utkast |
| FK-015 | Parallella aktivitetsbågar | BES-010, IFK-004, FK-001 | Utkast |
| AKR-008 | Förbereda och förklara i samma plan | MAL-008, BES-011, BES-012 | Utkast |
| FK-016 | Namn och numrerad lista | AKR-008, BES-012 | Utkast |
| FK-017 | Fokusera en månad | AKR-008, BES-012, FK-015 | Utkast |
| IFK-005 | Läsbar plan i normal omfattning | BES-011, AKR-008 | Utkast |

### Prövning av målvägar

- Prioritering kräver både överblick, förståelse av samband och möjlighet att ange prioritet. Enbart visning räcker inte. Gruppen avgör vad som går först.
- Båda tvåårsvyerna behövs. Hjul stödjer jämförelse och Gantt visar kontinuitet. Pröva 20 december–10 januari som en enda aktivitet i tabellen.
- Båda exportformaten krävs för alla tre underlag. Vid trängsel i PowerPoint föreslås flera bilder med upprepade tabellrubriker för att undvika bortfall.
- Återupptagning kan ske via fil eller efter aktivt val via lokal lagring. Filvägen måste fungera även när lokal lagring saknas. Båda funktionerna ingår.
- Alla krav saknar ännu Task. Prov och uppgifter följer i P5–P6.

<a id="leveransvy"></a>

## Leveransvy · P3 · förslag

Tre delar i föreslagen ordning. Varje del bygger vidare på den förra. Produktägaren beslutar om omfattning. Alla Stories är utkast. G1 är ännu inte bedömd.

| Ord | Leverans / Epic | Story | Krav | Kriterier |
|---:|---|---|---|---|
| 100 | EP-001 / LEV-001 | [US-001 · Skapa och prioritera](#us-001) | AKR-007, AKR-002, FK-004, IFK-001, IFK-003, AKR-005, FK-007 | AC-001, AC-002, AC-009 |
| 200 | EP-001 / LEV-001 | [US-002 · Läsa årshjulet](#us-002) | FK-016, FK-017, IFK-005, AKR-008, AKR-001, AKR-002, FK-001, FK-003, FK-015, IFK-004, BR-002 | AC-021, AC-022, AC-003, AC-004, AC-005 |
| 300 | EP-001 / LEV-001 | [US-003 · Fortsätta från JSON](#us-003) | AKR-004, AKR-007, FK-008, IFK-002, BR-001, IFK-003 | AC-006, AC-007 |
| 400 | EP-002 / LEV-002 | [US-004 · Jämföra aktörers medverkan](#us-004) | AKR-002, FK-004, FK-013, FK-014, BR-003, FK-008 | AC-008, AC-010 |
| 500 | EP-002 / LEV-002 | [US-005 · Förklara samband](#us-005) | AKR-003, FK-005, FK-006, FK-008, BR-003 | AC-011, AC-012, AC-013 |
| 600 | EP-002 / LEV-002 | [US-006 · Jämföra år och följa ett förlopp](#us-006) | AKR-001, FK-001, FK-002, FK-003, IFK-004, BR-002 | AC-014, AC-015 |
| 700 | EP-002 / LEV-002 | [US-007 · Välja och radera lokal kopia](#us-007) | AKR-004, BR-001, FK-009, FK-008 | AC-023, AC-016 |
| 800 | EP-003 / LEV-003 | [US-008 · Dela skalbara mötesbilder](#us-008) | IFK-005, AKR-006, FK-010, FK-011, FK-015, BR-002, IFK-003 | AC-017, AC-018 |
| 900 | EP-003 / LEV-003 | [US-009 · Presentera i PowerPoint](#us-009) | IFK-005, AKR-006, FK-010, FK-012, FK-015, BR-002, IFK-003 | AC-019, AC-020 |

### LEV-001 · Från egen plan till gemensam översikt

Första föreslagna delen omfattar att skapa, prioritera, visa år och kvartal, granska en tät månad och återläsa JSON. Tvåårsjämförelse, samband, valbar lokal lagring, Gantt och export följer senare.

<a id="us-001"></a>

**US-001 · Skapa och prioritera**

Planeraren öppnar filen, namnger ett spår och skapar två aktiviteter. En ändring kan avbrytas utan att den tidigare uppgiften försvinner. Gruppen väljer prioritet på varje aktivitet.

- **AC-001** Öppna en enda fil utan installation. Skapa A och B med olika datum och aktörer i samma spår. Båda kan väljas och ändras var för sig.
- **AC-002** Byt namn på A och avbryt. Ursprungligt namn och B är kvar. Spara sedan namnbytet. Endast A ändras.
- **AC-009** Ange Hög, Normal, Låg och Ej angiven på fyra aktiviteter. Ändra en prioritet tillbaka till Ej angiven. Värdet förblir skilt från Normal.

<a id="us-002"></a>

**US-002 · Läsa årshjulet**

Planeraren förbereder själv planen genom att granska en tät månad. Vid presentation växlar gruppen mellan år och kvartal och kan läsa översikten utan att zooma.

- **AC-021** Visa 50 aktiviteter på 5 respektive 10 spår med flera korta aktiviteter i maj. Direkt läsbara namn visas i hjulet. Varje ersättningsnummer leder till exakt rätt namn. Ingen aktivitet saknas.
- **AC-022** Fokusera maj genom månadsklick eller zoom. Prova varje erbjuden väg. Följ varje särad aktivitet tillbaka till rätt båge och spår. Återgå till samma år och urval. Datum, prioritet och aktörer är oförändrade.
- **AC-003** Växla mellan helår och Q1–Q4. Aktiviteten 30 mars–2 april syns i båda berörda kvartalen med rätt utsnitt och är en enda aktivitet i helåret.
- **AC-004** Med A 1–10 maj och B 5–15 maj i samma aktörsspår syns två parallella bågar 5–10 maj. Båda kan identifieras utan extra spår. Kontrollera varje aktivitets namn, spår och aktörer mot facit på 7 maj. Låt A och B ha en gemensam aktör och var sin ytterligare aktör. Om de ytterligare aktörerna byts ska båda felkopplingarna upptäckas.
- **AC-005** Med dagens datum 7 maj visas markeringen på 7 maj i Q2. I Q1 syns datumet utanför tidsaxeln utan en felplacerad markering.

<a id="us-003"></a>

**US-003 · Fortsätta från JSON**

Planeraren laddar ned planen och läser in den i en ny session. Avbryt eller avvisa ett felaktigt filval och fortsätt med den öppna planen.

- **AC-006** Återläs JSON-filen efter stängning. Samtliga skapade aktiviteter, datum, spår och aktörskopplingar är identiska. Ingen beständig webbdata med planinnehåll skapas utan aktivt val. Jämför även alla fyra prioritetsvärden och kontrollera att Ej angiven är skilt från Normal. Ändra därefter A, spara igen och öppna i en ny session. Ändringen på A finns kvar medan B är oförändrad.
- **AC-007** Med osparad ändring, avbryt filval, prova en trasig fil och avböj ersättning med en giltig fil. Ändringen finns kvar efter varje försök. En giltig fil kan därefter öppnas.

### LEV-002 · Gemensam planering

Förslag till leveransdel. Jämför perioder, tolka samband, fördela prioriteringar och välj lagringsläge.

<a id="us-004"></a>

**US-004 · Jämföra aktörers medverkan**

Gruppen jämför samtidiga aktiviteter, ställer in aktörshanteringen gemensamt och anger prioritet. En aktör kan delta i flera projekt.

- **AC-008** Ange flera aktörer utan obligatoriskt rollval. Det gemensamma valet får genomslag på A och B utan separata inställningar för varje aktivitet.
- **AC-010** När samma aktör deltar i överlappande aktiviteter på olika spår kan gruppen visa och dölja varningen utan att datum ändras. Spara går i båda lägen.

<a id="us-005"></a>

**US-005 · Förklara samband**

Gruppen öppnar delaktiviteter och granskar vad som ska föregå en vald aktivitet. Den kan behålla en avvikande tidsplan.

- **AC-011** Lägg två delar under A. Visa båda, stäng och öppna igen. Ingen tredje hierarkinivå kan skapas. Delarna får ingen automatisk inbördes tidsordning.
- **AC-012** Vid A före B syns avvikelse både när B överlappar A och när B ligger helt före A. Avstängd aktörsvarning döljer inte datumavvikelsen. Rätt ordning utan överlapp ger ingen varning.
- **AC-013** Spara trots avvikelsen och läs in planen. Förälder, delar, beroendets riktning och samtliga datum är oförändrade.

<a id="us-006"></a>

**US-006 · Jämföra år och följa ett förlopp**

Gruppen jämför två årshjul och följer ett projekt över årsskiftet i Gantt. Vid återgång till ett år finns hela aktiviteten kvar.

- **AC-014** 20 december–10 januari visas som två periodutsnitt i två årshjul och en sammanhängande aktivitet i Gantt över 24 månader.
- **AC-015** Växla mellan månad, kvartal, år och 24 månader i Gantt. Två samtidiga aktiviteter kan särskiljas. Dagens datum placeras rätt i perioden eller visas som utanför den.

<a id="us-007"></a>

**US-007 · Välja och radera lokal kopia**

Planeraren väljer själv om webbläsaren ska lagra planen. Om lagring inte är tillgänglig kan gruppen fortsätta och spara till fil.

- **AC-023** Efter aktivering och ny session är automatisk lagring av. Ändringar i nya sessionen skrivs inte till lokal kopia utan nytt val. Radera lokal kopia och kontrollera att nedladdad JSON fortfarande kan läsas. Kontrollera efter radering att appens lokala plankopia är borta och att den inte längre erbjuds för återläsning i en ny session.
- **AC-016** Utan aktivt val skrivs ingen plan till lokal lagring. Efter aktivering kan den lokala kopian läsas. Blockerad lagring ger inget falskt sparbesked och filvägen fungerar fortfarande.

### LEV-003 · Presentationsunderlag

Förslag till leveransdel. Presentera tre representationer i båda beslutade formaten.

<a id="us-008"></a>

**US-008 · Dela skalbara mötesbilder**

Mötesledaren exporterar hjulet, Gantt och hela tabellen som SVG. Efter avbruten export kan samma plan användas igen.

- **AC-017** Öppna tre SVG-underlag utanför appen. Vald period och bågar går att läsa i hjulet, tidsintervallen i Gantt stämmer och tabellen innehåller varje aktivitet exakt en gång även vid valt kvartal. Vid 50 aktiviteter på 10 spår ska alla hänvisningar i årshjulet kunna följas till rätt namn utan interaktion.
- **AC-018** Avbryt exporten och försök igen. Urval, datum och osparade ändringar är oförändrade.

<a id="us-009"></a>

**US-009 · Presentera i PowerPoint**

Gruppen behöver kunna visa planen och redigera tabelltext direkt i PowerPoint. Kontrollera även en tabell som behöver flera bilder.

- **AC-019** Öppna PowerPoint-underlaget. Hjul och Gantt kan förstoras som skalbara bilder. Överlappande bågar förblir åtskilda. En tabellcell kan redigeras direkt. Vid 50 aktiviteter på 10 spår ska alla hänvisningar i årshjulet kunna följas till rätt namn utan interaktion.
- **AC-020** När en tabell inte ryms på en bild finns alla aktiviteter kvar exakt en gång i läsbar storlek. Upprepade rubriker räknas inte som aktiviteter.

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
