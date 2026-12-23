# HyperActivityDisc

Planera aktiviteter i årshjul och Gantt. Projektet bygger en fristående HTML-fil. Funktionerna varierar mellan leveransgrenarna.

- [Styrande metod v0.6.5](docs/delivery-method.md)
- [Agentinstruktioner](AGENTS.md) · [Kravmatris](matrix/) · [Leveranser](matrix/deliveries/)
- [Kravunderlag](docs/requirements-source.md) · [Datakontrakt](docs/plan-schema-v1.md)
- [LEV-01, PR #8](https://github.com/LordBearon/HyperAcitivityDisc/pull/8) · [LEV-02, PR #9](https://github.com/LordBearon/HyperAcitivityDisc/pull/9)

## Arbeta lokalt

Använd Python 3.12 och Node 22 eller senare. Kör från projektroten.

```sh
python -m pip install -r tools/requirements.txt
python tools/work.py status
python tools/work.py validate
python tools/work.py report
python tools/work.py next
python -m unittest discover -s tests
npm run build
npm test
```

Öppna `dist/hyperactivitydisc.html`. Kontrollera alltid aktuell gren innan du tolkar rapporten.

### Webbläsarprov

På grenar med `tests/offline.py` körs `npm run build`, `python -m pip install playwright`, `python -m playwright install chromium`, `python tests/offline.py` och `python tests/offline.py --file`. Redovisa de två körningarna separat. Läsprov med 50 aktiviteter, användarbedömningar och mottagarprov kräver egna belägg. CI:s sammanställning och `work.py report` ersätter manuella kopior av föränderliga totalsiffror; för planerad Story eller leverans i CI används manuell Verify med `verification_id`.
