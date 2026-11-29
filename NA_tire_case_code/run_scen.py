"""Usage: python3 run_scen.py <out.jsonl> <label1,label2,...>   (status_quo must exist in sq.json)"""
import sys, json, copy, os
import numpy as np
sys.path.insert(0, '/home/claude/case')
import build_case as bc
from scenarios import run, status_quo_fix

P0, nodes = bc.build()
if not os.path.exists('/home/claude/case/sq.json'):
    sq = run(copy.deepcopy(P0), 'status_quo', status_quo_fix)
    json.dump(sq, open('/home/claude/case/sq.json', 'w'), default=float)
sq = json.load(open('/home/claude/case/sq.json'))
E_SQ, J_SQ = sq['E'], sq['J']

def P_with(beta=70.0, efac=1.0, jfac=1.0, alpha=None, qfac=1.0):
    P = copy.deepcopy(P0); P['betta'] = beta; P['delta'] = efac * E_SQ; P['mu'] = jfac * J_SQ
    P['q_k'] = P0['q_k'] * qfac
    if alpha:
        P['alpha'] = np.array([alpha.get(k[3], P0['alpha'][i]) for i, k in enumerate(bc.MARKETS)])
    return P

SCEN = {'baseline': lambda: P_with()}
for ef in [1.10, 1.0, 0.95, 0.90, 0.85, 0.80, 0.75, 0.70, 0.65, 0.60, 0.55, 0.50, 0.45, 0.40]:
    SCEN[f'carbon_{ef:.2f}'] = (lambda ef=ef: P_with(efac=ef))
for b in [40, 50, 60, 65, 70, 75, 80, 90, 100, 120, 150, 200]:
    SCEN[f'beta_{b}'] = (lambda b=b: P_with(beta=b))
for jf in [0.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7]:
    SCEN[f'jobs_{jf:.2f}'] = (lambda jf=jf: P_with(jfac=jf))
for name, al in [('mx_epr_50', {'MX': 0.50}), ('mx_epr_80', {'MX': 0.80}), ('us_90', {'US': 0.90}),
                 ('all_95', {'US': 0.95, 'CA': 0.97, 'MX': 0.95})]:
    SCEN[f'collect_{name}'] = (lambda al=al: P_with(alpha=al))
for qf in [0.9, 1.1, 1.2]:
    SCEN[f'demand_{qf:.2f}'] = (lambda qf=qf: P_with(qfac=qf))

if __name__ == '__main__':
    out = sys.argv[1]; labels = sys.argv[2].split(',') if len(sys.argv) > 2 else list(SCEN)
    done = set()
    if os.path.exists(out):
        done = {json.loads(l)['label'] for l in open(out)}
    for lab in labels:
        if lab in done: continue
        r = run(SCEN[lab](), lab, tl=240, gap=1e-4)
        with open(out, 'a') as f: f.write(json.dumps(r, default=float) + '\n')
        print(lab, r.get('feasible'), round(r.get('Z', 0)), round(r.get('served_pct', 0), 2), round(r['time'], 1), flush=True)
