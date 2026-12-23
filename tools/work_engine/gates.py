"""Delivery and evidence gates G0–G5."""
from __future__ import annotations


from .dependencies import active_deliveries, inherited_blockers
from .graph import incoming, is_bootstrap_delivery, is_done, is_rejected, linked, portfolio


def baseline_gaps(g):
    gaps = []
    for kind in ('BEH', 'FK', 'IFK', 'ARK', 'TK', 'EP', 'RISK', 'TF', 'US', 'T'):
        if not portfolio(g, kind):
            gaps.append('saknar ' + kind)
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
    for tid in portfolio(g, 'T'):
        task = g.nodes[tid]
        if not all(task.get(x) for x in ('implements','write_scope','read_refs','verify_cmd')):
            gaps.append(tid + ' saknar genomförandeplan')
        if not is_bootstrap_delivery(g.nodes.get(task.get('delivery'))) and not linked(g, tid, 'test_refs'):
            gaps.append(tid + ' saknar testfall')
    return gaps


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
        if n['type']=='T':
            for fid in linked(g,oid,'test_refs'):
                if not any(g.nodes[e].get('result')=='pass' and g.nodes[e].get('status')=='verified'
                           and g.nodes[e].get('revision') and g.nodes[e].get('review_ref')
                           and g.nodes[e].get('delivery') == n.get('delivery')
                           for e in incoming(g,fid,'evidences')):
                    errors.append(oid+' G2: saknar verifierat utfall för '+fid)
        if n['type']=='US':
            tasks = {t for t in incoming(g,oid,'implements') if g.nodes.get(t,{}).get('type') == 'T'}
            cases = incoming(g,oid,'validates')
            if not tasks or not cases or not all(is_done(g.nodes[i]) for i in tasks|cases):
                errors.append(oid+' G3: saknar avslutade Tasks eller prov')
        else:
            evidence = [g.nodes[e] for e in incoming(g,oid,'evidences')]
            if not any(e['status']=='verified' and e.get('revision') and e.get('result')=='pass'
                       and e.get('review_ref') and e.get('delivery')==n.get('delivery') for e in evidence):
                errors.append(oid+' G2: saknar godkänd EV med revision och granskning')
    for eid in portfolio(g,'EV'):
        ev = g.nodes[eid]
        if ev['status']=='verified' and not (linked(g,eid,'evidences') and ev.get('revision')
                                              and ev.get('result') in ('partial','pass','fail')):
            errors.append(eid+' G2: ofullständig evidens')
    for aid in portfolio(g,'AVV'):
        if g.nodes[aid]['status']=='closed':
            fixes = incoming(g,aid,'resolves')
            if not any(g.nodes[e]['status']=='verified' and g.nodes[e].get('revision')
                       and g.nodes[e].get('result') in ('partial','pass')
                       and linked(g,e,'evidences') & fixes
                       and {f for f in linked(g,aid,'blocks') if g.nodes.get(f,{}).get('type')=='TF' and not is_rejected(g.nodes.get(f))} <= linked(g,e,'evidences')
                       for e in incoming(g,aid,'retests')):
                errors.append(aid+' G2: saknar rättning och länkat omprov')
    return errors
