# AI-driven krav- och leveransstyrning v0.6.5

**Metodspecifikation v0.6.5 · 23 december 2026 · 14-stegskedja, arkitektur mot årsringar, YAML-matris, låst statusmaskin och inbakat agentkontrakt**

## Syfte och grundprinciper

**Vad vi vill åstadkomma**  
Produktägaren ska kunna inventera, definiera behov, prioritera och styra ett helt mjukvaruprojekt – från nyutveckling till ombyggnad av en befintlig kodbas med teknisk skuld – i en sammanhängande, spårbar modell. Arbetssättet ska:
1. **Motverka årsringar i koden** genom att hela målbilden belyses och en sammanhängande arkitektur läggs innan produktionskod börjar växa.
2. **Överbrygga kunskapsluckor inom backend och drift** genom att tvinga fram genomtänkta arkitektur- och driftförslag från LLM:en som produktägaren kan ta ställning till i klartext.
3. **Möjliggöra agil, realistisk leverans utan scope creep eller tjuvstart** genom att bryta ner bygget i ordnade leveransskivor (Epics, Stories och avgränsade Tasks) där varje AI-modell endast arbetar inom aktivt leveransmandat och får exakt den obligatoriska kontext uppgiften kräver.
4. **Vara modell- och verktygsneutralt** så att olika LLM:er och modellnivåer (t.ex. `low`- och `strong`-varianter av Gemini Neon, GPT-6.2 Sol, Codex eller Antigravity) kan läsa läget direkt ur repot och fortsätta arbetet utan chatthistorik.

**Framgångsmått**  
Lägre total token- och kontextkostnad per korrekt, verifierad och accepterad leverans – med bibehållen målbild, ren arkitektur, hög kvalitet och full spårbarhet. Kostnaden räknar in kontextinläsning, sökning, arkitekturanalys, kodning, granskning och omtag.

**Grundprincip**  
Git-repot (`matrix/*.yaml` + `tools/work.py`) är enda sanningen för krav- och leveransmodellen. Matrisen lagrar **struktur, korta formuleringar och referenser** – aldrig kodsnippets eller långa rapporter. **GitHub** (grenar, Pull Requests, granskningar och releaser) är det miljöneutrala samarbets- och leveransplanet. Detta dokument innehåller även det normativa **agentkontraktet (§7)** inom fasta markörer som `work.py` extraherar automatiskt, så att det aldrig blir synkdrift mellan metod och agentinstruktion. Eventuella UI-vyer (t.ex. HTML-översikter eller GitHub Projects) är rena läsvyer eller envägsspeglar, aldrig en andra redigeringskälla.

---

## 1. Kravkedjan (14 steg) och två planeringshorisonter

Kedjan består av 14 sammanhängande steg från ursprungligt behov till faktisk leverans:

**Användarbehov → Funktionella krav → Icke-funktionella krav → Användarstory → Epic → Tekniska krav → Arkitektur → Beroenden → Risker → Testfall → Implementation/kod (Tasks & PR:er) → Verifiering/Validering → Acceptans → Leverans.**

### 1.1 Helhet före kod – agilitet i utförandet
**Horisont A · Planera hela den kända produkten.** En gemensam baslinje innehåller behov, krav, Stories/AC, testfall, Tasks och leveransordning. `project_profile: light` tillåter att TK, ARK och RISK utelämnas när de saknar verkligt ansvar; befintliga noder och riskkrav kontrolleras oförändrat. EP grupperar Stories; BES/DEP används när beslut eller beroenden kräver det. Varje planerad Story har minst en Task och ett relevant representativt testfall, utpekat med `representative_tf` bland dess befintliga valideringslänkar. Kända osäkerheter får egna blockerande beroenden. Produktägaren fastställer baslinjen innan ny produktkod skrivs. Dokumentera produktägarens enda baslinjebeslut i `matrix/config.yaml` med `baseline: approved` och `baseline_ref`. BEH/FK/IFK/TK som ingår i denna baslinje får samma `approved`-status mekaniskt, inte nya separata godkännanden; `rejected` bevaras. En ny ej fastställd kravändring kräver öppet CR och förnyat baslinjebeslut.

**Horisont B · Genomför och ompröva.** Planera gärna flera sammanhängande kodändringar i en Task när de bidrar till samma resultat, med tydlig risk- och scopegräns. Flera närliggande Tasks kan levereras i en PR. Behåll befintliga ID och historik. Ny omfattning kräver konsekvensanalys och ny baslinje för det ändrade innehållet. En leverans får byggas medan en annan granskas om inga hårda beroenden hindrar arbetet. Bara en leverans har aktivt byggmandat åt gången.

| V-modellens vänstra sida | Testfall planeras mot | Utfallet dokumenteras i |
|---|---|---|
| Behov och mål | Användarscenario med observerbart utfall | EV och produktägarens ACC |
| FK, IFK och Story | Funktion, kvalitet, negativa fall och kombinationer | EV med testfalls-ID |
| TK och arkitektur | Modulgränser, integration och felhantering | EV med revision |
| Task | Enhetstest och riktad regression | EV och oberoende granskning |

Kör endast prov som styrker ändringen och nödvändiga beroenden vid Task. Vid Story körs ett representativt användarflöde, inte alla variationer. Vid leverans körs samlad riskbaserad regression och återstående planerade testfall. Återanvänd giltiga resultat mot berörd revision; omprova när ändringen påverkar belägget. Testfall beskriver förväntat utfall. Ett tidigt delprov styrker bara det som faktiskt utförts.

### 1.2 De 14 stegen i detalj

| # | Steg | Prefix | Horisont | Roll, grening och koppling |
|---:|---|---|---|---|
| 1 | **Användarbehov** | `BEH` | Horisont A | Verksamhets-, användar- och UI-behov. Vid ombyggnad anges `legacy_ref` och triage (`BEHÅLL` / `ÄNDRA` / `SLÄNG` / `NYTT`). Ett behov kan grena till flera krav, och flera behov kan uppfyllas av samma krav (`M:N`). |
| 2 | **Funktionella krav** | `FK` | Horisont A | Vad systemet ska göra, inklusive UI-beteende. Många-till-många mot behov, stories och tekniska krav (`AND`/`OR`). |
| 3 | **Icke-funktionella krav** | `IFK` | Horisont A | Kvalitet, prestanda, säkerhet, tillgänglighet, kontrast, responsivitet och driftbarhet. Ofta globala krav (`scope: global`) som refereras av många delar. |
| 4 | **Användarstory** | `US` | A / B | Sammanhängande användarflöde med konkreta, binära acceptansvillkor (`ac`) och ev. referens till designbeslut (`BES`). |
| 5 | **Epic** | `EP` | Horisont A/B | Grupperar sammanhängande stories till ett tydligt funktionsområde (`US → belongs_to → EP`) och kan spänna över flera leveranser. Hårda `DEP` på en `EP` ärvs av dess `US` och `T`. |
| 6 | **Tekniska krav** | `TK` | Horisont A/B | Datamodell, API-kontrakt, integrationer, datamigrering och modulgränser. Kan uppfylla `US` eller (för rena backend-/migreringskrav) direkt `FK`/`IFK`. |
| 7 | **Arkitektur** | `ARK` | Horisont A | Låsta strukturbeslut, tekniska mönster och driftupplägg som delas över hela systemet. |
| 8 | **Beroenden** | `DEP` | Horisont A/B | **Externa** eller skivövergripande villkor och gränsytor (t.ex. betalleverantör, datakontrakt, hosting, legacy-export). Intern byggordning mellan `EP`, `US`, `TK` och `T` uttrycks direkt med `depends_on`-länkar (`hard` / `soft`). |
| 9 | **Risker** | `RISK` | Horisont A/B | Kända tekniska eller affärsmässiga risker (`severity: low \| medium \| high \| critical`), felscenarier och motåtgärder – bundna till det de drabbar via `affects` samt kopplade till `ARK`, `TK` och verifierande/mitigerande `TF`. |
| 10 | **Testfall** | `TF` | Horisont A/B | Konkreta, observerbara prov (både positiva och negativa) som specificeras före första produktkod och kopplas till krav, stories och risker. |
| 11 | **Implementation / Kod** | `T` / `PR` | Horisont B | Avgränsade **Tasks**, medan en Pull Request kan omfatta en eller flera närliggande Tasks (`M:N`). Varje `T` har låst `write_scope`, `read_refs` och `verify_cmd` för att hålla fokus och förhindra scope creep. |
| 12 | **Verifiering / Validering** | `EV` | Horisont B | Kort evidensreferens (testutfall + oberoende PR-granskning i ren review-kontext). Blir komplett när kopplade `TF` och `T` är styrkta. |
| 13 | **Acceptans** | `ACC` | Horisont B | Produktägarens godkännande mot ursprungligt behov (steg 1) och samlad evidens (steg 12). |
| 14 | **Leverans** | `LEV` | Horisont B | Ordnad leveransskiva (`LEV-00`, `LEV-01` …), styr byggmandat (se §3.5), merge till `main` och taggad release. |

### 1.3 Tvärgående styrningsobjekt (förstklassiga noder i grafen)
- **`BES` · Bindande beslut:** Dokumenterar produktägarens val mellan alternativ – exempelvis arkitektur- och driftval, val av vinnande gren vid `OR`-lösningar samt visuella designval före UI-kod.
- **`CR` · Ändringsbegäran:** Kontrollerad ändring av redan fastställda behov, krav, beslut eller arkitektur under byggets gång, kopplad till automatisk konsekvensanalys (`work.py impact`).
- **`AVV` · Avvikelse:** Registrerat fel eller granskningsfynd vid misslyckat testfall eller PR-review som blockerar berörd `T`/`TF`/`US`/`EP` (och ärvs ned till berörda Tasks) tills det åtgärdats.

### 1.4 Designavstämning (UI som krav + explicit design-`BES`)
UI har ingen egen kolumn i kedjan; visuella behov och regler fångas i `BEH`, `FK` och `IFK`. Före första produktions-PR för ett nytt gränssnitt eller nytt visuellt mönster måste produktägaren fatta ett registrerat design-`BES` (tema, färgroller, layout/referens) utifrån 2–3 tydliga alternativ eller en befintlig referens. För att ett vanligt funktionellt beslut aldrig ska misstas för ett designgodkännande måste designbeslutet uttryckligen märkas med `category: design` (eller `ui`) och `status: approved`. Ett design-`BES` kan kopplas direkt till en `US`, till en överordnad `EP` (ärvs av dess `US`) eller till en global UI-`ARK` märkt `category: design` (ärvs av UI-`US` i projektet), så att enskilda beslut inte behöver dupliceras i stora projekt. Tystnad är aldrig ett godkännande.

---

## 2. Arkitekturstöd, Backend/Drift-brygga och Spikes

För att förhindra att en ny kodbas ärver gamla strukturer eller växer fram genom kortsiktiga påbyggnader använder metoden tre mekanismer innan och under bygget.

<!-- ARCH-CHECKLIST:START -->
### 2.1 Obligatorisk Arkitektur- och Driftchecklista (Steg 6–9)
När Pythonmotorn plockar ut underlag för arkitekturarbete (`work.py context --phase arch`) ska arkitekturförslaget (`ARK`, `TK`, `RISK`, `BES`) besvara sex punkter utifrån projektets `BEH`, `FK` och `IFK` (icke tillämpliga punkter för projektprofilen, t.ex. serverdrift i en ren offline-klient, markeras uttryckligen som ej tillämpliga med skäl):

1. **Datamodell & sanning:** Beständiga snapshots vs föränderlig data samt schemaversionering/migrering över tid.
2. **Integritet & felhantering:** Skydd mot dubbelkörning, avbrott, samtidiga ändringar och ogiltig indata (validering, transaktioner/idempotens).
3. **Säkerhet & behörighet:** Roller, exponering, hemligheter och skydd mot oavsiktligt aktivt innehåll (t.ex. XSS/CSP/externa anrop).
4. **Drift, miljöer & observerbarhet:** Lokal körning, test/CI, eventuell produktionsmiljö och var fel syns.
5. **Backup & återställning:** Export/import, säkerhetskopiering och verifierbar återställning.
6. **Legacy-migrering (vid ombyggnad):** Vilken data och vilka gränsytor som migreras resp. slängs enligt `BEH`-triagen.

För varje väsentligt vägval presenteras **2–3 alternativ i klartext** (*komplexitet, driftbörda, kostnad och risk*) inför produktägarens `BES`.

<!-- ARCH-CHECKLIST:END -->

### 2.2 Utforskande Spikes (`spikes/`)
För att slippa gissa kring oprövad teknik, externa API:er eller UI-koncept tillåts alltid isolerade prototyper och småtester i katalogen `spikes/` (t.ex. `spikes/payment-webhook-test/`):
- En spike har som enda syfte att besvara en öppen `RISK`, `ARK`-fråga eller ett `BES`.
- Produktionskod får **aldrig** importera kod från `spikes/` (verifieras maskinellt via `work.py check-scope`).
- Själva lärdomen skrivs in som kort slutsats i matrisen (och eventuell fördjupning i `docs/`), inte som återanvänd spagettikod.

### 2.3 Grundplatta som första leveransskiva (`LEV-00 Bootstrap`)
Den första leveransskivan i ett projekt eller en ombyggnad är normalt `LEV-00` (märkt `bootstrap: true`), som enbart sätter upp repo-skelett, databaskoppling/migreringsverktyg, linter, byggsteg och testramverk enligt beslutad `ARK`. Eftersom `LEV-00` inte levererar affärsfunktionalitet undantas den från krav- och affärsrisk-`TF`-spärren i `validate`, samtidigt som varje efterföljande funktionell Task (`T-001` och framåt) får ett fungerande `verify_cmd` från första dagen.

---

## 3. Matrisens lagring i YAML, statusmaskin och grafschema (`matrix/`)

### 3.1 Uppdelad YAML-struktur och leveranstillhörighet
Matrisen lagras i **uppdelade YAML-filer** per skikt och leveransskiva (läses med `PyYAML` och valideras strikt via `work.py validate`). Det ger hög läsbarhet i GitHub PR:er, minimala merge-konflikter vid parallellt arbete och snabb, selektiv inläsning när `tools/work.py` bygger **en enda riktad acyklisk graf (DAG)** i minnet:

```text
matrix/
  config.yaml                 # Projekt-ID, sökvägar, domäner, max_summary_chars och tokenbudgetar
  01-behov.yaml               # Steg 1: BEH (inkl. legacy_ref och triage)
  02-krav.yaml                # Steg 2–3: FK och IFK (inkl. scope: global på globala IFK)
  02b-epics.yaml              # Steg 5: Skivövergripande EP (skapas i Horisont A)
  03-arkitektur.yaml          # Steg 6–9: ARK, TK, BES, DEP och RISK
  deliveries/
    LEV-00-bootstrap.yaml     # LEV-00 (bootstrap: true), grundskelett och verifieringsmiljö
    LEV-01-katalog.yaml       # LEV-01, US, TF, T, EV, ACC för leverans 1
    LEV-02-kassa.yaml         # LEV-02, US, TF, T, EV, ACC för leverans 2
  changes.yaml                # Tvärgående CR och aktiva AVV
```

**Leveranstillhörighet:**
- Noder i `deliveries/LEV-xx-*.yaml` tillhör den `LEV`-nod som definieras i filen (och anger normalt även fältet `delivery: LEV-xx`).
- Noder i `02-krav.yaml` (`FK`, `IFK`) och `03-arkitektur.yaml` (`ARK`, `TK`, `RISK`) har inget statiskt leveransfält utan **härleds till en aktiv leverans** när de nås via leveransens aktiva `US`/`T`/`TK`/`TF` (eller via `RISK --affects-->` en nod i leveransen).
- **Skivdelade `TK` med olika `DEP`:** Om ett tekniskt krav (`TK`) har ett externt hårt `DEP` som bara gäller en senare leveransskiva ska det delas per gränsyta (t.ex. ett `TK` för tidig export utan externt beroende och ett separat `TK` för senare format), så att senare leveransers `DEP` aldrig hårdblockerar tidiga Tasks.

### 3.2 Innehållsregel: Korta formuleringar + referenser
Matrisen är ett **index- och styrningslager**, inte ett dokumentarkiv:
- Varje nod innehåller strukturerad metadata, en kort sammanfattning (`summary`, normalt 1–3 meningar) och en lista med fil- eller URL-referenser (`refs`).
- Längre API-kontrakt, ADR-resonemang, datamodellsscheman, legacy-kod och PR-diskussioner ligger i sina naturliga filer (`docs/`, kodfiler, GitHub PR:er) och pekas ut via `refs` / `read_refs`.
- `work.py validate` kontrollerar YAML-syntax, välformade relationsposter, tillåtna statusvärden (§3.5), att inga kodblock (` ``` `) smugits in och att nodernas `summary` håller sig inom `max_summary_chars`. Övriga `work.py`-kommandon avbryter direkt (`fail-fast`) om matrisen har inläsningsfel.

### 3.3 Låsta länkriktningar (inbäddade på noderna)
Relationer deklareras direkt på källnoden (ingen separat, svårläst `edges`-lista i slutet av filen). `work.py` bygger automatiskt både framåt- och bakåtlänkar i minnet enligt följande schema:

| Relation (fält på nod) | Från (Källa) | Till (Mål) | Betydelse |
|---|---|---|---|
| `derives` | `FK`, `IFK`, `US` | `BEH`, `FK`, `IFK` | Kravet eller storyn härleds ur behovet/kravet (`M:N`). |
| `belongs_to` | `US` | `EP` | Storyn grupperas i Epicen (och ärver Epicens hårda blockerare och ev. design-`BES`). |
| `satisfies` | `TK`, `ARK` | `FK`, `IFK`, `US` | Teknisk lösning eller arkitektur uppfyller kravet (`mode: AND \| OR`). |
| `decides` | `BES` | `ARK`, `TK`, `EP`, `US`, `FK` | Låser vägval (t.ex. backend/drift, UI-design med `category: design` eller vinnande gren i ett `OR`-val). |
| `depends_on` | `EP`, `US`, `TK`, `T` | `EP`, `US`, `TK`, `T`, `DEP`, `ARK` | Intern byggordning, arkitekturförutsättning eller externt beroende (`hardness: hard \| soft`). |
| `affects` | `RISK`; `AVV` | RISK: `BEH`, `FK`, `IFK`, `US`, `TK`, `ARK`, `DEP`; AVV: `TF`, `US` | Påverkan. AVV påverkar äldre prov/Stories utan att återöppna historiska Tasks; `blocks` anger faktisk spärr. |
| `mitigates` | `TK`, `ARK`, `TF` | `RISK` | Teknisk åtgärd, arkitektur eller testfall hanterar risken. |
| `verifies` | `TF` | `FK`, `IFK`, `TK`, `RISK` | Testfallet verifierar kravet, kontraktet eller risken. |
| `validates` | `TF` | `BEH`, `US` | Testfallet validerar användarutfallet mot behovet/storyn. |
| `implements` | `T` | `US`, `TK`, `FK`, `IFK`, `ARK` | Task implementerar delen (flera `T` kan peka på samma mål; `ARK` används för bootstrap-/teknik-Tasks). |
| `evidences` | `EV` | `TF`, `T` | Kort referens till PR, commit och testutfall som styrker `TF` och `T`. |
| `accepts` | `ACC` | `LEV`, `EP`, `US` | Produktägarens acceptansbeslut mot behov och evidens. |
| `amends` | `CR` | `BEH`, `FK`, `IFK`, `US`, `TK`, `ARK`, `BES`, `TF` | Ändringsbegäran som uppdaterar tidigare beslutad nod (inkl. `BES`) och triggar `impact`. |
| `test_refs` | `T` | `TF` | Spårbar koppling till relevanta testfall; inte krav att alla körs vid varje Task. |
| `resolves` | `T` | `AVV` | Rättningsuppdrag. Undantaget gäller bara angiven avvikelse under rättningen. |
| `retests` | `EV` | `AVV` | Utfört omprov av angiven avvikelse. |
| `blocks` | `AVV` | `T`, `TF`, `US`, `EP` | Öppen avvikelse som blockerar målet (och ärvs ned till berörda Tasks) tills den stängts. |

### 3.4 Exempel på kompakt nodstruktur i YAML
```yaml
# Ur matrix/01-behov.yaml
- id: BEH-001
  type: BEH
  title: Säker kortbetalning utan dubbeldebitering
  summary: Kunden ska kunna slutföra köp utan risk för dubbla ordrar eller dubbel dragning vid nätverksavbrott.
  status: approved
  triage: ÄNDRA
  legacy_ref: old-shop/src/checkout/pay.js

# Ur matrix/03-arkitektur.yaml
- id: TK-008
  type: TK
  title: Idempotent betalnings-webhook
  summary: Varje betalningshändelse lagras med unik idempotensnyckel i databastransaktion innan orderstatus ändras.
  status: approved
  satisfies:
    - target: FK-012
      mode: AND
    - target: IFK-004
      mode: AND
  mitigates: [RISK-003]
  depends_on:
    - target: ARK-002
      hardness: hard
    - target: DEP-001
      hardness: hard
  refs:
    - docs/contracts/payment-webhook.md

# Ur matrix/deliveries/LEV-02-kassa.yaml
- id: T-014
  type: T
  title: Implementera idempotent webhook-hanterare för betalning
  summary: Lägg till idempotensnyckel och hantera dubbla inkommande betalnings-webhooks enligt kontrakt.
  status: ready
  delivery: LEV-02
  implements: [US-009, TK-008]
  depends_on:
    - target: T-010
      hardness: hard
  write_scope:
    - src/payments/**
    - tests/payments/**
  read_refs:
    - src/db/schema.ts
    - docs/contracts/payment-webhook.md
  verify_cmd: node --test --test-name-pattern 'webhook rejects duplicates' tests/js/payments/webhook.test.js
  pr_ref: null
```

### 3.5 Låst statusmaskin och `OR`-hantering
För att undvika begreppsglidning mellan olika LLM:er och säkerställa deterministisk logik i `next`, `plan` och `validate` gäller exakt dessa tillåtna `status`-värden per nodtyp:

| Nodtyp | Tillåtna `status`-värden | Räknas som klart / låst |
|---|---|---|
| `LEV` | `draft`, `ready`, `active`, `in_review`, `awaiting_acceptance`, `accepted`, `done`, `blocked` | `done` (aktivt byggmandat = `active`) |
| `BEH`, `FK`, `IFK`, `ARK`, `TK`, `BES` | `draft`, `approved`, `rejected` | `approved` |
| `EP`, `US`, `TF` | `draft`, `ready`, `in_progress`, `done`, `rejected` | `done` |
| `T` | `draft`, `ready`, `in_progress`, `implemented`, `in_review`, `done`, `blocked`, `rejected` | `done` |
| `DEP` | `open`, `verified`, `rejected` | `verified` |
| `RISK` | `open`, `mitigated`, `accepted`, `closed` | `mitigated`, `accepted`, `closed` |
| `AVV`, `CR` | `open`, `closed` | `closed` |
| `EV` | `draft`, `verified`, `rejected` | `verified` |
| `ACC` | `draft`, `approved`, `rejected` | `approved` |

**Regel för `OR`-grenar och `rejected`:**  
När två eller flera alternativ (`TK` eller `ARK`) har `satisfies` mot samma mål med `mode: OR` i en aktiv leveransskiva måste ett godkänt `BES` peka på **vinnande nod**, och förlorande alternativ sättas till `status: rejected`. Noder med `status: rejected` bevaras för spårbarhet men exkluderas automatiskt ur `slice`, `plan`, `next` och aktiva `validate`-krav.

---

### 3.6 Kvalitetsgrindar och ansvar

| Grind | Villkor | Ansvar |
|---|---|---|
| G0 · Baslinje | Hela omfattningen planerad enligt §1.1. Grundplatta får bara innehålla `kind: scaffold`. Pythonstöd och ren projektstruktur får förberedas. Domänlogik, validerare och användargränssnitt är produktkod. | Orkestrator sammanställer, produktägare godkänner |
| G1 · Byggstart | Aktiv leverans, godkänd baslinje, ledig och körbar Task, förankrat UI, prov och inga ärvda hårda hinder. | Orkestrator kontrollerar före tilldelning |
| G2 · Task och testfall | `implemented` efter prov av ändringen och direkt påverkad regel, `in_review` vid överlämning. `done` kräver egen direkt EV med `verified`, `result: pass`, `revision`, `review_ref` och rätt `evidences` i samma leverans. Taskens `test_refs` är spårbarhet, inte ett krav att varje länkat TF ska vara avslutat. TF markeras `done` endast med eget godkänt belägg. | Utförare redovisar, oberoende granskare bedömer kod och belägg |
| G3 · Story | Alla kopplade Tasks klara. Storyns utsedda `representative_tf` (en referens till ett redan befintligt TF med `validates` till samma Story och leverans) är avslutat med godkänd EV. Ett orelaterat eller övergripande delprov som inte är representativt får inte ersätta det. Återanvänd ett identiskt UI-prov från G2 på rätt kandidat för detta begränsade flöde. Granskaren bedömer flödet och noterar kvarvarande varianter till leveransgrinden. | Granskare |
| G4 · Acceptans | Alla berörda Stories, Tasks och testfall klara, inga blockerande avvikelser. `awaiting_acceptance` väntar på ägarens beslut. `accepted` kräver godkänd ACC med `decision_ref` för leveransen. | Produktägare |
| G5 · Leverans | Godkänd produktleverans med `release_ref` till reproducerbar version. | Leveransansvarig |

`draft` avser planering. Använd `in_review` för en kandidat som väntar på granskning och `blocked` vid stopp. En äldre leverans behåller sin verkliga fas när nästa påbörjas. Vid underkänt resultat öppnas AVV, berörda bevis omprövas och endast rättningsuppgiften får undantas från den angivna spärren. När en blockerande AVV öppnas i en aktiv leverans skapas samtidigt en `ready` rättnings-Task (`resolves: [AVV-xxx]`) så att kön inte fastnar. Stäng AVV först efter länkat lyckat omprov. Vid rättelse över leveransgränser: AVV.blocks spärrar aktuell rättnings-Task, AVV.affects anger äldre TF/US. De senare visas separat vid leveransavstämning och spärrar G4 för pågående berörd leverans tills rättelsen är belagd; de ändrar inte historiska Task-statusar eller ersätter egna TF/ACC. Om redan godkänt TF påverkas, ompröva dess belägg uttryckligen före ny acceptans. `result: partial` kan styrka en avgränsad rättning utan att avsluta hela testfallet.

**Maskinell och mänsklig kontroll.** Motorn kontrollerar matrisens aktuella tillstånd, relationer och obligatoriska fält. Granskaren jämför med föregående revision, bedömer bevisens innehåll, granskar kodens faktiska avgränsning och verifierar att referenserna avser rätt beslut. En giltig matris ger inget automatiskt godkännande.

**Oberoende kontroll.** Läs relevanta ändringar en gång och kontrollera CI-loggens PR-revision, bas, kommando och utfall. Återanvänd gröna resultat för samma kandidat och omfattning. Vid ändrad bas eller kod, saknat belägg eller konkret risk, kör bara berörda prov. Välj extra negativa prov eller mutationer när en specifik risk motiverar det. Omprov av AVV kvarstår. Citera YAML-värden med PR-nummer. Ange Git-revision (full SHA för nya belägg, äldre kort SHA tillåts) och konkret PR-/CI-referens eller `review:` följt av befintligt granskningsunderlag. Formatvalidering bevisar inte att provet körts.

**Körning.** Ange ändrad funktion, kontrakt eller risk och exakt urval i befintligt provunderlag. Länkade TF, filnamn och tillgängliga prov är ingen körkö. Välj i `verify_cmd` namngivet Node-prov med `--test-name-pattern` i blandade filer (hel testfil endast om alla fall berörs), Python-klass/metod eller webbläsarens `--check` där det stöds eller en `--story`. Vid namnfilter måste loggen visa vilket namngivet fall som faktiskt kördes. Noll träffar eller enbart godkänd testfil får aldrig användas som EV. En arbets-PR kör en samlad scope- och mandatkontroll för valda Tasks samt deras riktade kommandon (identiska kommandon körs en gång; närliggande rena Node-testkommandon kan samlas utan att bredda scope). Story-provet kan startas genom CI med Storyns ID. G4/FULL körs endast för en komplett avsedd leveranskandidat med produktdiff eller på uttrycklig beställning med LEV-ID. Grennamn räcker aldrig. En arbets-PR startar inte automatiskt hela produktens testsvit. Nya produktändringar kräver Task-ID:n i arbets-PR. En integrations-PR med produktdiff får köra G4 först när samtliga Tasks i dess LEV är klara och deras belägg kan granskas; G4 kan också köras på integrerad main. Återanvänd samma belägg mellan arbete, granskning och CI enligt ovan. Matrisändring valideras och metodändring omprovar berörd metod. Produktägaren beslutar fortfarande acceptans.

Vid G4: gruppera utestående mänskliga TF efter samma användarscenario, testdata och mottagare. Använd ett sammanhållet möte/protokoll i befintlig leveransgranskning med revision, deltagare, miljö/storlek, faktisk observation och PASS/FAIL/NOT RUN per TF-ID. Återanvänd verifierade delbelägg och fixtures; maskinbelägg ersätter inte läsare, mottagare eller produktägarens ACC.

### 3.7 Kombinationsprov

När ändringen medför konkret risk i delade data, geometri eller tillstånd ska ett relevant gemensamt fall utformas och köras på Story- eller leveransnivå. Kör det på Task-nivå endast när ändringen faktiskt berör den gemensamma regeln. Ange deltagande krav, testdata, förväntat resultat och kontroll efter återgång. Kombinera normalfall med samtidighet, gränsdatum, avbrott eller hög täthet efter risk. Exempelvis prövas en, två och tre samtidiga gemensamma aktiviteter på intilliggande och separerade spår. Kontrollera också återläsning och påverkan på export vid direkt påverkan.

## 4. Pythonmotorn (`tools/work.py`) – Kontext-, mandat- och tokeneffektivitet

När kravmatrisen omfattar hela systemet är det dyrt och brusigt för en LLM att läsa råfilerna i `matrix/`. All inläsning, planering, mandatkontroll och kontextskärning sker därför genom `tools/work.py`.

**Modulansvar och förvaltning:** `tools/work.py` är enda CLI. Under `tools/work_engine/` äger `schema` status och länkriktning, `graph` inläsning och traversering, `dependencies` blockerare, `gates` G0–G5, `validation` kontrollordning, `context` utsnitt och mätning, `planning` körbarhet, `scope` git- och importkontroller, `reporting` läsvyer och `cli` kommandon. Metodtexten är normativ och arkitekturchecklistan hämtas direkt därifrån; en metodändring uppdaterar först sin ägare och därefter berörda prov.

### 4.1 Kärnkommandon över hela livscykeln

```bash
# 1. Snabb orientering (~300–500 tokens) när en ny LLM-session startar
python tools/work.py status

# 2. Extrahera enbart det korta agentkontraktet (§7) utan att läsa hela specifikationen
python tools/work.py contract

# 3. Arkitektur- och driftunderlag från målbilden (hela eller per domän)
python tools/work.py context --phase arch [--domain kassa]

# 4. Realistisk leverans- och byggplan (topologisk ordning, ärvda blockerare, kritisk linje)
python tools/work.py plan [--delivery LEV-02]

# 5. Nästa godkända, lediga, körbara uppgifter med beräknad komplexitetsnivå (low / strong)
python tools/work.py next

# 6. Kirurgiskt kontextutsnitt för en specifik Task, Story eller granskning
python tools/work.py slice T-014+T-015 --profile lean
python tools/work.py slice T-014 --profile deep
python tools/work.py slice T-014 --profile review

# 7. Tvåskiktad konsekvensanalys vid agil ändring (CR) – direkt vs potentiell påverkan
python tools/work.py impact FK-012

# 8. Scope- och hygienkontroll (committade, ocommittade och untracked filer) + helgraf
python tools/work.py check-scope T-014
python tools/work.py validate
```

### 4.1.1 Samlad rapport och mätning

- `python tools/work.py report` genererar en samlad läsvy vid leveransavstämning eller på begäran. Läs omfattningen per Story, Task och testfall; direkt Task-EV skiljs från relaterat TF-EV. Använd `plan` endast när verkliga gruppberoenden behöver ordnas. Redovisa antalet klara objekt mot hela planerade antalet per typ.
- `python tools/work.py measure T-016 --base origin/main` mäter samtliga tre profiler i byte och tokens med valfri installation av `tiktoken` och kodningen `o200k_base` (utan `tiktoken` redovisas exakta byte/rader och tydligt märkta tokenuppskattningar). Ange korrekt jämförelsegren. Prioritera faktisk tokenförbrukning och Chat/Codex-kvot om tillgängliga, annars ange okänt. Lean-utdragets storlek är en proxy. Jämför antal uttag, onödiga anrop och omtag före väggtid.
- P0 omfattar uppgift, berörda krav, testreferenser, beslut och spärrar. P1 tillkommer vid delade moduler, ändrade beroenden eller regressionsrisk. P2 omfattar historik och alternativa lösningar vid behov. Om P0 blir för stort delas uppgiften. Bevara blockerare även i lean.
- `slice` och `impact` för en Task identifierar importerande moduler utifrån filmandat och relativa JavaScript-importer. Granska även dynamisk användning, händelser och gemensamma data. Kör endast integrationsprov som påverkas av ändringen vid Task-avslut; större sammanhängande flöden körs på Story/leveransnivå.

### 4.2 Tvåblocks-utdata, obligatoriskt beroendearv och leveransskärning i `slice`
För att hålla modellens uppmärksamhet skarp och prioritera obligatorisk kontext framför blind nedskärning skriver `work.py slice` ut **ren Markdown i två fasta block** samt en kort tokenuppskattning:

1. **Block 1 – Statiskt projektprefix (identiskt mellan anrop):** Det extraherade agentkontraktet från §7 (mellan `AGENT-CONTRACT`-markörerna), globala `IFK` (`scope: global`) och godkända `ARK` (`status: approved`), helt utan tidsstämplar eller rörliga fält. *(Ger förutsägbar struktur och kan ge prompt-cache-vinst när Block 1 injiceras som fast systemkontext eller återanvänds mellan upprepade `slice`-anrop i samma session; körs `status` före `slice` i en vanlig chatt är prefixet däremot nytt per session.)*
2. **Block 2 – Uppgiftsspecifikt utsnitt efter profil (med leveransskärning och beroendearv):**
   - **Obligatoriskt arv i utförandeprofiler (`lean` och `deep`):**
     - Acceptansvillkor (`ac`) skrivs alltid ut för direkt implementerade `US`.
     - Ärvda olösta hårda blockerare (`DEP`, `AVV`, olåst `ARK`, öppet `BES`, ofärdiga `US`/`EP`/`TK` i `depends_on`) och kopplade `RISK` (via `mitigates` och `RISK.affects`) synliggörs.
     - Indirekt relevanta icke-`rejected` `TK` (och deras `BES`/`RISK`) hämtas i första hand via **TF-snittet** (de `TK` som verifieras av samma leveransskopade `TF` som validerar Taskens `US`) samt via direkt `TK --satisfies--> US`. För uppdelade E2E-/enhetstester där dessa ger noll `TK` används `TK --satisfies--> FK <--derives-- US` som **fallback**, och `TK` vars samtliga `TF` tillhör *andra* leveranser exkluderas alltid i `lean`.
     - **Leveransskärning av `TF`:** När fokusnoden tillhör en leverans (`delivery`) filtreras kopplade `TF` i **samtliga** profiler (`lean`, `deep`, `review`) till aktuell leverans (eller leveransoberoende `TF`) så att senare leveransers testfall inte läcker in.
   - `--profile lean` *(för välavgränsad kodning och snabba `low`-modeller)*: Direkt kopplade krav, `US` med `ac`, relevanta `TK`, ärvda blockerare/risker, berörda `BES`, exakt `write_scope`, selektiva `read_refs`, leveransskopade Taskens `test_refs` och `verify_cmd`; övriga relaterade TF visas som ID och fördjupas vid behov. Story-utdraget fokuserar på sitt representativa prov; direkt Story-AC bevaras. Explicita TF och deras verifierade FK/IFK/TK visas med hela kriteriet; mänskligt utfall kräver fortfarande G4. Risk- och blockerarurval bevaras. Indirekta krav/TK visas som ID/titel; fördjupa endast vid påverkan. All övrig grafhistorik strippas. Direkt resolves-AVV visas även om eget blockerarundantag gäller; explicita äldre påverkanstest visas separat, inte som Task-prov. Grupputdrag visar ett prefix och deduplicerar gemensamma fakta.
   - `--profile deep` *(för komplexa flöden, arkitekturkänslig kod och `strong`-modeller)*: Full spårbarhetsgren (`BEH` → `T` inkl. `US.ac` och relevanta `TK`), 1–2 hopp till angränsande beroenden, aktiva `DEP`/`RISK`, `BES`-historik och eventuella `AVV`/`CR`.
   - `--profile review` *(för oberoende granskning i steg 12)*: Samma bindande krav, risker, beslut, AVV och scope som lean; indirekt kravbakgrund som ID/rubrik, ändrade filer mot `--base <bas>`. Läs berörda diffar filvis och hämta utfall från CI. Utförarens egna chattresonemang utelämnas medvetet för att förhindra konfirmeringsbias.

`slice` varnar när uppskattningen för Block 2 överskrider profilens budget. Mät exakt vid behov med `python tools/work.py measure <ID> --base <bas>` och tiktoken. Det fasta Block 1 räknas separat.

### 4.3 Körbarhet, byggmandat och komplexitetsmärkning (`low` vs `strong`)
Metoden skiljer skarpt mellan fyra tillstånd så att en agent aldrig tjuvstartar kodning utanför mandat:
- **Planerad (`draft`):** Beskriven i en leveransskiva, men inte klar eller godkänd för start.
- **Tekniskt möjlig:** Interna beroenden klara i `plan`, men saknar ännu aktivt leveransmandat eller stoppas av externt villkor.
- **Körbar & godkänd för genomförande (`work.py next`):** En Task erbjuds av `work.py next` **endast** när samtliga villkor är uppfyllda:
  1. `status` är uttryckligen `ready` (aldrig `draft` eller `rejected`),
  2. Taskens `delivery` (`LEV`) har aktivt byggmandat (`status: active`),
  3. ingen **ej mergad** Git-gren (`task/<T-ID>[-namn]` eller `task/<T-ID>+<T-ID>-namn`, kontrollerad med `--no-merged` mot `main`/`origin/main`) visar att uppgiften redan är påbörjad av en annan session/agent,
  4. samtliga direkta hårda `depends_on` är klara, och
  5. inga direkta eller **ärvda** hårda blockerare finns längs `EP ← US ← T` eller `TK ← T` — inklusive samtliga ofärdiga hårda `depends_on` (`EP`, `US`, `TK`, `T`, `DEP`, `ARK`), öppna `AVV`, ej godkända `ARK` samt öppna `BES` på berörda `FK`, `US`, `TK` eller `ARK`.

För en gemensam arbets-PR kan `ready`-Tasks med gruppinterna beroenden väljas utöver `next` enligt §7. När kodkön är tom visar `status`/`next` även kvarvarande G3/G4-prov och ägaracceptans, samt blockerare och rättningsbehov. `work.py plan` använder samma beroendearv för både `US` och `T`, skiljer pågående/`in_review`-Tasks från körbara spår, redovisar externa mjuka beroenden (`soft`) och markerar tydligt när en `T` blockeras av en inaktiv (`draft`) leveransskiva.

För varje godkänd, körbar Task beräknar `work.py next` deterministiskt en rekommenderad modellnivå (`tier`) ur grafen (med respekt för ev. manuell `min_tier` på noden):
- **`low`** när `write_scope` är isolerat till en modul, inga delade kontrakt eller databasscheman ändras, inga externa `DEP`, globala `IFK` eller höga/kritiska `RISK` berörs och automatiserade `TF` finns på plats.
- **`strong`** så snart databasschema, delade kontrakt, auth/betalning, global `IFK`, externt `DEP` eller hög/kritisk `RISK` berörs – samt vid arkitekturarbete (steg 6–9) eller eskalering efter misslyckade rättningsförsök.

| Arbetsfas | Rekommenderad nivå & profil | Fokus |
|---|---|---|
| **Behov, triage & krav (Steg 1–5)** | Medel/Stark modell | Inventering av koncept eller legacy-kod (`legacy_ref`), behov, krav och Epics. |
| **Arkitektur, drift & testdesign (Steg 6–10)** | Stark modell (`context --phase arch`) + korsgranskning | Datamodell, backend/drift-checklista, alternativ för `BES`, risker och negativa `TF`. |
| **Avgränsad implementation (Steg 11, `tier: low`)** | Snabb `low`-modell (`slice --profile lean`) | Fokuserad kodning inom `write_scope` mot färdigt `verify_cmd`. |
| **Komplex/kritisk implementation (Steg 11, `tier: strong`)** | Stark modell (`slice --profile deep`) | Betalning, auth, migrering, delade kontrakt och hög risk. |
| **Verifiering & PR-review (Steg 12)** | Motsatt modellfamilj / ny session (`slice --profile review`) | Oberoende granskning mot krav och verifierade utfall enligt §3.6. |

### 4.4 Graf- och kvalitetshygien i `work.py validate` och `check-scope`
`validate` håller modellen frisk över tid utan manuell detaljgranskning av råfiler:
- Giltig YAML-syntax, välformade relationsposter och strikt kontroll av tillåtna `status`-värden (§3.5) i samtliga filer i `matrix/` (inga dubblett-ID:n, brutna ID-referenser, cykler i `depends_on` eller ogiltiga länkriktningar enligt §3.3). Övriga kommandon avbryter direkt (`fail-fast`) vid inläsningsfel.
- Obruten spårbar koppling uppåt till `BEH` för icke-`rejected` `FK`, `IFK`, `US`, `TK` och `T` (undantaget rena `LEV-00`/bootstrap- och teknik-Tasks kopplade till `ARK`).
- I **aktiva leveransskivor** (`status: active`) som **inte** är bootstrap (`bootstrap: true` / `LEV-00`):
  - För `OR`-grenar får högst en icke-`rejected` gren ligga aktiv och ett godkänt `BES` måste peka på vinnande gren (förlorande grenar sätts till `status: rejected`).
  - Alla UI-berörda `US` (`ui: true`) har ett kopplat godkänt design-`BES` med `category: design` (eller `ui`) — antingen direkt på `US`, ärvt från dess `EP`, eller via en godkänd global UI-`ARK` märkt `category: design`.
  - Alla tillämpliga krav (`US`, `FK`, `IFK`) i aktiv leverans samt de höga/kritiska `RISK` som berör leveransen (via `RISK.affects` eller leveransens `TK`/`ARK`/`TF`) har minst ett kopplat `TF` (`verifies` / `validates` / `mitigates`).
- Alla `read_refs` på `ready`-markerade Tasks existerar på disk, och inga `summary`-fält överskrider `max_summary_chars` eller innehåller kodblock (` ``` `).

`check-scope <T-ID> [<T-ID> ...]` kontrollerar valda Tasks samlade `write_scope` och unionen av **committade** ändringar (`<base>...HEAD`), **ocommittade** ändringar i arbetskopian (`HEAD`) samt **untracked** ej ignorerade filer samt säkerställer att ingen produktionskod importerar från `spikes/`.

---

## 5. Miljöneutralt arbetsflöde, agil ändring och överlämning i GitHub

### 5.1 Så kan valfri LLM läsa och fortsätta utan chatthistorik
Ingen kunskap får låsas in i ett enskilt AI-verktygs chattminne. Varje ny session – oavsett om man byter verktyg, modellfamilj eller återupptar arbetet dagen efter – startar med samma tre deterministiska steg:
1. `python tools/work.py status` för att se aktiv leveransskiva, öppna beslut/avvikelser och godkända, lediga Tasks. *(Kör `python tools/work.py contract` endast om sessionen inte därefter kör `slice`, eftersom `slice` redan levererar hela §7-kontraktet i Block 1.)*
2. `python tools/work.py slice <ID> --profile <lean|deep|review>` för att ladda exakt de krav, acceptansvillkor, arkitekturregler, ärvda blockerare, referenser och det korta agentkontrakt (§7) som gäller uppgiften.
3. Vid fortsatt arbete, kontrollera grenens status och ändrade filer enligt §7. Återanvänd giltiga resultat enligt §3.6.

Använd målgrenen för aktuell PR som `<bas>`. Ange föregående gren vid staplade PR:er. CI väntar tills PR:en är redo för granskning. Vid G4 körs samlad JS-, metod- och webbläsarregression. För denna fristående offline-HTML körs lokal fil med nät av/på en gång vid leverans. HTTP provas och redovisas separat endast vid konkret HTTP-relaterat krav eller risk. Dokumentera uteblivna prov som ej körda.

### 5.2 Disciplinerad exekvering och ren kodgren mot scope creep
- **Ren arbetsgren per sammanhängande funktion:** `task/T-014+T-015-funktion` listar en eller flera Tasks i samma aktiva LEV, i beroendeordning. En Task är en arbetsenhet, inte en PR. CI nekar okända/avslutade Tasks, andra leveranser och olösta blockerare utanför gruppen. Scope är unionen av valda Tasks; aldrig `matrix/` på arbetsgrenen. `next` känner igen varje ID i ej mergade grenar. Efter merge registreras berörda EV/AVV/status i en samlad integrationscommit; varje avslutad Task har eget direkt EV-belägg, men samma EV kan länka flera Tasks med styrkta utfall.
- **Hård `write_scope`-disciplin:** `work.py check-scope` fångar committade, ocommittade och ospårade (`untracked`) filer utanför `write_scope`. Om en fil utanför `write_scope` behöver ändras stannar modellen och rapporterar `BLOCKERAD: SCOPE`.
- **Oberoende granskning och nödstopp mot dyra loopar:** Granskning i steg 12 sker med `--profile review` (i ny kontext och gärna annan modellfamilj) med riskstyrda kompletteringar enligt §3.6. Om samma testfall eller `AVV` misslyckas **2 gånger i rad** avbryts gissningsloopen, läget dokumenteras på PR:en och uppgiften eskaleras till starkare modell eller produktägaren.

### 5.3 Agil ändringshantering utan nya årsringar (`CR` + tvåskiktad `impact`)
Krav, beslut och insikter får och ska kunna ändras under resans gång – men aldrig genom tysta specialfall direkt i koden:
1. Skapa eller uppdatera ändringen via en `CR` i `matrix/changes.yaml` som pekar ut berörda noder (`amends`, inkl. `BES`).
2. Kör `python tools/work.py impact <ID>`. För att både fånga berörda användarflöden vid ändring av delade `TK`/`ARK` och undvika helprojektsexplosion via globala `IFK` redovisar `impact` två tydligt åtskilda nivåer:
   - **Direkt påverkan (måste omprövas/omverifieras):** Nedströms-BFS kombinerat med icke-transitiv 1-hoppsutvidgning från påverkade `TF` via `TF --validates--> US` samt `US <--implements-- T <--evidences-- EV` och `ACC --accepts--> US/EP/LEV`. Påverkade `T`, `EV` och `ACC` lyfts ut tydligt under *"Bör omverifieras / omprövas (T / EV / ACC)"*.
   - **Potentiell påverkan (kräver bedömning):** Från startnoden om den är `TK`/`ARK` samt från nedströms träffade `TK` (vid t.ex. ändrad `ARK`), 1 hopp `satisfies` till `FK` eller icke-global `IFK` (`scope != global`) och 1 hopp inkommande `derives` till `US` som inte redan är direkt träffade. Globala `IFK` utesluts från potentiell spridning.
3. Uppdatera berörda noder (och markera påverkade `T`/`EV`/`ACC` för omverifiering/omprövning) innan eller i samband med kodändringen. På så sätt förblir arkitektur, kravmatris och kod i synk genom hela projektets livslängd.

---

## 6. Risker och inbyggda motåtgärder

| Risk | Motåtgärd i v0.6.5 |
|---|---|
| **Årsringar och spagettikod återuppstår** | Hela målbilden (`BEH`/`FK`/`IFK`) kopplas till en sammanhängande `ARK`/`TK` i Horisont A innan funktionell produktionskod byggs, och ändringar går via `CR` + tvåskiktad `impact`. |
| **Tjuvstart, dubbelbokning eller förbigångna blockerare** | `work.py next` kräver `status: ready`, aktiv `LEV`, ingen öppen gren som listar Task-ID:t samt noll direkta eller ärvda hårda blockerare (`EP → US → T`, `TK → T`, öppna `AVV`/`BES`, olåsta `ARK`). |
| **`write_scope`-krock med `matrix/`** | Arbetsgrenen listar Tasks och rör bara kod/tester inom deras samlade `write_scope`; `next` läser aktiva task-grenar i Git och `EV`/`done` bokförs vid granskning/merge. |
| **Statusglidning och oavgjorda `OR`-grenar** | Låst statusmaskin per nodtyp (§3.5) validerad av `validate`; `OR`-val pekar ut vinnaren via `BES` och sätter förlorande alternativ till `status: rejected`. |
| **Blinda fläckar i `slice` eller `LEV`-läckage** | `slice` skriver alltid ut `US.ac`, inkluderar ärvda blockerare och risker (inkl. `RISK.affects`), hämtar `TK` via både `TF`-snitt och `satisfies`/`derives` samt leveransfiltrerar `TF` i alla profiler. |
| **Blinda fläckar vid ändring av delade `TK`/`ARK`** | `impact` skiljer direkt påverkan (inkl. `TF → US → T/EV/ACC`) från potentiell påverkan (`TK`/`ARK` och nedströms `TK` → `FK`/icke-global `IFK` ← `US`) utan helprojektsexplosion via globala `IFK`. |
| **Blinda fläckar inom backend och drift** | Obligatorisk 6-punkts Backend- & Driftchecklista i `context --phase arch` samt krav på 2–3 tydliga alternativ i klartext inför produktägarens `BES`. |
| **Scope creep under kodning (inkl. ocommittade filer)** | Låst `write_scope` per Task och gruppens uttryckliga union, maskinell kontroll med `work.py check-scope` på committade, ocommittade och untracked filer samt strikt förbud mot import från `spikes/`. |
| **Spårbarhetsteater (tomma `LEV-00`-tester eller falskt design-`BES`)** | `LEV-00` (`bootstrap: true`) undantas från affärsrisk-`TF`; aktiva leveranser kräver `TF` för berörda krav/risker och explicit `category: design` (direkt eller ärvt via `EP`/UI-`ARK`). |
| **Konfirmeringsbias och dyra rättningsloopar** | `--profile review` döljer utförarens chattresonemang och körs i ny kontext; max 2 rättningsförsök på samma test/`AVV` före stopp och eskalering. |
| **Synkdrift mellan metod och agentkontrakt** | Agentkontraktet (§7) ligger inbakat i denna fil och extraheras maskinellt av `work.py`. |

---

## 7. Operativt agentkontrakt (maskinläsbart utdrag)

*Detta avsnitt är det normativa kontraktet för alla AI-modeller och verktyg. `tools/work.py contract` och `tools/work.py slice` läser automatiskt innehållet mellan markörerna nedan så att agenter inte behöver läsa hela specifikationen.*

<!-- AGENT-CONTRACT:START -->
### AGENTKONTRAKT v0.6.5

1. Orientera med `work.py status` **eller** `next` när uppgift saknas. Hämta ett `slice <ID[+ID]> --profile lean|review|deep`; `plan` endast vid gruppberoenden, arkitektur via `context --phase arch`. Läs selektivt.
2. Kräv G0–G1: godkänd baslinje, aktiv LEV och lediga ready-Tasks. Samla närliggande Tasks i beroendeordning i **en** `task/T-014+T-015-funktion`. Kontrollera claims och `task_group_errors` före tilldelning och arbete; endast tidigare gruppmedlem får lösa hårt beroende.
3. Matris: korta unika sammanfattningar, giltiga statusar/refs; `validate` vid matrisändring. Registrera gemensamt mandat före arbetsgrenen om det saknas; efter review en samlad integration av status/EV, direkt belägg per Task. Ingen PR per intern övergång.
4. Arbetsgren: endast unionen av write_scope, inga matrisändringar eller import från spikes/. Vid scope- eller kravfel stanna: BLOCKERAD SCOPE/KRAV. Återuppta befintlig claim, kontrollera git status och riktig bas/diff; läs relevanta ändringar en gång.
5. Kör verify_cmd med exakt selektor per ändrad regel/risk (§3.6) och en samlad check-scope mot riktig bas. Namnprov kräver loggat utfört fall för EV, aldrig noll träffar eller enbart filpass. Granska oberoende med review-utdrag; återanvänd belägg för samma revision/bas/omfattning, komplettera konkreta risker. Två likadana fel: dokumentera och eskalera.
6. G2: in_review före done; G3 ett representativt flöde; G4 samlad regression endast på komplett kandidat eller explicit LEV-beställning och mänskliga scenarier med utfall per TF. Följ status/next även när kodkön tom, report vid leverans. ACC endast produktägaren.
<!-- AGENT-CONTRACT:END -->
