"""Delivery and evidence gates G0–G5."""
from __future__ import annotations

import re


from .dependencies import active_deliveries, inherited_blockers
from .graph import incoming, is_bootstrap_delivery, is_done, is_rejected, linked, portfolio


def representative_tf(g, oid):
    story = g.nodes[oid]
    fid = story.get('representative_tf')
    if not isinstance(fid, str):
        return None
    case = g.nodes.get(fid, {})
    if (case.get('type') == 'TF' and case.get('delivery') == story.get('delivery')
            and fid in incoming(g,oid,'validates')):
        return fid
    return None


def baseline_gaps(g):
    gaps = []
    required = ('BEH', 'FK', 'IFK', 'EP', 'TF', 'US', 'T')
    if g.config.get('project_profile', 'full') != 'light':
        required += ('ARK', 'TK', 'RISK')
    for kind in required:
        if not portfolio(g, kind):
            gaps.append('saknar ' + kind)
    # Approved snapshot fixes requirements once, not separately for each Task.
    if g.config.get('baseline') == 'approved':
        if not str(g.config.get('baseline_ref') or '').strip():
            gaps.append('godkänd baslinje saknar beslutsreferens')
        unapproved = [nid for kind in ('BEH','FK','IFK','TK') for nid in portfolio(g, kind)
                      if g.nodes[nid].get('status') != 'approved']
        if unapproved:
            gaps.append('baslinje och kravstatus motsäger varandra: ' + ', '.join(unapproved))
    if g.config.get('project_profile', 'full') not in ('light', 'full'):
        gaps.append('okänd project_profile (light eller full)')
    # Filter already-linked nodes by delivery instead of rescanning the entire
    # portfolio for every story. No persistent cache of mutable node status.
    for uid in portfolio(g, 'US'):
        us = g.nodes[uid]
        lid = us.get('delivery')
        tasks = {t for t in incoming(g, uid, 'implements')
                 if g.nodes.get(t,{}).get('type') == 'T' and (lid is None or g.nodes[t].get('delivery') == lid)}
        cases = {f for f in incoming(g, uid, 'validates')
                 if g.nodes.get(f,{}).get('type') == 'TF' and (lid is None or g.nodes[f].get('delivery') == lid)}
        refs = {f for t in tasks for f in linked(g, t, 'test_refs')}
        if not (lid and us.get('ac') and us.get('belongs_to') and tasks and cases & refs):
            gaps.append(uid + ' saknar komplett EP/AC/T/TF-kedja')
        if not representative_tf(g, uid):
            gaps.append(uid + ' saknar giltigt representativt prov (representative_tf)')
    for tid in portfolio(g, 'T'):
        task = g.nodes[tid]
        if not all(task.get(x) for x in ('implements','write_scope','read_refs','verify_cmd')):
            gaps.append(tid + ' saknar genomförandeplan')
        if not is_bootstrap_delivery(g.nodes.get(task.get('delivery'))) and not linked(g, tid, 'test_refs'):
            gaps.append(tid + ' saknar testfall')
    return gaps


def review_reference_valid(g, ev):
    """Check a concrete reference's shape, not the truth of an external result."""
    ref = str(ev.get('review_ref') or '')
    if re.search(r"(?:\bPR\s*[#-]?\s*\d+\b|/pull/\d+\b|\bCI(?:\s+run)?\s+\d+\b)", ref, re.I):
        return True
    if ref.startswith('review:'):
        path = (g.root / ref.removeprefix('review:').strip().split('#',1)[0]).resolve()
        return path.is_relative_to(g.root.resolve()) and path.is_file()
    return False


def valid_revision(ev):
    return bool(re.fullmatch(r"[0-9a-f]{7,40}", str(ev.get('revision') or ''), re.I))


def has_reviewed_pass(g, oid):
    delivery = g.nodes[oid].get('delivery')
    return any(g.nodes[e]['status']=='verified' and valid_revision(g.nodes[e])
               and g.nodes[e].get('result')=='pass' and review_reference_valid(g, g.nodes[e])
               and g.nodes[e].get('delivery')==delivery for e in incoming(g,oid,'evidences'))


def gates(g):
    errors = []
    active = active_deliveries(g)
    if len(active) > 1:
        errors.append('G1: flera aktiva byggmandat')
    products = [k for k in portfolio(g,'LEV') if not is_bootstrap_delivery(g.nodes[k])]
    if any(g.nodes[k]['status'] != 'draft' for k in products) or g.config.get('baseline') == 'approved':
        errors.extend('G0: ' + x for x in baseline_gaps(g))
    for k in portfolio(g,'LEV'):
        lev = g.nodes[k]
        phase = lev['status']
        tasks, stories, cases = [portfolio(g, t, k) for t in ('T','US','TF')]
        boot = is_bootstrap_delivery(lev)
        if boot and (k != 'LEV-00' or stories or any(g.nodes[t].get('kind') != 'scaffold' for t in tasks)):
            errors.append(k + ' G0: otillåtet bootstrap-undantag')
        if not boot and phase == 'active' and (g.config.get('baseline') != 'approved' or not g.config.get('baseline_ref')):
            errors.append(k + ' G1: aktiv leverans saknar godkänd baslinje')
        if phase != 'draft' and (not tasks or (not boot and not (stories and cases))):
            errors.append(k + ' G1: ofullständig leverans')
        if phase in ('awaiting_acceptance','accepted','done'):
            pending = [i for i in tasks+stories+cases if not is_done(g.nodes[i]) or inherited_blockers(g,i)]
            if pending:
                errors.append(k + ' G4: kvarstår ' + ', '.join(pending))
            if phase != 'done':
                affected = {a for target in stories+cases for a in incoming(g,target,'affects')
                            if g.nodes[a]['type']=='AVV' and g.nodes[a]['status']=='open'}
                if affected:
                    errors.append(k+' G4: berörd avvikelse '+', '.join(sorted(affected)))
        if not boot and phase in ('accepted','done'):
            if not any(g.nodes[i]['status']=='approved' and g.nodes[i].get('decision_ref')
                       for i in incoming(g,k,'accepts')):
                errors.append(k + ' G4: saknar produktägarens ACC med beslutsreferens')
            if phase == 'done' and not lev.get('release_ref'):
                errors.append(k + ' G5: saknar release_ref')
    for tid in portfolio(g,'T'):
        t = g.nodes[tid]
        if not is_bootstrap_delivery(g.nodes.get(t.get('delivery'))):
            if t['status'] in ('ready','in_progress') and t.get('delivery') in active:
                if g.config.get('baseline') != 'approved' or not g.config.get('baseline_ref'):
                    errors.append(tid+' G1: baslinjen väntar på beslut')
            for f in linked(g,tid,'test_refs'):
                if is_rejected(g.nodes.get(f)) or g.nodes.get(f,{}).get('delivery') != t.get('delivery'):
                    errors.append(tid+' G1: fel testomfattning '+f)
    for oid in portfolio(g,'T') + portfolio(g,'TF') + portfolio(g,'US'):
        n = g.nodes[oid]
        if n['type'] in ('US','TF','T') and g.nodes.get(n.get('delivery'),{}).get('type') != 'LEV':
            errors.append(oid + ' G0: saknar giltig leverans')
        if n['status'] != 'done':
            continue
        if inherited_blockers(g,oid):
            errors.append(oid+' G2: blockerad')
        if n['type']=='US':
            tasks = {t for t in incoming(g,oid,'implements') if g.nodes.get(t,{}).get('type') == 'T'}
            fid = representative_tf(g,oid)
            if (not tasks or not all(is_done(g.nodes[t]) for t in tasks)
                    or not fid or not is_done(g.nodes[fid]) or not has_reviewed_pass(g,fid)):
                errors.append(oid+' G3: saknar avslutade Tasks eller verifierat prov')
        elif not has_reviewed_pass(g,oid):
            errors.append(oid+' G2: saknar godkänd EV med revision och granskning')
    for eid in portfolio(g,'EV'):
        ev = g.nodes[eid]
        # YAML treats an unquoted space followed by # as a comment.
        for field in ("summary", "review_ref"):
            if re.search(r"\bPR\s*$", str(ev.get(field, ""))):
                errors.append(f"{eid} G2: avklippt {field}. Citera hela värdet med PR-nummer.")
        if ev['status']=='verified' and not (linked(g,eid,'evidences') and valid_revision(ev)
                                              and ev.get('result') in ('partial','pass','fail')):
            errors.append(eid+' G2: ofullständig evidens eller ogiltig Git-revision')
        if ev['status']=='verified' and ev.get('result')=='pass' and not review_reference_valid(g, ev):
            errors.append(eid+' G2: saknar konkret PR-, CI- eller granskningsreferens')
    for aid in portfolio(g,'AVV'):
        if g.nodes[aid]['status']=='closed':
            fixes = incoming(g,aid,'resolves')
            if not any(g.nodes[e]['status']=='verified' and valid_revision(g.nodes[e])
                       and g.nodes[e].get('result') in ('partial','pass')
                       and linked(g,e,'evidences') & fixes
                       and {f for f in linked(g,aid,'blocks') if g.nodes.get(f,{}).get('type')=='TF' and not is_rejected(g.nodes.get(f))} <= linked(g,e,'evidences')
                       for e in incoming(g,aid,'retests')):
                errors.append(aid+' G2: saknar rättning och länkat omprov')
    return errors
