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
python tools/work.py report
python tools/work.py next
```

Bygg appen lokalt med `npm run build` och öppna `dist/hyperactivitydisc.html`. Kör `python -m unittest discover -s tests` när metod, matris eller styrningsverktyg ändras.

### Verifiering per grind (G2–G4)

- **G2 · Task:** kör endast uppgiftens riktade `verify_cmd` samt `python tools/work.py check-scope <T-ID>`, inte hela produktens testsvit.
- **G3 · Story:** kör Storyns representativa flöde enligt `verify_cmd` (t.ex. `npm run build` och `python tests/offline.py --file --story <US-ID>`), eller starta manuell CI Verify med `verification_id`.
- **G4 · Leverans:** kör samlad leveransverifiering (`npm run build`, `npm test`, `python tests/offline.py` och `python tests/offline.py --file`) och redovisa HTTP- respektive `file://`-körningen separat. Webbläsarprov kräver `python -m pip install playwright` och `python -m playwright install chromium`. Läsprov med 50 aktiviteter, användarbedömningar och mottagarprov kräver egna belägg. CI:s sammanställning och `work.py report` ersätter manuella kopior av föränderliga totalsiffror.
