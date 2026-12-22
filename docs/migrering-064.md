# HyperActivityDisc · migrering till v0.6.4

[Metod](AI-driven_krav-_och_leveransstyrning_v0.6.4.md) · [Krav](../matrix/02-krav.yaml) · [Leveranser](../matrix/deliveries/) · [Beslut och beroenden](../matrix/03-arkitektur.yaml)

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
