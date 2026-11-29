"""Problem R (sustainable CLSC network redesign) built as a sparse MILP for scipy/HiGHS."""
import numpy as np
import scipy.sparse as sp
from scipy.optimize import milp, LinearConstraint, Bounds


class VarIndex:
    def __init__(self):
        self.n = 0
        self.blocks = {}
        self.integer = []

    def add(self, name, shape, binary=False):
        size = int(np.prod(shape))
        idx = np.arange(self.n, self.n + size).reshape(shape)
        self.blocks[name] = idx
        self.n += size
        self.integer.append(np.full(size, 1 if binary else 0))
        return idx


def build(P, beta=None):
    S, M, D, K, C, R, O, T, N, G = (P[k] for k in ['S', 'M', 'D', 'K', 'C', 'R', 'O', 'T', 'N', 'G'])
    ML, DL, CL, RL = P['ML'], P['DL'], P['CL'], P['RL']
    beta = P['betta'] if beta is None else beta

    V = VarIndex()
    yM = V.add('yM', (M,), True); yD = V.add('yD', (D,), True)
    yC = V.add('yC', (C,), True); yR = V.add('yR', (R,), True)
    hM = V.add('hM', (ML, G), True); hD = V.add('hD', (DL, G), True)
    hC = V.add('hC', (CL, G), True); hR = V.add('hR', (RL, G), True)
    thM = V.add('thM', (M, T), True); thR = V.add('thR', (R, N), True)
    xS = V.add('xS', (S, M)); xM = V.add('xM', (M, T, D)); xD = V.add('xD', (D, K))
    eps = V.add('eps', (K,)); xK = V.add('xK', (K, C)); xC = V.add('xC', (C, R))
    xR = V.add('xR', (R, N, M)); xO = V.add('xO', (R, N, O))
    nv = V.n

    c = np.zeros(nv)
    const = 0.0
    # Z_OF (opening, candidates) and Z_CF (closing, existing): f(1-y) -> const f - f y
    for y, f, L in [(yM, P['fm'], ML), (yD, P['fd'], DL), (yC, P['fc'], CL), (yR, P['fr'], RL)]:
        c[y[L:]] += f[L:]
        c[y[:L]] -= f[:L]
        const += f[:L].sum()
    # Z_CE
    c[hM] += P['fumg']; c[hD] += P['fudg']; c[hC] += P['fucg']; c[hR] += P['furg']
    # Z_TS
    c[thM] += P['ftm'][None, :]; c[thR] += P['fnr'][None, :]
    # Z_VC
    c[xS] += P['ps'][:, None] + P['vm'][None, :]
    c[xR] += P['vbarm'][None, None, :] + P['vr'][:, None, None]
    c[xD] += P['vd'][:, None]
    c[xK] += P['vc'][None, :]
    c[xO] += P['vr'][:, None, None] - P['pro'][:, None, None]
    # Z_SC
    c[eps] += beta
    # Z_TC
    c[xS] += P['dis_sm'] * P['tr_sm']
    c[xM] += (P['dis_md'] * P['tr_md'])[:, None, :]
    c[xD] += P['dis_dk'] * P['tr_dk']
    c[xK] += P['dis_kc'] * P['tr_kc']
    c[xC] += P['dis_cr'] * P['tr_cr']
    c[xR] += (P['dis_rm'] * P['tr_rm'])[:, None, :]
    c[xO] += (P['dis_ro'] * P['tr_ro'])[:, None, :]

    rows, cols, vals, lo, hi = [], [], [], [], []
    r = [0]

    def add_row(idx, coef, lb, ub):
        idx = np.asarray(idx).ravel()
        coef = np.broadcast_to(np.asarray(coef, dtype=float), np.asarray(idx).shape).ravel() if np.ndim(coef) == 0 else np.asarray(coef, dtype=float).ravel()
        rows.append(np.full(idx.size, r[0])); cols.append(idx); vals.append(coef)
        lo.append(lb); hi.append(ub); r[0] += 1

    inf = np.inf
    # Carbon emissions (CT + CC) <= nabla
    e = np.zeros(nv)
    e[xM] += P['gtm'][None, :, None]
    e[xR] += P['gnr'][None, :, None]
    e[xO] += P['gnr'][None, :, None]
    e[xS] += P['dis_sm'] * P['cr_sm']
    e[xM] += (P['dis_md'] * P['cr_md'])[:, None, :]
    e[xD] += P['dis_dk'] * P['cr_dk']
    e[xK] += P['dis_kc'] * P['cr_kc']
    e[xC] += P['dis_cr'] * P['cr_cr']
    e[xR] += (P['dis_rm'] * P['cr_rm'])[:, None, :]
    e[xO] += (P['dis_ro'] * P['cr_ro'])[:, None, :]
    nz = np.nonzero(e)[0]; add_row(nz, e[nz], -inf, P['delta'])
    # Jobs (FJ + VJ) >= mu
    j = np.zeros(nv)
    j[yM] += P['fjm']; j[yD] += P['fjd']; j[yC] += P['fjc']; j[yR] += P['fjr']
    j[xM] += P['wm'][:, None, None]
    j[xD] += P['wd'][:, None]
    j[xC] += (P['wc'] / P['lc'])[:, None]
    j[xR] += P['wr'][:, None, None]
    j[xO] += P['wr'][:, None, None]
    nz = np.nonzero(j)[0]; add_row(nz, j[nz], P['mu'], inf)

    # Flow balances
    for m in range(M):
        add_row(np.r_[xR[:, :, m].ravel(), xS[:, m], xM[m].ravel()],
                np.r_[np.ones(R * N + S), -np.ones(T * D)], 0, 0)
    for d in range(D):
        add_row(np.r_[xM[:, :, d].ravel(), xD[d]], np.r_[np.ones(M * T), -np.ones(K)], 0, 0)
    for cc in range(C):
        add_row(np.r_[xK[:, cc], xC[cc]], np.r_[np.full(K, P['lc'][cc]), -np.ones(R)], 0, 0)
    for rr in range(R):
        add_row(np.r_[xC[:, rr], xR[rr].ravel(), xO[rr].ravel()],
                np.r_[np.ones(C), -np.ones(N * M + N * O)], 0, 0)
    # Technology selection
    for m in range(M):
        add_row(np.r_[thM[m], yM[m]], np.r_[np.ones(T), -1], 0, 0)
    for rr in range(R):
        add_row(np.r_[thR[rr], yR[rr]], np.r_[np.ones(N), -1], 0, 0)
    # Capacity configuration selection (existing)
    for h, y, L in [(hM, yM, ML), (hD, yD, DL), (hC, yC, CL), (hR, yR, RL)]:
        for i in range(L):
            add_row(np.r_[h[i], y[i]], np.r_[np.ones(G), -1], 0, 0)
    # Demand and returns
    for k in range(K):
        add_row(np.r_[xD[:, k], eps[k]], np.ones(D + 1), P['q_k'][k], P['q_k'][k])
        add_row(np.r_[xK[k], eps[k]], np.r_[np.ones(C), P['alpha'][k]],
                P['alpha'][k] * P['q_k'][k], P['alpha'][k] * P['q_k'][k])
    # High-quality recycled share
    for rr in range(R):
        add_row(np.r_[xR[rr].ravel(), xC[:, rr]], np.r_[np.ones(N * M), np.full(C, -P['lr'][rr])], 0, 0)
    # Capacities
    for s in range(S):
        add_row(xS[s], 1.0, -inf, P['us'][s])
    umax = P['um'].copy(); umax[:ML] += P['umg'].max(axis=1)
    urmax = P['ur'].copy(); urmax[:RL] += P['urg'].max(axis=1)
    for m in range(M):
        idx = np.r_[xS[:, m], xR[:, :, m].ravel(), yM[m]]
        coef = np.r_[np.ones(S + R * N), -P['um'][m]]
        if m < ML:
            idx = np.r_[idx, hM[m]]; coef = np.r_[coef, -P['umg'][m]]
        add_row(idx, coef, -inf, 0)
        for t in range(T):
            add_row(np.r_[xM[m, t], thM[m, t]], np.r_[np.ones(D), -umax[m]], -inf, 0)
    for d in range(D):
        idx = np.r_[xD[d], yD[d]]; coef = np.r_[np.ones(K), -P['ud'][d]]
        if d < DL:
            idx = np.r_[idx, hD[d]]; coef = np.r_[coef, -P['udg'][d]]
        add_row(idx, coef, -inf, 0)
    for cc in range(C):
        idx = np.r_[xK[:, cc], yC[cc]]; coef = np.r_[np.ones(K), -P['uc'][cc]]
        if cc < CL:
            idx = np.r_[idx, hC[cc]]; coef = np.r_[coef, -P['ucg'][cc]]
        add_row(idx, coef, -inf, 0)
    for rr in range(R):
        idx = np.r_[xC[:, rr], yR[rr]]; coef = np.r_[np.ones(C), -P['ur'][rr]]
        if rr < RL:
            idx = np.r_[idx, hR[rr]]; coef = np.r_[coef, -P['urg'][rr]]
        add_row(idx, coef, -inf, 0)
        for n in range(N):
            add_row(np.r_[xR[rr, n], xO[rr, n], thR[rr, n]],
                    np.r_[np.ones(M + O), -urmax[rr]], -inf, 0)
    for o in range(O):
        add_row(xO[:, :, o], 1.0, -inf, P['uo'][o])

    A = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(r[0], nv))
    integrality = np.concatenate(V.integer)
    ub = np.where(integrality == 1, 1.0, np.inf)
    return dict(c=c, const=const, A=A, lo=np.array(lo), hi=np.array(hi), integrality=integrality,
                lb=np.zeros(nv), ub=ub, V=V, e=e, j=j, beta=beta)


def solve(model, time_limit=600, gap=1e-4):
    res = milp(model['c'], constraints=LinearConstraint(model['A'], model['lo'], model['hi']),
               integrality=model['integrality'], bounds=Bounds(model['lb'], model['ub']),
               options=dict(time_limit=time_limit, mip_rel_gap=gap, disp=False))
    return res


def report(P, model, res):
    V = model['V'].blocks; x = res.x
    q = P['q_k'].sum()
    short = x[V['eps']].sum()
    Z = res.fun + model['const']
    ML, DL, CL, RL = P['ML'], P['DL'], P['CL'], P['RL']
    yv = {k: np.round(x[V[k]]) for k in ['yM', 'yD', 'yC', 'yR']}
    return dict(
        status=res.status, msg=res.message, Z=Z, SC=model['beta'] * short, shortage=short,
        short_pct=100 * short / q, served_pct=100 * (1 - short / q),
        gap=getattr(res, 'mip_gap', np.nan), dual_bound=(getattr(res, 'mip_dual_bound', np.nan) or np.nan) + model['const'],
        emis=model['e'] @ x, nabla=P['delta'], jobs=model['j'] @ x, mu=P['mu'],
        openM=int(yv['yM'].sum()), openD=int(yv['yD'].sum()), openC=int(yv['yC'].sum()), openR=int(yv['yR'].sum()),
        newM=int(yv['yM'][ML:].sum()), newD=int(yv['yD'][DL:].sum()), newC=int(yv['yC'][CL:].sum()), newR=int(yv['yR'][RL:].sum()),
        closedM=int(ML - yv['yM'][:ML].sum()), closedD=int(DL - yv['yD'][:DL].sum()),
        closedC=int(CL - yv['yC'][:CL].sum()), closedR=int(RL - yv['yR'][:RL].sum()),
        retread=x[V['xR']].sum(), raw=x[V['xS']].sum(), secondary=x[V['xO']].sum(),
    )
