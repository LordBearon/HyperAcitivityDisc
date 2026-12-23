#!/usr/bin/env python3
"""Stable CLI and compatibility imports for the requirements engine."""
import sys
from work_engine.schema import (
    VALID_NODE_TYPES,
    RELATION_SCHEMA,
    ALLOWED_STATUSES,
    DONE_STATUSES,
    ACTIVE_DELIVERY_STATUSES,
    READY_TASK_STATUSES,
    OPEN_AVV_STATUSES,
)
from work_engine.graph import (
    Edge,
    MatrixGraph,
    _parse_relation_items,
    load_graph,
    is_done,
    is_rejected,
    is_bootstrap_delivery,
    linked,
    incoming,
    portfolio,
    _collect_ancestors,
)
from work_engine.dependencies import (
    active_task_branches,
    task_branch_ids,
    task_group_errors,
    active_blockers,
    active_deliveries,
    inherited_blockers,
    compute_task_tier,
    SENSITIVE_SCOPE_KEYWORDS,
)
from work_engine.scope import (
    SPIKE_IMPORT_PATTERNS,
    glob_matches,
    cmd_check_scope,
    module_users,
)
from work_engine.context import (
    CONTRACT_START,
    CONTRACT_END,
    extract_architecture_checklist,
    extract_contract,
    estimate_tokens,
    cmd_contract,
    cmd_context,
    _build_block1,
    _format_node_brief,
    cmd_slice,
    cmd_measure,
)
from work_engine.planning import runnable_tasks, cmd_plan, cmd_next
from work_engine.reporting import cmd_status, cmd_report, cmd_impact
from work_engine.gates import baseline_gaps, gates
from work_engine.validation import cmd_validate
from work_engine.cli import build_parser, main


if __name__ == "__main__":
    sys.exit(main())
