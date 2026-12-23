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
python tools/work.py status  # eller next
python tools/work.py slice T-014+T-015 --profile lean  # välj aktuella ID
```

Bygg appen lokalt med `npm run build` och öppna `dist/hyperactivitydisc.html`. Kör `python -m unittest discover -s tests` vid metodändring. Validera matrisändringar med `validate`. Kör `python tools/work.py report` vid leveransavstämning eller på begäran.

### Verifiering per grind (G2–G4)

- **G2 · Task:** verifiera riktade `verify_cmd` och samlat `check-scope T-014 T-015 --base main` för en sammanhängande arbets-PR (`task/T-014+T-015-funktion`). En Task är inte en PR; en samlad mandat-/evidensintegration för gruppen, inga PR:er per intern övergång. Återanvänd gröna CI-belägg för samma revision, bas och omfattning. Utkast körs först när PR:en är redo för granskning.
- **G3 · Story:** kör Storyns representativa flöde enligt `verify_cmd` (t.ex. `npm run build` och `python tests/offline.py --file --story <US-ID>`), eller starta manuell CI Verify med `verification_id`.
- **G4 · Leverans:** kör samlad leveransverifiering (`npm run build`, `npm test`, `python -m unittest discover -s tests` och `python tests/offline.py --file`). Filprovet kör nät av och på. HTTP provas endast vid ett konkret HTTP-relaterat krav eller en motiverad risk och redovisas då separat. Webbläsarprov kräver `python -m pip install playwright` och `python -m playwright install chromium`. Samla de mänskliga proven i samma leveransgranskning, med separat utfall per TF: (1) tät plan 5/10 spår, två läsare, hjul/Gantt/SVG (TF-028/083/084, VAL-002/008); (2) planerare och kollega: datum, motvänd riktning, delaktivitet, återuppta/redigera (TF-073/074/075, VAL-001/003/004/005/007); (3) mötesledare och faktisk PowerPoint-mottagare: sex exportunderlag, Q2 samband, förstoring/redigerbar tabell (TF-076/047/048/049/052/060/067/068/077, VAL-006). Använd samma testdata och ange PASS/FAIL/NOT RUN per TF; för VAL använd respektive mål/mätmetod. CI:s sammanställning och `work.py report` ersätter manuella kopior av föränderliga totalsiffror.
