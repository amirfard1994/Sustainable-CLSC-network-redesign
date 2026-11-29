import json, numpy as np, glob, sys

rows = []
for f in glob.glob('/home/claude/work/res_*.jsonl'):
    rows += [json.loads(l) for l in open(f)]
R = {(int(d['inst']), float(d['beta'])): d for d in rows}
BETAS = [0, 25, 50, 75, 100, 125, 150, 200, 300, 500, 1e3, 1e4, 1e5, 1e6, 1e7]
INST = list(range(1, 29))
missing = [(i, b) for i in INST for b in BETAS if (i, b) not in R or 'Z' not in R[(i, b)]]
print('missing', missing, file=sys.stderr)
BASE = {i: (1e7 if i == 1 else 1e6) for i in INST}


def blab(b):
    if b >= 1e3:
        e = int(round(np.log10(b)))
        return f'$10^{{{e}}}$'
    return f'{b:g}'


def num(v, d=2):
    return f'{v:,.{d}f}'.replace(',', '{,}')


def get(i, b, k):
    return R[(i, b)][k]


out = []
W = out.append

# ---------------- per-instance tables -----------------
def big_table(key, caption, label, scale, dec, note):
    W(r'\begin{sidewaystable}[p]')
    W(r'\centering')
    W(r'\caption{' + caption + '}')
    W(r'\label{' + label + '}')
    W(r'\scriptsize')
    W(r'\setlength{\tabcolsep}{3.2pt}')
    W(r'\begin{tabular}{l' + 'r' * len(BETAS) + '}')
    W(r'\toprule')
    W(r' & \multicolumn{' + str(len(BETAS)) + r'}{c}{Shortage penalty $\beta$} \\')
    W(r'\cmidrule(lr){2-' + str(len(BETAS) + 1) + '}')
    W('Instance & ' + ' & '.join(blab(b) for b in BETAS) + r' \\')
    W(r'\midrule')
    for i in INST:
        cells = []
        for b in BETAS:
            v = get(i, b, key) / scale
            s = num(v, dec)
            if b == BASE[i]:
                s = r'\textbf{' + s + '}'
            cells.append(s)
        W(f'T{i} & ' + ' & '.join(cells) + r' \\')
        if i % 4 == 0 and i < 28:
            W(r'\addlinespace[1pt]')
    W(r'\bottomrule')
    W(r'\end{tabular}')
    W(r'\par\smallskip\parbox{0.95\textwidth}{\scriptsize ' + note + '}')
    W(r'\end{sidewaystable}')
    W('')


tables = []
out_tables = out


# ---------------- summary by beta -----------------
summ = []
for b in BETAS:
    Z = np.array([get(i, b, 'Z') for i in INST])
    SC = np.array([get(i, b, 'SC') for i in INST])
    sp = np.array([get(i, b, 'short_pct') for i in INST])
    zop = Z - SC
    zop_ref = np.array([get(i, BASE[i], 'Z') - get(i, BASE[i], 'SC') for i in INST])
    nshort = int((sp > 1e-6).sum())
    share = np.array([100 * s / z if z > 0 else 0 for s, z in zip(SC, Z)])
    openf = np.array([get(i, b, 'openM') + get(i, b, 'openD') + get(i, b, 'openC') + get(i, b, 'openR') for i in INST])
    jobs = np.array([get(i, b, 'jobs') / get(i, b, 'mu') for i in INST])
    emis = np.array([100 * get(i, b, 'emis') / get(i, b, 'nabla') for i in INST])
    retr = np.array([100 * get(i, b, 'retread') / (get(i, b, 'retread') + get(i, b, 'raw')) if get(i, b, 'raw') + get(i, b, 'retread') > 0 else 0 for i in INST])
    jobs_bind = int((jobs < 1 + 1e-4).sum())
    summ.append(dict(b=b, sp=sp.mean(), nshort=nshort, share=share.mean(), zop=100 * (zop / zop_ref).mean(),
                     Zrat=100 * np.mean(Z / np.array([get(i, BASE[i], 'Z') for i in INST])),
                     openf=openf.mean(), jobs=jobs.mean(), jobs_bind=jobs_bind, emis=emis.mean(), retr=retr.mean()))

# per-instance critical beta & structural shortage
crit = []
for i in INST:
    s_inf = get(i, 1e7, 'short_pct')
    bstar = None
    for b in BETAS:
        if abs(get(i, b, 'short_pct') - s_inf) < 1e-3:
            # also require all larger betas to be at the floor
            if all(abs(get(i, bb, 'short_pct') - s_inf) < 1e-3 for bb in BETAS if bb >= b):
                bstar = b
                break
    prev = BETAS[BETAS.index(bstar) - 1] if BETAS.index(bstar) > 0 else None
    zb = get(i, BASE[i], 'Z'); scb = get(i, BASE[i], 'SC')
    crit.append(dict(i=i, bstar=bstar, prev=prev, s0=get(i, 0, 'short_pct'), sinf=s_inf, demand=get(i, 0, 'demand'),
                     share=100 * scb / zb, zop=(zb - scb), unit=(zb - scb) / (get(i, BASE[i], 'demand') * (1 - s_inf / 100))))

json.dump(dict(summ=summ, crit=crit), open('/home/claude/work/summary.json', 'w'), indent=1, default=float)

# ---- write tex pieces
T = []
def tex_summary():
    T.append(r'\begin{table}[htbp]')
    T.append(r'\centering')
    T.append(r'\caption{Average effect of the shortage penalty $\beta$ over the 28 test instances}')
    T.append(r'\label{tab:beta_summary}')
    T.append(r'\footnotesize')
    T.append(r'\setlength{\tabcolsep}{4pt}')
    T.append(r'\begin{tabular}{lrrrrrrrrr}')
    T.append(r'\toprule')
    T.append(r'$\beta$ & \makecell{Unmet\\demand (\%)} & \makecell{Instances\\with shortage} & \makecell{$Z_{\mathrm{SC}}/Z$\\(\%)} & \makecell{$Z/Z^{\mathrm{base}}$\\(\%)} & \makecell{$(Z-Z_{\mathrm{SC}})$ vs.\\base (\%)} & \makecell{Open\\facilities} & \makecell{Retreading\\share (\%)} & \makecell{Emission cap\\used (\%)} & \makecell{Job floor\\binding} \\')
    T.append(r'\midrule')
    for s in summ:
        T.append(f"{blab(s['b'])} & {s['sp']:.2f} & {s['nshort']} & {s['share']:.2f} & {s['Zrat']:.2f} & {s['zop']:.2f} & {s['openf']:.2f} & {s['retr']:.2f} & {s['emis']:.2f} & {s['jobs_bind']} \\\\")
    T.append(r'\bottomrule')
    T.append(r'\end{tabular}')
    T.append(r'\par\smallskip\parbox{0.97\textwidth}{\scriptsize $Z^{\mathrm{base}}$ is the total cost at the baseline penalty of each instance ($\beta=10^7$ for T1 and $\beta=10^6$ for T2--T28). The column $(Z-Z_{\mathrm{SC}})$ vs.\ base gives the cost of running the network, i.e., the total cost without the shortage penalty, relative to the same quantity at the baseline penalty. Retreading share is $\sum x^{R}_{rnm}/(\sum x^{R}_{rnm}+\sum x^{S}_{sm})$. ``Job floor binding'' counts the instances in which Constraint~\eqref{eq:total_jobs} holds with equality. All columns except the last two are averages over the 28 instances.}')
    T.append(r'\end{table}')
    T.append('')


def tex_crit():
    T.append(r'\begin{table}[htbp]')
    T.append(r'\centering')
    T.append(r'\caption{Threshold penalty and structural shortage for each test instance}')
    T.append(r'\label{tab:beta_threshold}')
    T.append(r'\footnotesize')
    T.append(r'\begin{tabular}{lrrrrrr}')
    T.append(r'\toprule')
    T.append(r'Instance & \makecell{Total demand\\$\sum_k q_k$ ($10^6$)} & \makecell{Unmet demand\\at $\beta=0$ (\%)} & \makecell{Structural\\shortage (\%)} & \makecell{Threshold\\interval for $\beta$} & \makecell{Avg.\ cost per\\served unit} & \makecell{$Z_{\mathrm{SC}}/Z$ at\\baseline (\%)} \\')
    T.append(r'\midrule')
    for c in crit:
        iv = f"$({c['prev']:g},\\,{c['bstar']:g}]$" if c['prev'] is not None else f"$\\le {c['bstar']:g}$"
        T.append(f"T{c['i']} & {c['demand']/1e6:.2f} & {c['s0']:.2f} & {c['sinf']:.2f} & {iv} & {c['unit']:.2f} & {c['share']:.2f} \\\\")
        if c['i'] % 4 == 0 and c['i'] < 28:
            T.append(r'\addlinespace[1pt]')
    T.append(r'\bottomrule')
    T.append(r'\end{tabular}')
    T.append(r'\par\smallskip\parbox{0.95\textwidth}{\scriptsize Structural shortage is the unmet demand that remains at $\beta=10^7$, where the shortage option is never chosen for economic reasons. The threshold interval brackets the smallest tested penalty from which the unmet demand stays at its structural level. Average cost per served unit is $(Z-Z_{\mathrm{SC}})/\sum_k (q_k-\epsilon_k)$ at the baseline penalty.}')
    T.append(r'\end{table}')
    T.append('')


def tex_fig():
    xs = ','.join(blab(b).replace('$', '').replace('^', '').replace('{', '').replace('}', '') for b in BETAS)
    labels = [('0' if b == 0 else (f'{b:g}' if b < 1e3 else f'1e{int(np.log10(b))}')) for b in BETAS]
    xt = ','.join(labels)
    xtl = ','.join(blab(b) if b >= 1e3 else f'{b:g}' for b in BETAS)
    T.append(r'\begin{figure}[htbp]')
    T.append(r'\centering')
    T.append(r'\begin{tikzpicture}')
    T.append(r'\begin{axis}[width=0.92\textwidth,height=6.2cm,symbolic x coords={' + xt + '},xtick=data,xticklabels={' + xtl + r'},x tick label style={font=\scriptsize},ymin=0,ymax=70,ylabel={Unmet demand (\% of $\sum_k q_k$)},xlabel={Shortage penalty $\beta$},legend style={font=\scriptsize,at={(0.98,0.98)},anchor=north east,cells={anchor=west}},grid=major,grid style={gray!25},ylabel style={font=\small},xlabel style={font=\small}]')
    groups = [(range(1, 5), 'T1--T4', 'black, mark=o'), (range(5, 13), 'T5--T12', 'blue, mark=square'),
              (range(13, 21), 'T13--T20', 'red, mark=triangle'), (range(21, 29), 'T21--T28', 'teal, mark=diamond')]
    for rg, name, style in groups:
        pts = ' '.join(f'({lab},{np.mean([get(i, b, "short_pct") for i in rg]):.3f})' for lab, b in zip(labels, BETAS))
        T.append(r'\addplot[' + style + ', thick] coordinates {' + pts + '};')
        T.append(r'\addlegendentry{' + name + '}')
    T.append(r'\end{axis}')
    T.append(r'\end{tikzpicture}')
    T.append(r'\caption{Average unmet demand as a function of the shortage penalty, by instance size group}')
    T.append(r'\label{fig:beta_shortage}')
    T.append(r'\end{figure}')
    T.append('')
    # figure 2: Z relative to baseline (log y)
    T.append(r'\begin{figure}[htbp]')
    T.append(r'\centering')
    T.append(r'\begin{tikzpicture}')
    T.append(r'\begin{axis}[width=0.92\textwidth,height=6.2cm,symbolic x coords={' + xt + '},xtick=data,xticklabels={' + xtl + r'},x tick label style={font=\scriptsize},ymode=log,ylabel={Cost ($10^9$)},xlabel={Shortage penalty $\beta$},legend style={font=\scriptsize,at={(0.02,0.98)},anchor=north west,cells={anchor=west}},grid=major,grid style={gray!25},ylabel style={font=\small},xlabel style={font=\small}]')
    for key, name, style in [('Z', r'Total cost $Z$', 'black, mark=*'), ('SC', r'Shortage cost $Z_{\mathrm{SC}}$', 'red, mark=square*'), ('OP', r'$Z-Z_{\mathrm{SC}}$', 'blue, mark=triangle*')]:
        pts = []
        for lab, b in zip(labels, BETAS):
            if key == 'OP':
                v = np.mean([get(i, b, 'Z') - get(i, b, 'SC') for i in INST])
            else:
                v = np.mean([get(i, b, key) for i in INST])
            if v > 0:
                pts.append(f'({lab},{v/1e9:.5g})')
        T.append(r'\addplot[' + style + ', thick] coordinates {' + ' '.join(pts) + '};')
        T.append(r'\addlegendentry{' + name + '}')
    T.append(r'\end{axis}')
    T.append(r'\end{tikzpicture}')
    T.append(r'\caption{Average total cost, shortage cost, and cost excluding the shortage penalty over the 28 instances (logarithmic scale; $Z_{\mathrm{SC}}=0$ at $\beta=0$ is not drawn)}')
    T.append(r'\label{fig:beta_cost}')
    T.append(r'\end{figure}')
    T.append('')


tex_summary(); tex_crit(); tex_fig()
big_table('SC', r'Shortage cost $Z_{\mathrm{SC}}$ ($10^{9}$) for each instance and penalty level', 'tab:beta_sc', 1e9, 2,
          r'Bold entries correspond to the baseline penalty of each instance. $Z_{\mathrm{SC}}=\beta\sum_k\epsilon_k$.')
big_table('Z', r'Total cost $Z$ ($10^{9}$) for each instance and penalty level', 'tab:beta_z', 1e9, 2,
          r'Bold entries correspond to the baseline penalty of each instance. $Z$ includes $Z_{\mathrm{SC}}$; the constant part of the closing cost term $Z_{\mathrm{CF}}$ is included.')
big_table('short_pct', r'Unmet demand $\sum_k\epsilon_k/\sum_k q_k$ (\%) for each instance and penalty level', 'tab:beta_unmet', 1, 2,
          r'Bold entries correspond to the baseline penalty of each instance.')

open('/home/claude/work/gen_tables.tex', 'w').write('\n'.join(T + out))
for s in summ: print({k: round(v, 3) if isinstance(v, float) else v for k, v in s.items()})
for c in crit: print({k: round(v, 3) if isinstance(v, float) else v for k, v in c.items()})
