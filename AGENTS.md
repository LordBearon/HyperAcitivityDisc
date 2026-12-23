# AGENTS.md — HyperActivityDisc

Normativt arbetssätt: [§7 i delivery-method.md](docs/delivery-method.md), levererat av `python tools/work.py slice <ID> --profile lean|review|deep`. Orientera med `status` eller `next` om uppgift saknas. Läs kontraktet separat endast utan slice.

Projektprofil `light`: fristående offline-HTML (JS/CSS), Node för bygge, Python/PyYAML för styrning. Ingen native-app, backend, databas eller driftsättning. Engelska teknikfilnamn efter ansvar, inte Task-ID. Arkitekturchecklista via `context --phase arch` vid arkitekturarbete.

Valfritt tekniskt stöd vid konkret risk: [kodarkitektur](references/code-architecture.md), [körmiljö](references/execution-and-verification.md), [UI](.agents/skills/design-skill/SKILL.md), [granskningsrisker](.agents/skills/independent-review/SKILL.md). Inget av dessa ersätter §7 eller kräver en extra granskningsrunda.
