# AGENTS.md — HyperActivityDisc

Detta repository styrs enligt metodspecifikation v0.6.3 (`docs/AI-driven_krav-_och_leveransstyrning_v0.6.3.md`).

Starta varje ny session med:
1. `python tools/work.py status` — se aktuellt läge, öppna beslut och körbara uppgifter.
2. `python tools/work.py slice <ID> --profile <lean|deep|review>` (inkluderar agentkontraktet §7 i Block 1) — kör `python tools/work.py contract` endast om sessionen inte använder `slice`.

All övrig kontextinläsning, konsekvensanalys och validering sker via `tools/work.py`.
