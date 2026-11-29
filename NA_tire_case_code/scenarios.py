import sys, json, time, copy
import numpy as np
sys.path.insert(0, '/home/claude/case')
import build_case as bc
from model import build as build_model, solve


def comps(P, m, x):
    """Cost components, KPIs and decisions of a solution."""
    V = m['V'].blocks; ML, DL, CL, RL = P['ML'], P['DL'], P['CL'], P['RL']
    y = {k: np.round(x[V[k]]).astype(int) for k in ['yM', 'yD', 'yC', 'yR']}
    f = dict(M=P['fm'], D=P['fd'], C=P['fc'], R=P['fr']); L = dict(M=ML, D=DL, C=CL, R=RL)
    ZOF = sum((f[t][L[t]:] * y['y' + t][L[t]:]).sum() for t in 'MDCR')
    ZCF = sum((f[t][:L[t]] * (1 - y['y' + t][:L[t]])).sum() for t in 'MDCR')
    ZCE = sum((P[k] * x[V[h]]).sum() for k, h in [('fumg', 'hM'), ('fudg', 'hD'), ('fucg', 'hC'), ('furg', 'hR')])
    ZTS = (P['ftm'][None, :] * x[V['thM']]).sum() + (P['fnr'][None, :] * x[V['thR']]).sum()
    xS, xM, xD, eps, xK, xC, xR, xO = (x[V[k]] for k in ['xS', 'xM', 'xD', 'eps', 'xK', 'xC', 'xR', 'xO'])
    purch = (P['ps'][:, None] * xS).sum()
    ZVC = purch + (P['vm'][None, :] * xS).sum() + (P['vbarm'][None, None, :] * xR).sum() + (P['vd'][:, None] * xD).sum() \
        + (P['vc'][None, :] * xK).sum() + (P['vr'][:, None, None] * (xR.sum(axis=2, keepdims=True) * 0 + xR)).sum() \
        + (P['vr'][:, None, None] * xO).sum() - (P['pro'][:, None, None] * xO).sum()
    rev = (P['pro'][:, None, None] * xO).sum()
    ZSC = P_beta(m) * eps.sum()
    ZTC = sum((P['dis_' + a] * P['tr_' + a] * (xx if xx.ndim == 2 else xx.sum(axis=ax))).sum()
              for a, xx, ax in [('sm', xS, None), ('md', xM, 1), ('dk', xD, None), ('kc', xK, None), ('cr', xC, None),
                                ('rm', xR, 1), ('ro', xO, 1)])
    E_tech = (P['gtm'][None, :, None] * xM).sum() + (P['gnr'][None, :, None] * xR).sum() + (P['gnr'][None, :, None] * xO).sum()
    E = m['e'] @ x; J = m['j'] @ x
    JF = sum((P['fj' + t.lower()] * y['y' + t]).sum() for t in 'MDCR')
    served = P['q_k'].sum() - eps.sum()
    tech_m = np.argmax(x[V['thM']], axis=1); tech_r = np.argmax(x[V['thR']], axis=1)
    cfg = {t: np.argmax(x[V['h' + t]], axis=1).tolist() for t in 'MDCR'}
    country_q = {}; country_served = {}
    for i, k in enumerate(bc.MARKETS):
        country_q[k[3]] = country_q.get(k[3], 0) + P['q_k'][i]
        country_served[k[3]] = country_served.get(k[3], 0) + P['q_k'][i] - eps[i]
    return dict(Z=float(m['c'] @ x + m['const']), ZOF=ZOF, ZCF=ZCF, ZCE=ZCE, ZTS=ZTS, ZVC=ZVC, ZSC=ZSC, ZTC=ZTC,
                purchase=purch, revenue=rev,
                E=E, E_tech=E_tech, E_transport=E - E_tech, J=J, J_fixed=JF, J_var=J - JF,
                served=served, unmet=eps.sum(), served_pct=100 * served / P['q_k'].sum(),
                served_pct_country={c: 100 * country_served[c] / country_q[c] for c in country_q},
                raw=xS.sum(), recycled_in=xR.sum(), secondary=xO.sum(), collected=xK.sum(), to_recycling=xC.sum(),
                prod=xM.sum(), recycled_share=100 * xR.sum() / max(xM.sum(), 1e-9),
                y={k: v.tolist() for k, v in y.items()}, tech_m=tech_m.tolist(), tech_r=tech_r.tolist(), cfg=cfg,
                mfg_out=xM.sum(axis=(1, 2)).tolist(), dc_out=xD.sum(axis=1).tolist(), col_in=xK.sum(axis=0).tolist(),
                rec_in=xC.sum(axis=0).tolist(), eps=eps.tolist(),
                flow_md=xM.sum(axis=1).tolist(), flow_dk=xD.tolist(), flow_kc=xK.tolist(), flow_cr=xC.tolist(),
                flow_rm=xR.sum(axis=1).tolist(), flow_ro=xO.sum(axis=1).tolist(), flow_sm=xS.tolist())


_beta = {}
def P_beta(m):
    return m['beta']


def status_quo_fix(P, m):
    V = m['V'].blocks; lb, ub = m['lb'], m['ub']
    for y, L in [('yM', P['ML']), ('yD', P['DL']), ('yC', P['CL']), ('yR', P['RL'])]:
        lb[V[y][:L]] = 1; ub[V[y][L:]] = 0
    for h in ['hM', 'hD', 'hC', 'hR']:
        lb[V[h][:, 0]] = 1; ub[V[h][:, 1:]] = 0
    ub[V['thM'][:, 1:]] = 0; ub[V['thR'][:, 1:]] = 0


def run(P, label, fix=None, tl=600, gap=1e-4):
    m = build_model(P)
    if fix: fix(P, m)
    t = time.time(); res = solve(m, tl, gap); el = time.time() - t
    if res.x is None:
        return dict(label=label, status=int(res.status), msg=res.message, time=el, feasible=False)
    out = comps(P, m, res.x)
    out.update(label=label, status=int(res.status), time=el, gap=float(getattr(res, 'mip_gap', np.nan) or 0), feasible=True,
               beta=P['betta'], delta=P['delta'], mu=P['mu'])
    return out


if __name__ == '__main__':
    P0, nodes = bc.build()
    results = {}
    # 1. status quo
    sq = run(copy.deepcopy(P0), 'status_quo', status_quo_fix)
    print('SQ', {k: round(sq[k], 1) for k in ['Z', 'E', 'J', 'served_pct', 'ZSC']}, sq['time'])
    E_SQ, J_SQ = sq['E'], sq['J']
    results['status_quo'] = sq
    def P_with(beta=70.0, dfac=1.0, efac=1.0, jfac=1.0, alpha=None, qfac=1.0):
        P = copy.deepcopy(P0); P['betta'] = beta; P['delta'] = efac * E_SQ; P['mu'] = jfac * J_SQ
        P['q_k'] = P0['q_k'] * qfac
        if alpha:
            P['alpha'] = np.array([alpha.get(k[3], P0['alpha'][i]) for i, k in enumerate(bc.MARKETS)])
        return P
    base = run(P_with(), 'baseline'); results['baseline'] = base
    print('BASE', {k: round(base[k], 1) for k in ['Z', 'E', 'J', 'served_pct', 'ZSC']}, base['time'])
    # carbon cap
    for ef in [1.10, 1.0, 0.95, 0.90, 0.85, 0.80, 0.75, 0.70, 0.65, 0.60, 0.55, 0.50]:
        r = run(P_with(efac=ef), f'carbon_{ef:.2f}'); results[r['label']] = r
        print(r['label'], r.get('feasible'), round(r.get('Z', 0)), round(r.get('served_pct', 0), 2), r.get('tech_m'))
    # import cost / beta
    for b in [40, 50, 60, 65, 70, 75, 80, 90, 100, 120, 150, 200]:
        r = run(P_with(beta=b), f'beta_{b}'); results[r['label']] = r
        print(r['label'], round(r['Z']), round(r['served_pct'], 2), sum(r['y']['yM'][12:]))
    # job floor
    for jf in [0.0, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5]:
        r = run(P_with(jfac=jf), f'jobs_{jf:.2f}'); results[r['label']] = r
        print(r['label'], r.get('feasible'), round(r.get('Z', 0)), round(r.get('served_pct', 0), 2))
    # collection policy
    for name, al in [('mx_epr_50', {'MX': 0.50}), ('mx_epr_80', {'MX': 0.80}), ('us_90', {'US': 0.90}),
                     ('all_95', {'US': 0.95, 'CA': 0.97, 'MX': 0.95})]:
        r = run(P_with(alpha=al), f'collect_{name}'); results[r['label']] = r
        print(r['label'], r.get('feasible'), round(r.get('Z', 0)), round(r.get('served_pct', 0), 2))
    # demand
    for qf in [0.9, 1.1, 1.2]:
        r = run(P_with(qfac=qf), f'demand_{qf:.2f}'); results[r['label']] = r
        print(r['label'], r.get('feasible'), round(r.get('Z', 0)), round(r.get('served_pct', 0), 2))
    json.dump(dict(results=results, E_SQ=E_SQ, J_SQ=J_SQ), open('/home/claude/case/results.json', 'w'), default=float)
