# HyperActivityDisc

Planera aktiviteter i årshjul och Gantt. Projektet bygger en fristående HTML-fil. Funktionerna varierar mellan leveransgrenarna.

- [Styrande metod v0.6.5](docs/delivery-method.md)
- [Agentinstruktioner](AGENTS.md) · [Kravmatris](matrix/) · [Leveranser](matrix/deliveries/)
- [Kravunderlag](docs/requirements-source.md) · [Datakontrakt](docs/plan-schema-v1.md)
- [LEV-01, PR #8](https://github.com/LordBearon/HyperAcitivityDisc/pull/8) · [LEV-02, PR #9](https://github.com/LordBearon/HyperAcitivityDisc/pull/9)

## Arbeta lokalt

Använd Python 3.12 och Node 22 eller senare. Kör från projektroten. Kontrollera alltid aktuell gren innan du tolkar rapporten.

```sh
python -m pip install -r tools/requirements.txt
python tools/work.py status
python tools/work.py validate
python tools/work.py next
```

Bygg appen lokalt med `npm run build` och öppna `dist/hyperactivitydisc.html`. Kör `python -m unittest discover -s tests` vid metodändring. Validera matrisändringar med `validate`. Kör `python tools/work.py report` vid leveransavstämning eller på begäran.

### Verifiering per grind (G2–G4)

- **G2 · Task:** verifiera riktade `verify_cmd` och samlat `check-scope T-014 T-015 --base main` för en sammanhängande arbets-PR (`task/T-014+T-015-funktion`). En Task är inte en PR. Återanvänd gröna CI-belägg för samma revision, bas och omfattning. Utkast körs först när PR:en är redo för granskning.
- **G3 · Story:** kör Storyns representativa flöde enligt `verify_cmd` (t.ex. `npm run build` och `python tests/offline.py --file --story <US-ID>`), eller starta manuell CI Verify med `verification_id`.
- **G4 · Leverans:** kör samlad leveransverifiering (`npm run build`, `npm test`, `python -m unittest discover -s tests` och `python tests/offline.py --file`). Filprovet kör nät av och på. HTTP provas endast vid ett konkret HTTP-relaterat krav eller en motiverad risk och redovisas då separat. Webbläsarprov kräver `python -m pip install playwright` och `python -m playwright install chromium`. Läsprov med 50 aktiviteter, användarbedömningar och mottagarprov kräver egna belägg. CI:s sammanställning och `work.py report` ersätter manuella kopior av föränderliga totalsiffror.
