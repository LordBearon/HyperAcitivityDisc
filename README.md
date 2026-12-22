# HyperActivityDisc

Planera aktiviteter i årshjul och Gantt. Projektet bygger en fristående HTML-fil. Funktionerna varierar mellan leveransgrenarna.

- [Styrande metod v0.6.4](docs/AI-driven_krav-_och_leveransstyrning_v0.6.4.md)
- [Agentinstruktioner](AGENTS.md) · [Kravmatris](matrix/) · [Leveranser](matrix/deliveries/)
- [Migrering och verifiering](docs/migrering-064.md) · [Datakontrakt](docs/plan-schema-v1.md)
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

Öppna `dist/hyperactivitydisc.html`. På leveransgrenar finns [instruktioner för webbläsarprov](docs/migrering-064.md#webbläsarprov). Kontrollera alltid aktuell gren innan du tolkar rapporten.
