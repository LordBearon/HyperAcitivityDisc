# HyperActivityDisc · migrering till v0.6.4

[Metod](AI-driven_krav-_och_leveransstyrning_v0.6.5.md) · [Krav](../matrix/02-krav.yaml) · [Leveranser](../matrix/deliveries/) · [Beslut och beroenden](../matrix/03-arkitektur.yaml)

## Återstart

Kör `python tools/work.py status`, `python tools/work.py validate`, `python tools/work.py report` och `python tools/work.py plan`. Rapporten följer utcheckad gren. Granska PR #8 mot main och PR #9 mot delivery/lev-01. Uppdatera jämförelsebasen när en föregående gren införlivats.

| Ändring | Vad som återstår |
|---|---|
| LEV-00 omfattar T-001. T-002 och T-003 har flyttats med tidigare EV till LEV-01. | Komplettera oberoende granskning och koppling till produktprov. |
| Implementerade uppgifter som väntar på slutgranskning står i `in_review`. | Registrera endast faktiskt styrkta utfall. Delprov i EV-015 på leveransgrenarna avser AVV-001–004. |
| T-019–025 är planeringsförslag för samtliga sju återstående Stories. | Pröva ordning och avgränsningar i baslinjen. DEP-004–007 kräver beslut för berörda funktioner. |
| V28 anger roller först och frivilliga personnamn. V29 avser senaste Statusljus. | Precisera återställning enligt DEP-006 och ange verifierad referensversion före nästa designändring. |
| TF-087 kombinerar samtidighet och aktörsspår. | På LEV-02 ska AVV-005 omprovas visuellt. Kontrollera numrering, fokus, täta intervall och frånvaro av falska kopplingar. |

Baslinjen väntar på produktägaren. Efter genomgång av hela matrisen dokumenteras faktiskt beslut i `baseline_ref` och `baseline` sätts till `approved`. Välj sedan byggmandat. Ingen ändring av status i denna migrering utgör produktacceptans.

## Webbläsarprov

På grenar med `tests/offline.py` körs `npm run build`, `python -m pip install playwright`, `python -m playwright install chromium`, `python tests/offline.py` och `python tests/offline.py --file`. Redovisa de två körningarna separat. Läsprov med 50 aktiviteter, användarbedömningar och mottagarprov kräver egna belägg. CI:s sammanställning och `work.py report` ersätter manuella kopior av föränderliga totalsiffror.


## Förenkling av metodmotorn (separat från LEV-01/02)

Mål: färre ställen att ändra, mindre kontext och samma styrningsskydd. Bas: `712e3ee` (main), `3c8a6a1` (LEV-01), `5037db9` (LEV-02). Ingen ny metodfunktion, kravpost eller produktacceptans.

| Ordning | Åtgärd | Grind |
|---|---|---|
| 1 | Isolera den befintliga Pythonmotorns ansvar i `tools/work_engine/`, behåll `tools/work.py` som CLI och kompatibilitetsyta. | Samma matrix och produktträd; samma status/plan/next/slice/impact/scope/validate/report för samma indata. |
| 2 | En källa för arkitekturchecklistan (§2.1); projektprofil avgränsar webb/offline utan att ta bort skydd. | Kontext ska återge aktuell metodtext och avvisa saknad checklista. |
| 3 | Ta bort helgrafskanning per Story i G0 och per Task i rapporten; iterativ cykelkontroll. | Grönt före/efter-prov, cykler ska fortfarande avvisas, mät 100/1 000/10 000 noder. |
| 4 | Mät exakta tokens per Block 1 respektive Block 2 med befintliga `measure`. | Jämför samma task/profil; ändra inte krav eller prov för att nå en budget. |
| 5 | När kandidaten granskats: pröva samma versionslåsta motor på ett andra projekts matris (t.ex. HTM). Först därefter flytta generiska moduler till en gemensam distributionskälla (DevToolbox/DevCore); varje produktrepo ska kunna köra låst version lokalt utan nät. | Oförändrade grindar, reproducerbar installation, ingen ny kopia av metoden per projekt. |
| 6 | Bedöm faktisk administration per godkänd ändring (antal informationsägare, tokenutdrag, omtag, granskningstid) efter pilot. | Behåll spårbarhetskedjan; föreslå endast avsteg som visar samma skydd. |

**Avgränsning:** språk i nya Pythonmoduler är engelska; svenska användartexter kvarstår. Befintliga produktkataloger är låsta i Tasks och skall inte massdöpas under pågående PR #8–9. Repo-namnet är felstavat men byte är ett separat beslut eftersom öppna PR:er, länkar och lokala kloner påverkas. v0.6.3 är en hänvisning på 175 byte, inte en andra normativ metod. Native-referensen är villkorad; profilen hindrar oavsiktlig inläsning. Ingen extern motor eller repoändring krävs ännu.

**Mätning:** syntetisk in-memory-graf med 8 gemensamma basnoder, oberoende Story/Task/TF-grupper inom en leverans samt utfyllnad med BEH till angivet antal. Samma Python 3.12 och samma graf före/efter. Enstaka mätning, ej YAML-inläsning eller produkttest.

| Objekt | Validate före | Validate efter | Resultat |
|---:|---:|---:|---|
| 100 | 0,0007 s | 0,0004 s | 0 fel båda |
| 1 000 | 0,0381 s | 0,0032 s | 0 fel båda |
| 10 000 | 3,9623 s | 0,0529 s | 0 fel båda |

På LEV-02, `--base HEAD` (ingen diff), mätte `o200k_base`: T-016 lean 3 242 tokens totalt, varav Block 2 1 996; T-025 lean 3 981 totalt, varav Block 2 2 735 > 2 500. T-025 deep 6 632 totalt, varav Block 2 5 386. Den senare Tasken bör delas innan den blir körbar (separera diagram från redigerbar tabell och kombinationsprov, behåll samtliga AC/TF). Ingen nedskärning av obligatoriskt underlag i denna ändring. Faktisk total modellförbrukning och review-diffens kostnad är inte mätta.

**Förvaltning:** `work.py` är enda CLI; `schema` äger status och länkriktning, `graph` inläsning och traversering, `dependencies` blockerare, `gates` G0–G5, `validation` kontrollordning, `context` utsnitt och mätning, `planning` körbarhet, `scope` git- och importkontroller, `reporting` läsvyer, `cli` kommandon. Metodtexten är normativ och checklistan hämtas därifrån. En framtida metodändring ska först ändra sin ägare, sedan berörda prov. Inga nya projektspecifika styrningslager.

## v0.6.5 · Leveransdriven verifiering
Rättelserna på PR #10 och #11 är basen för denna revision. G2 kräver direkt granskad Task-evidens; G3 ett representativt sammanhängande Story-prov; G4 behåller alla planerade testfall och produktägarens acceptans. Testreferenser bevarar spårbarhet utan att bli fullständiga provpaket per Task. Riktade `verify_cmd` används på respektive T/US/LEV. CI kör inte längre samma fullsvit vid både push och PR. Under en draft-PR kontrolleras bara berörda metod-/matris-/testdelar. Använd manuell Verify med `verification_id` för planerad Story eller LEV. Ingen status eller historisk evidens ändras genom denna metodrevision.
