"""Locked node and relation contracts."""
from __future__ import annotations




VALID_NODE_TYPES = {
    "BEH", "FK", "IFK", "US", "EP", "TK", "ARK", "DEP", "RISK",
    "TF", "T", "EV", "ACC", "LEV", "BES", "CR", "AVV",
}


RELATION_SCHEMA: dict[str, tuple[set[str], set[str]]] = {
    "derives": ({"FK", "IFK", "US"}, {"BEH", "FK", "IFK"}),
    "belongs_to": ({"US"}, {"EP"}),
    "satisfies": ({"TK", "ARK"}, {"FK", "IFK", "US"}),
    "decides": ({"BES"}, {"ARK", "TK", "EP", "US", "FK"}),
    "depends_on": ({"EP", "US", "TK", "T"}, {"EP", "US", "TK", "T", "DEP", "ARK"}),
    "affects": ({"RISK", "AVV"}, {"BEH", "FK", "IFK", "US", "TK", "ARK", "DEP", "TF"}),
    "mitigates": ({"TK", "ARK", "TF"}, {"RISK"}),
    "verifies": ({"TF"}, {"FK", "IFK", "TK", "RISK"}),
    "validates": ({"TF"}, {"BEH", "US"}),
    "implements": ({"T"}, {"US", "TK", "FK", "IFK", "ARK"}),
    "evidences": ({"EV"}, {"TF", "T"}),
    "accepts": ({"ACC"}, {"LEV", "EP", "US"}),
    "amends": ({"CR"}, {"BEH", "FK", "IFK", "US", "TK", "ARK", "BES", "TF"}),
    "resolves": ({"T"}, {"AVV"}),
    "retests": ({"EV"}, {"AVV"}),
    "test_refs": ({"T"}, {"TF"}),
    "blocks": ({"AVV"}, {"T", "TF", "US", "EP"}),
}


ALLOWED_STATUSES: dict[str, set[str]] = {
    "LEV": {"draft", "ready", "active", "in_review", "awaiting_acceptance", "accepted", "blocked", "done"},
    "BEH": {"draft", "approved", "rejected"},
    "FK": {"draft", "approved", "rejected"},
    "IFK": {"draft", "approved", "rejected"},
    "ARK": {"draft", "approved", "rejected"},
    "TK": {"draft", "approved", "rejected"},
    "BES": {"draft", "approved", "rejected"},
    "EP": {"draft", "ready", "in_progress", "done", "rejected"},
    "US": {"draft", "ready", "in_progress", "done", "rejected"},
    "TF": {"draft", "ready", "in_progress", "done", "rejected"},
    "T": {"draft", "ready", "implemented", "in_review", "in_progress", "done", "blocked", "rejected"},
    "DEP": {"open", "verified", "rejected"},
    "RISK": {"open", "mitigated", "accepted", "closed"},
    "AVV": {"open", "closed"},
    "CR": {"open", "closed"},
    "EV": {"draft", "verified", "rejected"},
    "ACC": {"draft", "approved", "rejected"},
}


DONE_STATUSES = {"done", "approved", "verified", "mitigated", "accepted", "closed"}


ACTIVE_DELIVERY_STATUSES = {"active"}


READY_TASK_STATUSES = {"ready"}


OPEN_AVV_STATUSES = {"open"}
