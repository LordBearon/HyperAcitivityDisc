# AGENTS.md — HyperActivityDisc

Detta repository styrs enligt metodspecifikation v0.6.5 ([metod](docs/delivery-method.md)).

Starta varje ny session med:
1. `python tools/work.py status` — se aktuellt läge, öppna beslut och körbara uppgifter.
2. `python tools/work.py slice <ID> --profile <lean|deep|review>` (inkluderar agentkontraktet §7 i Block 1) — kör `python tools/work.py contract` endast om sessionen inte använder `slice`.

All övrig kontextinläsning, konsekvensanalys och validering sker via `tools/work.py` (kräver `PyYAML` från `tools/requirements.txt`; använd `pip install -r tools/requirements.txt` eller systemets Python om `python` saknar `yaml`).

## Projektprofil

`light`: samma graf och grindar, TK/ARK/RISK endast när behovet motiverar dem. Läs kompletterande referenser selektivt.

Fristående offline-HTML (JavaScript/CSS), Node för bygge och Python för styrning. Ingen React Native/Expo, backend, databas eller driftsättning ingår. Arkitekturchecklistan används, men icke relevanta punkter markeras som ej tillämpliga med skäl. Läs inte native-referenser för webbuppgifter. Behåll befintliga sökvägar i matrisen och använd engelska namn för nya teknikmoduler. Namnge filer efter funktion och ansvar, inte efter Task-ID, rättelse, pilotomgång eller tillfällig metodversion; undantag gäller stabila leverans-ID:n och verkliga versionsbundna kontrakt.

## Kompletterande stöd vid kodutveckling (DevToolbox)

Följande lokalt incheckade stöd från DevToolbox ([ursprung och avgränsning](references/README.md)) används enbart som tekniskt och visuellt stöd i kodarbetet och **ersätter aldrig** `matrix/`, `tools/work.py` eller metodspecifikation v0.6.5:

- **Kodstruktur och konsolidering:** [references/code-architecture.md](references/code-architecture.md) — separera rena domänregler (datum, beroenden, validering) från UI, gör klocka/slump explicit för deterministiska tester och undvik duplicerade regler.
- **Körning och offline-verifiering:** [references/execution-and-verification.md](references/execution-and-verification.md) — felhantering per orsak, samlade kontroller före push samt strikt åtskillnad mellan HTTP-test och faktisk `file://` offline-körning.
- **UI, tema och interaktion:** [.agents/skills/design-skill/SKILL.md](.agents/skills/design-skill/SKILL.md) (inkl. `references/ux-principles.md`) — för årshjul, Gantt, direktmanipulering, mörkt/ljust tema och färg-/typsnittsbank (`ui: true`).
- **Oberoende granskning:** [.agents/skills/independent-review/SKILL.md](.agents/skills/independent-review/SKILL.md) — komplement till `python tools/work.py slice <ID> --profile review` för att fånga försvagade tester, scope-glidning och overifierade PASS-påståenden.


## Styrning

Kör `python tools/work.py report` vid leveransavstämning eller på begäran. Följ G0–G5. Ny produktkod kräver komplett plan och aktivt mandat. För granskning av staplade grenar används PR:ens verkliga bas. Granska ändrade filer en gång. Återanvänd riktad grön CI för samma revision, bas och omfattning. Komplettera vid luckor eller konkret risk. Kör ett representativt flöde per Story och samlad regression vid leverans. Kontrollera delade moduler, relevanta kombinationsfall och öppna avvikelser. Samla närliggande Tasks i en arbets-PR (`task/T-014+T-015-funktion`, i beroendeordning), kör check-scope för alla valda ID och registrera EV/status samlat i separat matrissteg. Behåll direkt evidens per Task. Följ status/next även när kodkön är tom. Registrera aldrig godkännande åt produktägaren.
