# AI-driven krav- och leveransstyrning v0.6.1

**Metodspecifikation v0.6.1 · 22 december 2026 · 14-stegskedja, arkitektur mot årsringar, YAML-matris och inbakat agentkontrakt**

## Syfte och grundprinciper

**Vad vi vill åstadkomma**  
Produktägaren ska kunna inventera, definiera behov, prioritera och styra ett helt mjukvaruprojekt – från nyutveckling till ombyggnad av en befintlig kodbas med teknisk skuld – i en sammanhängande, spårbar modell. Arbetssättet ska:
1. **Motverka årsringar i koden** genom att hela målbilden belyses och en sammanhängande arkitektur läggs innan produktionskod börjar växa.
2. **Överbrygga kunskapsluckor inom backend och drift** genom att tvinga fram genomtänkta arkitektur- och driftförslag från LLM:en som produktägaren kan ta ställning till i klartext.
3. **Möjliggöra agil, realistisk leverans utan scope creep** genom att bryta ner bygget i ordnade leveransskivor (Epics, Stories och avgränsade Tasks) där varje AI-modell får exakt den kontext uppgiften kräver.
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
För att både undvika årsringar i arkitekturen och slippa tung vattenfallsplanering arbetar metoden med **två horisonter över samma 14 steg**:

- **Horisont A – Målbild & Helhetsarkitektur (hela projektets kända omfattning före produktionskod):**  
  Steg 1–3 (`BEH`, `FK`, `IFK`), övergripande klustring i steg 4–5 (`EP` och grova `US`) samt sammanhängande systemgrund i steg 6–7 (`TK`, `ARK`) inklusive centrala vägval (`BES`) och kända huvudrisker (`RISK`). Detta säkerställer att datamodell, modulgränser och drift sitter ihop för hela slutmålet innan första produktionsmodulen byggs.
- **Horisont B – Agil Leveransplan & Bygge (en leveransskiva i taget, `LEV-00`, `LEV-01`, `LEV-02` …):**  
  Skarp nedbrytning av steg 4–5 (`US` med binära acceptansvillkor), steg 8–10 (`DEP`, `RISK`, `TF`) och exekvering i steg 11–14 (`T`/`PR`, `EV`, `ACC`, `LEV`) görs iterativt per leveransskiva.

### 1.2 De 14 stegen i detalj

| # | Steg | Prefix | Horisont | Roll, grening och koppling |
|---:|---|---|---|---|
| 1 | **Användarbehov** | `BEH` | Horisont A | Verksamhets-, användar- och UI-behov. Vid ombyggnad anges `legacy_ref` och triage (`BEHÅLL` / `ÄNDRA` / `SLÄNG` / `NYTT`). Ett behov kan grena till flera krav, och flera behov kan uppfyllas av samma krav (`M:N`). |
| 2 | **Funktionella krav** | `FK` | Horisont A | Vad systemet ska göra, inklusive UI-beteende och affärsregler. Många-till-många mot behov, stories och tekniska krav (`AND`/`OR`). |
| 3 | **Icke-funktionella krav** | `IFK` | Horisont A | Kvalitet, prestanda, säkerhet, tillgänglighet, kontrast, responsivitet och driftbarhet. Ofta globala krav som refereras av många delar. |
| 4 | **Användarstory** | `US` | A (skiss) / B (skarp) | Sammanhängande användarflöde med konkreta, binära acceptansvillkor (`ac`) och ev. referens till designbeslut (`BES`). |
| 5 | **Epic** | `EP` | Horisont A/B | Grupperar sammanhängande stories till ett tydligt funktionsområde (`US → belongs_to → EP`). |
| 6 | **Tekniska krav** | `TK` | Horisont A/B | Datamodell, API-kontrakt, integrationer, datamigrering och modulgränser. Kan uppfylla `US` eller (för rena backend-/migreringskrav) direkt `FK`/`IFK`. |
| 7 | **Arkitektur** | `ARK` | Horisont A | Låsta strukturbeslut, tekniska mönster och driftupplägg som delas över hela systemet. |
| 8 | **Beroenden** | `DEP` | Horisont A/B | **Externa** beroenden och gränsytor (t.ex. betalleverantör, frakt, mejl, hosting, legacy-export). Intern byggordning mellan `EP`, `US`, `TK` och `T` uttrycks direkt med `depends_on`-länkar (`hard` / `soft`). |
| 9 | **Risker** | `RISK` | Horisont A/B | Kända tekniska eller affärsmässiga risker, felscenarier och motåtgärder – kopplade till `ARK`, `TK` och `DEP`. |
| 10 | **Testfall** | `TF` | Horisont B | Konkreta, observerbara prov (både positiva och negativa) som specificeras före kodning av en skiva och kopplas till krav och risker. |
| 11 | **Implementation / Kod** | `T` / `PR` | Horisont B | Avgränsade **Tasks och Pull Requests** (`M:N`). Varje `T` har låst `write_scope`, `read_refs` och `verify_cmd` för att hålla fokus och förhindra scope creep. |
| 12 | **Verifiering / Validering** | `EV` | Horisont B | Kort evidensreferens (testutfall + oberoende PR-granskning i ren review-kontext). Blir komplett när kopplade `TF` och `T` är styrkta. |
| 13 | **Acceptans** | `ACC` | Horisont B | Produktägarens godkännande mot ursprungligt behov (steg 1) och samlad evidens (steg 12). |
| 14 | **Leverans** | `LEV` | Horisont B | Ordnad leveransskiva (`LEV-00`, `LEV-01` …), merge till `main` och taggad release. |

### 1.3 Tvärgående styrningsobjekt (förstklassiga noder i grafen)
- **`BES` · Bindande beslut:** Dokumenterar produktägarens val mellan alternativ – exempelvis arkitektur- och driftval, val av vinnande gren vid `OR`-lösningar samt visuella designval före UI-kod.
- **`CR` · Ändringsbegäran:** Kontrollerad ändring av redan fastställda behov, krav eller arkitektur under byggets gång, kopplad till automatisk konsekvensanalys (`work.py impact`).
- **`AVV` · Avvikelse:** Registrerat fel eller granskningsfynd vid misslyckat testfall eller PR-review som blockerar berörd `T`/`US`/`EP` tills det åtgärdats.

### 1.4 Designavstämning (UI som krav + `BES`)
UI har ingen egen kolumn i kedjan; visuella behov och regler fångas i `BEH`, `FK` och `IFK`. Före första produktions-PR för ett nytt gränssnitt eller nytt visuellt mönster måste produktägaren fatta ett registrerat `BES` (tema, färgroller, layout/referens) utifrån 2–3 tydliga alternativ eller en befintlig referens. Tystnad är aldrig ett godkännande.

---

## 2. Arkitekturstöd, Backend/Drift-brygga och Spikes

För att förhindra att en ny kodbas ärver gamla strukturer eller växer fram genom kortsiktiga påbyggnader använder metoden tre mekanismer innan och under bygget.

### 2.1 Obligatorisk Backend- och Driftchecklista (Steg 6–9)
LLM:er tenderar att fokusera på "happy path"-funktionalitet om de inte styrs. När Pythonmotorn plockar ut underlag för arkitekturarbete (`work.py context --phase arch`) måste arkitekturförslaget (`ARK`, `TK`, `RISK`, `BES`) uttryckligen besvara sex punkter utifrån projektets `BEH`, `FK` och `IFK`:

1. **Datamodell & sanning:** Vilka entiteter är beständiga snapshots (t.ex. lagda ordrar/kvitton) och vilka är föränderlig masterdata (t.ex. produktkatalog)? Hur hanteras databasmigreringar över tid?
2. **Integritet & felhantering:** Hur skyddas kritiska flöden mot dubbelklick, nätverksavbrott, samtidiga köp och dubbla webhooks (transaktioner, låsning, idempotens)?
3. **Säkerhet & behörighet:** Hur separeras publik kund, administratör och bakgrundsjobb/webhooks? Hur hanteras hemligheter och API-nycklar?
4. **Drift, miljöer & observerbarhet:** Hur ser lokal utvecklingsmiljö, test/staging och produktion ut? Hur driftsätts koden och var syns fel och loggar när något går sönder?
5. **Backup & återställning:** Hur säkerhetskopieras databas och uppladdad media, och hur verifieras att återställning faktiskt fungerar?
6. **Legacy-migrering (vid ombyggnad):** Vilken data och vilka URL:er/integrationer måste migreras från det gamla systemet, och vad slängs enligt `BEH`-triagen?

För varje väsentligt vägval presenterar LLM:en **2–3 alternativ i begriplig klartext** (med avvägning mellan *komplexitet, driftbörda, kostnad och risk*) så att produktägaren kan fatta ett välgrundat `BES`.

### 2.2 Utforskande Spikes (`spikes/`)
För att slippa gissa kring oprövad teknik, externa API:er eller UI-koncept tillåts alltid isolerade prototyper och småtester i katalogen `spikes/` (t.ex. `spikes/payment-webhook-test/`):
- En spike har som enda syfte att besvara en öppen `RISK`, `ARK`-fråga eller ett `BES`.
- Produktionskod får **aldrig** importera kod från `spikes/` (verifieras maskinellt via `work.py check-scope`).
- Själva lärdomen skrivs in som kort slutsats i matrisen (och eventuell fördjupning i `docs/`), inte som återanvänd spagettikod.

### 2.3 Grundplatta som första leveransskiva (`LEV-00 Bootstrap`)
Den första leveransskivan i ett projekt eller en ombyggnad är normalt `LEV-00`, som enbart sätter upp repo-skelett, databaskoppling/migreringsverktyg, linter, byggsteg och testramverk enligt beslutad `ARK`. Därmed har varje efterföljande funktionell Task (`T-001` och framåt) ett fungerande `verify_cmd` från första dagen.

---

## 3. Matrisens lagring i YAML, innehållsregel och grafschema (`matrix/`)

### 3.1 Uppdelad YAML-struktur för läsbarhet och parallellt arbete
Matrisen lagras i **uppdelade YAML-filer** per skikt och leveransskiva (läses med `PyYAML` och valideras strikt via `work.py validate`). Det ger hög läsbarhet i GitHub PR:er, minimala merge-konflikter vid parallellt arbete och snabb, selektiv inläsning när `tools/work.py` bygger **en enda riktad acyklisk graf (DAG)** i minnet:

```text
matrix/
  config.yaml                 # Projekt-ID, sökvägar, domäner och tokenbudgetar
  01-behov.yaml               # Steg 1: BEH (inkl. legacy_ref och triage)
  02-krav.yaml                # Steg 2–3: FK och IFK
  03-arkitektur.yaml          # Steg 6–9: ARK, TK, BES, externa DEP och globala RISK
  deliveries/
    LEV-00-bootstrap.yaml     # Grundskelett, testramverk och miljösetup
    LEV-01-katalog.yaml       # EP, US, TF, T, EV, ACC, LEV för leverans 1
    LEV-02-kassa.yaml         # EP, US, TF, T, EV, ACC, LEV för leverans 2
  changes.yaml                # Tvärgående CR och aktiva AVV
```

### 3.2 Innehållsregel: Korta formuleringar + referenser
Matrisen är ett **index- och styrningslager**, inte ett dokumentarkiv:
- Varje nod innehåller strukturerad metadata, en kort sammanfattning (`summary`, normalt 1–3 meningar) och en lista med fil- eller URL-referenser (`refs`).
- Längre API-kontrakt, ADR-resonemang, datamodellsscheman, legacy-kod och PR-diskussioner ligger i sina naturliga filer (`docs/`, kodfiler, GitHub PR:er) och pekas ut via `refs` / `read_refs`.
- `work.py validate` kontrollerar både YAML-syntax och att nodernas textfält håller sig inom teckenbudgeten så att matrisen aldrig sväller okontrollerat.

### 3.3 Låsta länkriktningar (inbäddade på noderna)
Relationer deklareras direkt på källnoden (ingen separat, svårläst `edges`-lista i slutet av filen). `work.py` bygger automatiskt både framåt- och bakåtlänkar i minnet enligt följande schema:

| Relation (fält på nod) | Från (Källa) | Till (Mål) | Betydelse |
|---|---|---|---|
| `derives` | `FK`, `IFK`, `US` | `BEH`, `FK`, `IFK` | Kravet eller storyn härleds ur behovet/kravet (`M:N`). |
| `belongs_to` | `US` | `EP` | Storyn grupperas i Epicen. |
| `satisfies` | `TK`, `ARK` | `FK`, `IFK`, `US` | Teknisk lösning eller arkitektur uppfyller kravet (`mode: AND \| OR`). |
| `decides` | `BES` | `ARK`, `TK`, `US`, `FK` | Låser vägval (t.ex. backend/drift, UI-design eller vinnande gren i ett `OR`-val). |
| `depends_on` | `EP`, `US`, `TK`, `T` | `EP`, `US`, `TK`, `T`, `DEP` | Intern byggordning eller externt beroende (`hardness: hard \| soft`). |
| `mitigates` | `TK`, `ARK`, `TF` | `RISK` | Teknisk åtgärd, arkitektur eller testfall hanterar risken. |
| `verifies` | `TF` | `FK`, `IFK`, `TK`, `RISK` | Testfallet verifierar kravet, kontraktet eller risken. |
| `validates` | `TF` | `BEH`, `US` | Testfallet validerar användarutfallet mot behovet/storyn. |
| `implements` | `T` | `US`, `TK`, `FK`, `IFK` | Task implementerar delen (flera `T` kan peka på samma mål). |
| `evidences` | `EV` | `TF`, `T` | Kort referens till PR, commit och testutfall som styrker `TF` och `T`. |
| `accepts` | `ACC` | `LEV`, `EP`, `US` | Produktägarens acceptansbeslut mot behov och evidens. |
| `amends` | `CR` | `BEH`, `FK`, `IFK`, `US`, `TK`, `ARK`, `TF` | Ändringsbegäran som uppdaterar tidigare beslutad nod och triggar `impact`. |
| `blocks` | `AVV` | `T`, `TF`, `US`, `EP` | Öppen avvikelse som måste stängas innan målet är klart. |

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
  verify_cmd: npm test -- tests/payments/webhook.test.ts
  pr_ref: null
```

---

## 4. Pythonmotorn (`tools/work.py`) – Kontext- och tokeneffektivitet

När kravmatrisen omfattar hela systemet är det dyrt och brusigt för en LLM att läsa råfilerna i `matrix/`. All inläsning, planering och kontextskärning sker därför genom `tools/work.py`.

### 4.1 Kärnkommandon över hela livscykeln

```bash
# 1. Snabb orientering (~300–500 tokens) när en ny LLM-session startar
python tools/work.py status

# 2. Extrahera enbart det korta agentkontraktet (§7) utan att läsa hela specifikationen
python tools/work.py contract

# 3. Arkitektur- och driftunderlag från målbilden (hela eller per domän)
python tools/work.py context --phase arch [--domain kassa]

# 4. Realistisk leverans- och byggplan (topologisk ordning, kritisk linje, parallella spår)
python tools/work.py plan [--delivery LEV-02]

# 5. Nästa körbara uppgifter med beräknad komplexitetsnivå (low / strong)
python tools/work.py next

# 6. Kirurgiskt kontextutsnitt för en specifik Task, Story eller granskning
python tools/work.py slice T-014 --profile lean
python tools/work.py slice T-014 --profile deep
python tools/work.py slice T-014 --profile review

# 7. Konsekvensanalys vid agil ändring (CR) – visar vad som påverkas nedströms
python tools/work.py impact FK-012

# 8. Scope- och hygienkontroll för pågående kodändring och hela grafen
python tools/work.py check-scope T-014
python tools/work.py validate
```

### 4.2 Tvåblocks-utdata och kontextprofiler i `slice`
För att hålla modellens uppmärksamhet skarp och möjliggöra återanvändning av statisk projektkontext (prompt-cache) skriver `work.py slice` ut **ren Markdown i två fasta block** samt en kort tokenuppskattning:

1. **Block 1 – Statiskt projektprefix (identiskt mellan anrop):** Det extraherade agentkontraktet från §7 (mellan `AGENT-CONTRACT`-markörerna), globala `IFK`, låsta `ARK` och övergripande konventioner (utan tidsstämplar eller rörliga fält).
2. **Block 2 – Uppgiftsspecifikt utsnitt efter profil:**
   - `--profile lean` *(för välavgränsad kodning och snabba `low`-modeller)*: Endast direkt kopplade krav, berörda `TK`/`BES`, exakt `write_scope`, verifierade `read_refs`, konkreta `TF` och `verify_cmd`. All övrig grafhistorik strippas.
   - `--profile deep` *(för komplexa flöden, arkitekturkänslig kod och `strong`-modeller)*: Full spårbarhetsgren (`BEH` → `T`), 1–2 hopp till angränsande beroenden, aktiva `DEP`/`RISK`, `BES`-historik och eventuella tidigare `AVV`.
   - `--profile review` *(för oberoende granskning i steg 12)*: Ursprungligt `BEH`, `FK`/`IFK`, `US` (`ac`), `TF` + aktuell `git diff` och testutfall. Utförarens egna chattresonemang utelämnas medvetet för att förhindra konfirmeringsbias.

Om ett `--profile lean`-utsnitt blir ovanligt stort varnar `work.py` direkt – en konkret signal om att Tasken är för grovt skuren och bör delas upp före kodning.

### 4.3 Modellanpassning och automatisk komplexitetsmärkning (`low` vs `strong`)
`work.py next` beräknar deterministiskt en rekommenderad modellnivå (`tier`) ur grafen (med möjlighet till manuell `min_tier` på noden):
- **`low`** när `write_scope` är isolerat till en modul, inga delade kontrakt eller databasscheman ändras, inga externa `DEP` eller höga `RISK` berörs och automatiserade `TF` finns på plats.
- **`strong`** så snart databasschema, delade kontrakt, auth/betalning, global `IFK`, externt `DEP` eller hög `RISK` berörs – samt vid arkitekturarbete (steg 6–9) eller eskalering efter misslyckade rättningsförsök.

| Arbetsfas | Rekommenderad nivå & profil | Fokus |
|---|---|---|
| **Behov, triage & krav (Steg 1–5)** | Medel/Stark modell | Inventering av koncept eller legacy-kod (`legacy_ref`), behov, krav och Epics. |
| **Arkitektur, drift & testdesign (Steg 6–10)** | Stark modell (`context --phase arch`) + korsgranskning | Datamodell, backend/drift-checklista, alternativ för `BES`, risker och negativa `TF`. |
| **Avgränsad implementation (Steg 11, `tier: low`)** | Snabb `low`-modell (`slice --profile lean`) | Fokuserad kodning inom `write_scope` mot färdigt `verify_cmd`. |
| **Komplex/kritisk implementation (Steg 11, `tier: strong`)** | Stark modell (`slice --profile deep`) | Betalning, auth, migrering, delade kontrakt och hög risk. |
| **Verifiering & PR-review (Steg 12)** | Motsatt modellfamilj / ny session (`slice --profile review`) | Oberoende granskning mot krav + minst ett eget negativt prov. |

### 4.4 Graf- och kvalitetshygien i `work.py validate`
`validate` håller modellen frisk över tid utan manuell detaljgranskning av råfiler:
- Giltig YAML-syntax i samtliga filer i `matrix/`.
- Inga brutna ID-referenser, inga cykler i `depends_on` och inga ogiltiga länkriktningar enligt §3.3.
- Varje krav och Task har spårbar koppling uppåt till `BEH` (undantaget rena `LEV-00`/teknik-tasks som länkar till `ARK`).
- Alla `OR`-grenar i en aktiv leveransskiva har ett avgörande `BES` så att två motstridiga lösningar aldrig ligger aktiva samtidigt.
- Alla UI-berörda `US` i en aktiv leveransskiva har ett kopplat design-`BES`, och alla tillämpliga krav/höga risker har minst ett `TF`.
- Alla `read_refs` på `ready`-markerade Tasks pekar på filer som faktiskt existerar, och alla nodtexter håller sig inom teckenbudgeten.

---

## 5. Miljöneutralt arbetsflöde, agil ändring och överlämning i GitHub

### 5.1 Så kan valfri LLM läsa och fortsätta utan chatthistorik
Ingen kunskap får låsas in i ett enskilt AI-verktygs chattminne. Varje ny session – oavsett om man byter verktyg, modellfamilj eller återupptar arbetet dagen efter – startar med samma tre deterministiska steg:
1. `python tools/work.py status` för att se aktiv leveransskiva, öppna beslut/avvikelser och pågående uppgifter.
2. `python tools/work.py slice <ID> --profile <lean|deep|review>` för att ladda exakt de krav, arkitekturregler, referenser och det korta agentkontrakt (§7) som gäller uppgiften.
3. Vid fortsatt arbete på en befintlig gren (`task/T-xxx-...`): kontrollera faktisk kodstatus med `git status`, `git log --oneline origin/main..HEAD`, `git diff origin/main...HEAD` och kör `verify_cmd`.

### 5.2 Disciplinerad exekvering mot scope creep
- **En gren och PR per Task:** `task/T-014-payment-webhook` (gärna som öppen Draft PR så pågående arbete syns för alla miljöer).
- **Hård `write_scope`-disciplin:** Modellen får bara ändra filer inom Taskens `write_scope` och gör kontinuerliga delcommits vid gröna delsteg. Om en fil utanför `write_scope` behöver ändras stannar modellen och flaggar behovet istället för att tyst bygga ut uppgiften.
- **Oberoende granskning och nödstopp mot dyra loopar:** Granskning i steg 12 sker med `--profile review` (helst av en annan modellfamilj) inklusive minst ett negativt prov. Om samma testfall eller `AVV` misslyckas **2 gånger i rad** avbryts gissningsloopen, läget dokumenteras på PR:en och uppgiften eskaleras till starkare modell eller produktägaren.

### 5.3 Agil ändringshantering utan nya årsringar (`CR` + `impact`)
Krav och insikter får och ska kunna ändras under resans gång – men aldrig genom tysta specialfall direkt i koden:
1. Skapa eller uppdatera ändringen via en `CR` i `matrix/changes.yaml` som pekar ut berörda noder (`amends`).
2. Kör `python tools/work.py impact <ID>` för att se exakt vilka `ARK`, `TK`, `US`, `TF` och redan utförda `T`/`EV` som påverkas.
3. Uppdatera berörda noder (och markera påverkade `T`/`EV` för omverifiering) innan eller i samband med kodändringen. På så sätt förblir arkitektur, kravmatris och kod i synk genom hela projektets livslängd.

---

## 6. Risker och inbyggda motåtgärder

| Risk | Motåtgärd i v0.6.1 |
|---|---|
| **Årsringar och spagettikod återuppstår** | Hela målbilden (`BEH`/`FK`/`IFK`) kopplas till en sammanhängande `ARK`/`TK` i Horisont A innan funktionell produktionskod byggs, och ändringar går via `CR` + `impact`. |
| **Blinda fläckar inom backend och drift** | Obligatorisk 6-punkts Backend- & Driftchecklista i `context --phase arch` samt krav på 2–3 tydliga alternativ i klartext inför produktägarens `BES`. |
| **Hög tokenkostnad när matrisen blir stor** | Uppdelade YAML-filer med kort löptext + `refs` (inga kodblock/rapporter i matrisen) och kirurgisk utskärning via `work.py status` och `work.py slice`. |
| **Scope creep under kodning** | Låst `write_scope` per Task, maskinell kontroll med `work.py check-scope` och strikt förbud mot att importera från `spikes/`. |
| **Spårbarhetsteater (tomma testfall)** | Tautologiska `TF` ("uppfyller FK-001") underkänns; varje `TF` ska beskriva observerbart utfall och inkludera negativa fall. |
| **Konfirmeringsbias vid AI-granskning** | `--profile review` visar bara krav, `TF`, `git diff` och testutfall – aldrig utförarens egna motiveringar – och körs i ny kontext/annan modellfamilj. |
| **Dyra rättningsloopar** | Max 2 rättningsförsök på samma test eller `AVV` före stopp och eskalering. |
| **Synkdrift mellan metod och agentkontrakt** | Agentkontraktet (§7) ligger inbakat i denna fil och extraheras maskinellt av `work.py`. |

---

## 7. Operativt agentkontrakt (maskinläsbart utdrag)

*Detta avsnitt är det normativa kontraktet för alla AI-modeller och verktyg. `tools/work.py contract` och `tools/work.py slice` läser automatiskt innehållet mellan markörerna nedan så att agenter inte behöver läsa hela specifikationen.*

<!-- AGENT-CONTRACT:START -->
### AGENTKONTRAKT v0.6.1 (Gäller alla AI-verktyg och modeller)

1. **Läs alltid via `work.py`:** Starta varje ny session med `python tools/work.py status` och hämta uppgiftskontext via `python tools/work.py slice <ID> --profile <lean|deep|review>` (eller `context --phase arch` vid arkitekturarbete). Läs aldrig in hela `matrix/` i onödan.
2. **Helhet före produktionskod:** Skriv ingen produktionskod innan målbild (`BEH`/`FK`/`IFK`) och övergripande arkitektur/drift (`ARK`/`TK`/`BES`) är på plats för projektet. Använd `spikes/` för engångstester och importera **aldrig** något från `spikes/` in i produktionskod.
3. **Korta texter i matrisen:** Skriv enbart korta formuleringar (`summary`, 1–3 meningar) och `refs` i `matrix/*.yaml` – aldrig kodblock eller långa rapporter. Kör alltid `python tools/work.py validate` efter ändringar i `matrix/`.
4. **Strikt `write_scope` vid kodning:** Arbeta i en dedikerad gren (`task/T-xxx-...`) och ändra enbart filer inom Taskens `write_scope`. Utför ingen oombädd refaktorering.
   - Behöver en fil utanför `write_scope` ändras: stanna och rapportera `BLOCKERAD: SCOPE`.
   - Upptäcks ett fel i krav eller arkitektur: stanna och rapportera `BLOCKERAD: KRAV/CR` istället för att lappa runt i koden.
5. **Fortsätta på pågående gren:** Kör alltid `git status`, `git log --oneline origin/main..HEAD`, `git diff origin/main...HEAD` och `verify_cmd` först. Lita aldrig på gamla chattminnen. Gör delcommits vid gröna delsteg och skriv beslut/blockeringar till PR:en eller repot.
6. **Verifiering och nödstopp:** Kör alltid uppgiftens `verify_cmd` och `python tools/work.py check-scope <T-ID>` före överlämning. Om samma test eller `AVV` faller **2 gånger i rad**: sluta gissa, dokumentera felet och eskalera till starkare modell eller produktägaren.
<!-- AGENT-CONTRACT:END -->
