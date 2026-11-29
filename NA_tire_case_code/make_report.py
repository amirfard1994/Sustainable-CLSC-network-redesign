import json, glob, sys, re
import numpy as np
sys.path.insert(0, '/home/claude/case')
import build_case as bc

R = {}
for f in glob.glob('/home/claude/case/res_*.jsonl'):
    for l in open(f):
        d = json.loads(l); R[d['label']] = d
R['status_quo'] = json.load(open('/home/claude/case/sq.json'))
P, nodes = bc.build()
ML, DL, CL, RL = P['ML'], P['DL'], P['CL'], P['RL']
SQ, B = R['status_quo'], R['baseline']


def tx(s):
    return s.replace('&', '\\&').replace('–', '--').replace('%', '\\%')


def money(v):  # $k -> $ billion
    return f'{v / 1e6:,.2f}'


def names(t, idx):
    return ', '.join(tx(nodes[t][i][0]) for i in idx)


def dec(r):
    """Facility decisions of a solution relative to the existing network."""
    out = {}
    L = dict(M=ML, D=DL, C=CL, R=RL)
    for t in 'MDCR':
        y = r['y']['y' + t]
        out[t] = dict(closed=[i for i in range(L[t]) if y[i] == 0],
                      opened=[i for i in range(L[t], len(y)) if y[i] == 1],
                      expanded=[(i, r['cfg'][t][i]) for i in range(L[t]) if y[i] == 1 and r['cfg'][t][i] > 0])
    return out


DB = dec(B)
EXP = ['0\\%', '15\\%', '30\\%', '50\\%']
TECHM = ['conventional', 'efficiency upgrade', 'low-carbon']
TECHR = ['grid-powered grinding', 'high-efficiency + solar', 'renewable-powered']

# ------------------------------------------------------------------ numbers used in the text
avg_out = np.mean([o for o, y in zip(B['mfg_out'], B['y']['yM']) if y])
abate_t3 = bc.MFG_TECH[2][1] / ((bc.MFG_TECH[0][2] - bc.MFG_TECH[2][2]) * avg_out) * 1000
abate_t2 = bc.MFG_TECH[1][1] / ((bc.MFG_TECH[0][2] - bc.MFG_TECH[1][2]) * avg_out) * 1000
crb = {}
for k in R:
    if k.startswith('carbon_') and R[k].get('feasible'):
        crb[float(k.split('_')[1])] = R[k]
betas = {int(k.split('_')[1]): R[k] for k in R if k.startswith('beta_')}
jobs = {float(k.split('_')[1]): R[k] for k in R if k.startswith('jobs_')}
near = ['jobs_0.00', 'jobs_1.10', 'jobs_1.20']
near_served = [R[k]['served_pct'] for k in near] + [B['served_pct']]
N = dict(
    demand=P['q_k'].sum() / 1000, capex=P['um'][:ML].sum() / 1000, cap_share=100 * P['um'][:ML].sum() / P['q_k'].sum(),
    us_mpte=bc.DEMAND_MPTE['US'],
    Zsq=money(SQ['Z']), Zb=money(B['Z']), dZ=money(SQ['Z'] - B['Z']), dZpct=f"{100 * (SQ['Z'] - B['Z']) / SQ['Z']:.1f}",
    srv_sq=f"{SQ['served_pct']:.1f}", srv_b=f"{B['served_pct']:.1f}", prod_sq=f"{SQ['prod'] / 1000:.0f}", prod_b=f"{B['prod'] / 1000:.0f}",
    imp_sq=money(SQ['ZSC']), imp_b=money(B['ZSC']),
    E_sq=f"{SQ['E'] / 1e6:.3f}", E_b=f"{B['E'] / 1e6:.3f}", I_sq=f"{SQ['E'] / SQ['prod']:.2f}", I_b=f"{B['E'] / B['prod']:.2f}",
    I_drop=f"{100 * (1 - (B['E'] / B['prod']) / (SQ['E'] / SQ['prod'])):.1f}",
    J_sq=f"{SQ['J']:,.0f}", J_b=f"{B['J']:,.0f}", J_up=f"{100 * (B['J'] / SQ['J'] - 1):.1f}",
    rec_b=f"{B['recycled_share']:.1f}", abate3=f"{max(abate_t2, abate_t3):.0f}", abate2=f"{min(abate_t2, abate_t3):.0f}",
    near_dz=f"{100 * max(abs(R[k]['Z'] / B['Z'] - 1) for k in ['jobs_0.00', 'jobs_1.10', 'jobs_1.20']):.3f}",
    c50=f"{100 * (crb[0.5]['Z'] / B['Z'] - 1):.2f}", c40=f"{100 * (crb[0.4]['Z'] / B['Z'] - 1):.2f}",
    c40srv=f"{crb[0.4]['served_pct']:.1f}", c60=f"{100 * (crb[0.6]['Z'] / B['Z'] - 1):.2f}",
    b75=f"{betas[75]['served_pct']:.1f}", b80=f"{betas[80]['served_pct']:.1f}", b90=f"{betas[90]['served_pct']:.1f}",
    b60=f"{betas[60]['served_pct']:.1f}", b50=f"{betas[50]['served_pct']:.1f}", b40=f"{betas[40]['served_pct']:.1f}",
    bmaxcap=f"{(P['um'][:ML].sum() * 1.5 + P['um'][ML:].sum()) / 1000:.1f}",
    j90=f"{betas[90]['J']:,.0f}", near_lo=f"{min(near_served):.1f}", near_hi=f"{max(near_served):.1f}",
    j13=f"{100 * (jobs[1.3]['Z'] / B['Z'] - 1):.2f}", j15=f"{100 * (jobs[1.5]['Z'] / B['Z'] - 1):.2f}",
    j17=f"{100 * (jobs[1.7]['Z'] / B['Z'] - 1):.2f}", j17srv=f"{jobs[1.7]['served_pct']:.1f}", j17n=f"{jobs[1.7]['J']:,.0f}",
    crf=f"{bc.CRF:.4f}", time_b=f"{B['time']:.0f}", trfin=f"{bc.TL_PER_KM / bc.LOAD_TIRES:.5f}", trdense=f"{bc.TL_PER_KM / bc.LOAD_DENSE:.5f}",
    cofin=f"{bc.CO2_PER_KM / bc.LOAD_TIRES:.5f}", codense=f"{bc.CO2_PER_KM / bc.LOAD_DENSE:.5f}",
    Esq_t=f"{SQ['E_tech'] / 1e6:.2f}", Esq_tr=f"{SQ['E_transport'] / 1e6:.2f}",
)

# ------------------------------------------------------------------ tables
def table_dims():
    rows = [('Raw-material suppliers $\\mathcal{S}$', len(nodes['S']), '--', 'Gulf Coast synthetic rubber/carbon black, Atlantic/Pacific natural-rubber ports, Sarnia, Altamira'),
            ('Manufacturing centres $\\mathcal{M}$', ML, len(nodes['M']) - ML, 'Existing: regional plant clusters; candidates: announced or plausible greenfield sites'),
            ('Distribution centres (retailers) $\\mathcal{D}$', DL, len(nodes['D']) - DL, 'Regional tire distribution centres'),
            ('Markets $\\mathcal{K}$', len(nodes['K']), '--', '35 U.S., 6 Canadian and 11 Mexican demand zones'),
            ('Collection centres $\\mathcal{C}$', CL, len(nodes['C']) - CL, 'Scrap-tire collection and sorting yards'),
            ('Recycling centres $\\mathcal{R}$', RL, len(nodes['R']) - RL, 'Crumb-rubber and tire-derived-fuel (TDF) processors'),
            ('Secondary markets $\\mathcal{O}$', len(nodes['O']), '--', 'Cement kilns, pulp and paper mills, rubberized asphalt, molded goods'),
            ('Capacity configurations $\\mathcal{G}$', 4, '--', 'Expansion of 0\\%, 15\\%, 30\\% or 50\\% of base capacity'),
            ('Manufacturing technologies $\\mathcal{T}$', 3, '--', 'Conventional, efficiency upgrade, low-carbon'),
            ('Recycling technologies $\\mathcal{N}$', 3, '--', 'Grid-powered, high-efficiency + solar, renewable-powered')]
    s = ['\\begin{table}[htbp]', '\\centering', '\\caption{Dimensions of the North American tire CLSC case study}', '\\label{tab:case_dims}',
         '\\footnotesize', '\\begin{tabular}{lrrp{7.2cm}}', '\\toprule', 'Set & Existing & Candidate & Description \\\\', '\\midrule']
    s += [f'{a} & {b} & {c} & {d} \\\\' for a, b, c, d in rows]
    s += ['\\bottomrule', '\\end{tabular}', '\\end{table}']
    return '\n'.join(s)


def table_params():
    r = [
        ('\\multicolumn{3}{l}{\\textit{Demand and reverse flows}}', None, None),
        ('Annual demand, U.S.', f'{N["us_mpte"]:.1f} M PTE', '336.3 M tires shipped in 2025, of which about 29.8 M medium-truck tires counted as 4 PTE each \\citep{TireReview2026,AftermarketNews2025}'),
        ('Annual demand, Canada', '35.0 M PTE', 'About 350{,}000 t of tires discarded per year, i.e.\\ 35 M PTE \\citep{Eckstein2012}'),
        ('Annual demand, Mexico', '45.0 M PTE', 'About 37--40 M tires discarded per year, plus truck tires \\citep{Milenio2023}'),
        ('Allocation to markets', 'by population', 'Rounded 2024 population estimates (U.S., Canada) and 2020 census (Mexico)'),
        ('Return rate $\\alpha_k$', 'US 0.79, CA 0.97, MX 0.10', 'USTMA end-use rate 2023 \\citep{USTMA2024ELT}; CATRA recovery rate \\citep{CATRA2024}; about 10\\% properly recycled in Mexico \\citep{Milenio2023}'),
        ('Processable share $l^C_c$', 'US/CA 0.90, MX 0.85', 'Used-tire resale and unprocessable tires removed \\citep{CalRecycle2024}'),
        ('High-quality share $l^R_r$', '0.18', 'Retread-grade casings and devulcanized rubber; about 15 M retreads per year in the U.S. \\citep{USTMARetread}'),
        ('\\multicolumn{3}{l}{\\textit{Unit costs (US\\$ per PTE)}}', None, None),
        ('Raw materials $p^S_s$', '25.8--27.5', '$\\approx$11.3 kg compound at $\\approx$\\$2.3/kg; raw materials $\\approx$50\\% of tire cost \\citep{TruckingInfoTires}'),
        ('Conversion cost $v^M_m$', 'US 23.0, CA 23.5, MX 17.0', 'Set equal to raw-material cost (50/50 split); lower labour cost in Mexico (assumption)'),
        ('Retreading cost $\\bar v^M_m$', '$v^M_m+3$', 'Retread tires cost about 40\\% less than new tires \\citep{TireReviewRetread}'),
        ('Distribution $v^D_d$', 'US 2.5, CA 2.6, MX 1.8', 'Warehousing and handling (assumption)'),
        ('Collection $v^C_c$', 'US 1.2, CA 1.3, MX 0.8', 'Sorting and handling at the yard (assumption)'),
        ('Recycling $v^R_r$', 'crumb 2.3, TDF 1.0', 'Processing cost (assumption)'),
        ('Secondary-market revenue $p^O_r$', 'crumb 2.2, TDF 0.9', 'Crumb \\$200--400/t vs.\\ TDF \\$60--100/t \\citep{Gradeall2025}'),
        ('Import landed cost $\\beta$', '70', 'Customs value \\$51.27 per passenger tire \\citep{ERJ2020Imports} + 4\\% duty + 19--20\\% reciprocal tariff \\citep{MTD2025Tariffs} + freight'),
        ('\\multicolumn{3}{l}{\\textit{Transportation (trucking)}}', None, None),
        ('Truckload cost', '\\$2.21/mile', 'ATRI 2025 truckload carriers \\citep{ATRI2026}; +15\\% empty miles'),
        ('$\\gamma$, finished/whole tires', f'{N["trfin"]} \\$/PTE-km', '1{,}000 PTE per 53-ft trailer; $\\pm$10\\% lane noise; +15\\% cross-border'),
        ('$\\gamma$, dense loads', f'{N["trdense"]} \\$/PTE-km', '20 t per load (compound, shreds)'),
        ('$\\xi$, finished/whole tires', f'{N["cofin"]} kg CO$_2$/PTE-km', '10.21 kg CO$_2$/gal diesel \\citep{EPAHub2025}, 7.7 mpg'),
        ('Road distance', 'great circle $\\times$1.25', 'Circuity factor (assumption)'),
        ('\\multicolumn{3}{l}{\\textit{Fixed costs (annualized, capital recovery factor 0.1019 at 8\\% over 20 years)}}', None, None),
        ('Greenfield plant capex', 'US/CA \\$160, MX \\$76 per PTE/yr', 'ATW Tulsa \\$686 M for 4.3 M tires \\citep{ERJ2025ATW}; Yokohama Saltillo \\$380 M for 5 M \\citep{MTD2024Mexico}; Hankook \\$1.6 B expansion \\citep{AftermarketHankook}'),
        ('Brownfield expansion capex', '75\\% of greenfield', 'Assumption'),
        ('Plant overhead', 'US/CA \\$3.5, MX \\$2.5 per PTE/yr', 'Paid in configuration $g=0$ (keeping an existing plant open)'),
        ('Closing cost', '\\$50k per job + \\$10/PTE', 'Severance and decommissioning; e.g.\\ Bridgestone La Vergne, 700 jobs \\citep{NBC2025Bridgestone}'),
        ('DC opening', '\\$1.5/PTE capex + \\$0.25/PTE/yr', 'ATD McDonough \\$10.5 M, 180 jobs; Blakeslee \\$70 M \\citep{MTD2024ATD,ATDBlakeslee}'),
        ('Recycling plant opening', '\\$2.0/PTE capex + \\$0.4/PTE/yr', 'Liberty Grove City \\$4 M for 5 M tires/yr \\citep{RecyclingToday2009Liberty}'),
        ('\\multicolumn{3}{l}{\\textit{Emissions and technologies}}', None, None),
        ('$\\eta^M_t$ (kg CO$_2$/PTE)', '7.5 / 5.6 / 2.6', 'Tire Industry Project: 0.66 t CO$_2$e per tonne produced (2021) \\citep{WBCSD2022}; $-$25\\% and $-$65\\% variants'),
        ('$\\zeta^M_t$ (\\$k/yr)', '0 / 6{,}000 / 15{,}000', f'Implies about \\${N["abate2"]}--{N["abate3"]} per t CO$_2$ avoided at an average plant'),
        ('$\\eta^R_n$ (kg CO$_2$/PTE)', '0.66 / 0.40 / 0.10', '$\\approx$150 kWh/t at 0.394 kg CO$_2$/kWh \\citep{EPAeGRID}'),
        ('$\\zeta^R_n$ (\\$k/yr)', '0 / 600 / 1{,}500', 'Assumption'),
        ('\\multicolumn{3}{l}{\\textit{Jobs}}', None, None),
        ('Manufacturing $j^M$, $w^M$', '150; 0.12 (MX 0.15) per kPTE', 'Hankook 950 jobs at 5.5 M tires \\citep{AftermarketHankook}; ATW 500 jobs at 4.3 M \\citep{ERJ2025ATW}'),
        ('DC $j^D$, $w^D$', '30; 0.004 per kPTE', 'ATD McDonough 180 associates \\citep{MTD2024ATD}'),
        ('Collection $j^C$, $w^C$', '12; 0.003 per kPTE', 'Assumption'),
        ('Recycling $j^R$, $w^R$', '20; 0.008 per kPTE', 'Liberty Grove City: 13 jobs for 1.2 M tires \\citep{RecyclingToday2009Liberty}'),
    ]
    s = ['\\begin{longtable}{p{3.6cm}p{3.4cm}p{8.0cm}}', '\\caption{Parameter values and their sources}\\label{tab:case_params}\\\\',
         '\\toprule', 'Parameter & Value & Basis \\\\', '\\midrule', '\\endfirsthead', '\\toprule', 'Parameter & Value & Basis \\\\', '\\midrule', '\\endhead',
         '\\bottomrule', '\\endfoot']
    for a, b, c in r:
        s.append(a + ' \\\\' if b is None else f'{a} & {b} & {c} \\\\')
    s.append('\\end{longtable}')
    return '\n'.join(['{\\footnotesize'] + s + ['}'])


def table_kpi():
    def row(lab, f, fmt):
        return f'{lab} & {fmt(f(SQ))} & {fmt(f(B))} \\\\'
    bn = lambda v: f'{v / 1e6:,.2f}'
    pc = lambda v: f'{v:.1f}'
    cnt = lambda t: (lambda r: f"{sum(r['y']['y' + t])}")
    s = ['\\begin{table}[htbp]', '\\centering', '\\caption{Status-quo network versus redesigned network (baseline, $\\beta=70$)}', '\\label{tab:case_kpi}',
         '\\footnotesize', '\\begin{tabular}{lrr}', '\\toprule', 'Indicator & Status quo & Redesign \\\\', '\\midrule',
         '\\multicolumn{3}{l}{\\textit{Annual cost (US\\$ billion)}} \\\\']
    for lab, k in [('Total cost $Z$', 'Z'), ('Variable operations $Z_{\\mathrm{VC}}$', 'ZVC'), ('Transportation $Z_{\\mathrm{TC}}$', 'ZTC'),
                   ('Capacity configurations $Z_{\\mathrm{CE}}$', 'ZCE'), ('Opening $Z_{\\mathrm{OF}}$', 'ZOF'), ('Closing $Z_{\\mathrm{CF}}$', 'ZCF'),
                   ('Technology $Z_{\\mathrm{TS}}$', 'ZTS'), ('Imports $Z_{\\mathrm{SC}}=\\beta\\sum_k\\epsilon_k$', 'ZSC'),
                   ('Network cost $Z-Z_{\\mathrm{SC}}$', None)]:
        f = (lambda r, k=k: r[k]) if k else (lambda r: r['Z'] - r['ZSC'])
        s.append(row(lab, f, lambda v: f'{v / 1e6:,.3f}'))
    s.append('\\addlinespace\\multicolumn{3}{l}{\\textit{Service and circularity}} \\\\')
    s.append(row('Production (M PTE)', lambda r: r['prod'] / 1000, lambda v: f'{v:.1f}'))
    s.append(row('Demand served by the network (\\%)', lambda r: r['served_pct'], pc))
    for c, n in [('US', 'United States'), ('CA', 'Canada'), ('MX', 'Mexico')]:
        s.append(row(f'\\quad {n} (\\%)', lambda r, c=c: r['served_pct_country'][c], pc))
    s.append(row('EOL tires collected (M PTE)', lambda r: r['collected'] / 1000, lambda v: f'{v:.1f}'))
    s.append(row('Recycled input to manufacturing (M PTE)', lambda r: r['recycled_in'] / 1000, lambda v: f'{v:.1f}'))
    s.append(row('Recycled share of production (\\%)', lambda r: r['recycled_share'], pc))
    s.append(row('Sold to secondary markets (M PTE)', lambda r: r['secondary'] / 1000, lambda v: f'{v:.1f}'))
    s.append('\\addlinespace\\multicolumn{3}{l}{\\textit{Environment and society}} \\\\')
    s.append(row('CO$_2$ emissions (Mt)', lambda r: r['E'] / 1e6, lambda v: f'{v:.3f}'))
    s.append(row('\\quad from technologies (Mt)', lambda r: r['E_tech'] / 1e6, lambda v: f'{v:.3f}'))
    s.append(row('\\quad from transportation (Mt)', lambda r: r['E_transport'] / 1e6, lambda v: f'{v:.3f}'))
    s.append(row('Emission intensity (kg CO$_2$/PTE produced)', lambda r: r['E'] / r['prod'], lambda v: f'{v:.2f}'))
    s.append(row('Jobs (fixed + variable)', lambda r: r['J'], lambda v: f'{v:,.0f}'))
    s.append('\\addlinespace\\multicolumn{3}{l}{\\textit{Open facilities}} \\\\')
    for t, n in [('M', 'Manufacturing'), ('D', 'Distribution'), ('C', 'Collection'), ('R', 'Recycling')]:
        s.append(f'{n} & {sum(SQ["y"]["y" + t])} & {sum(B["y"]["y" + t])} \\\\')
    s += ['\\bottomrule', '\\end{tabular}', '\\end{table}']
    return '\n'.join(s)


def table_decisions():
    lines = []
    for t, n in [('M', 'Manufacturing'), ('D', 'Distribution'), ('C', 'Collection'), ('R', 'Recycling')]:
        d = DB[t]
        op = names(t, d['opened']) or '--'
        cl = names(t, d['closed']) or '--'
        ex = ', '.join(f'{tx(nodes[t][i][0])} (+{EXP[g]})' for i, g in d['expanded']) or '--'
        lines.append(f'{n} & {op} & {cl} & {ex} \\\\')
    techm = [(i, B['tech_m'][i]) for i, y in enumerate(B['y']['yM']) if y and B['tech_m'][i] > 0]
    techr = [(i, B['tech_r'][i]) for i, y in enumerate(B['y']['yR']) if y and B['tech_r'][i] > 0]
    s = ['\\begin{table}[htbp]', '\\centering', '\\caption{Strategic decisions of the redesigned network (baseline)}', '\\label{tab:case_decisions}',
         '\\scriptsize', '\\begin{tabular}{p{1.9cm}p{3.4cm}p{3.4cm}p{5.3cm}}', '\\toprule', 'Echelon & Opened & Closed & Expanded \\\\', '\\midrule']
    s += lines
    s += ['\\midrule', '\\multicolumn{4}{p{14.6cm}}{Technology upgrades: ' +
          '; '.join(f'{tx(nodes["M"][i][0])}: {TECHM[t]}' for i, t in techm) + '; ' +
          '; '.join(f'recycling {tx(nodes["R"][i][0])}: {TECHR[t]}' for i, t in techr) +
          '. All other open facilities keep the conventional technology.} \\\\']
    s += ['\\bottomrule', '\\end{tabular}', '\\end{table}']
    return '\n'.join(s)


def table_policy():
    rows = [('baseline', 'Baseline'), ('collect_mx_epr_50', 'Mexico EPR, $\\alpha_{\\mathrm{MX}}=0.50$'),
            ('collect_mx_epr_80', 'Mexico EPR, $\\alpha_{\\mathrm{MX}}=0.80$'), ('collect_us_90', 'U.S. collection $\\alpha_{\\mathrm{US}}=0.90$'),
            ('collect_all_95', 'High collection everywhere ($\\alpha\\geq0.95$)'),
            ('demand_0.90', 'Demand $-10\\%$'), ('demand_1.10', 'Demand $+10\\%$'), ('demand_1.20', 'Demand $+20\\%$')]
    s = ['\\begin{table}[htbp]', '\\centering', '\\caption{Collection-policy and demand scenarios}', '\\label{tab:case_policy}', '\\footnotesize',
         '\\begin{tabular}{p{4.6cm}rrrrrr}', '\\toprule',
         'Scenario & $Z$ & $Z-Z_{\\mathrm{SC}}$ & Served & Collected & Recycled & CO$_2$ \\\\',
         ' & (\\$B) & (\\$B) & (\\%) & (M PTE) & share (\\%) & (Mt) \\\\', '\\midrule']
    for k, lab in rows:
        r = R[k]
        s.append(f"{lab} & {r['Z'] / 1e6:.3f} & {(r['Z'] - r['ZSC']) / 1e6:.3f} & {r['served_pct']:.1f} & {r['collected'] / 1000:.1f} & {r['recycled_share']:.1f} & {r['E'] / 1e6:.3f} \\\\")
    s += ['\\bottomrule', '\\end{tabular}', '\\end{table}']
    return '\n'.join(s)


def table_beta():
    s = ['\\begin{table}[htbp]', '\\centering', '\\caption{Effect of the import landed cost $\\beta$ on the redesigned network}', '\\label{tab:case_beta}', '\\footnotesize',
         '\\begin{tabular}{rrrrrrrrr}', '\\toprule',
         '$\\beta$ & $Z$ (\\$B) & $Z_{\\mathrm{SC}}$ (\\$B) & Served (\\%) & US (\\%) & CA (\\%) & MX (\\%) & New plants & Jobs \\\\', '\\midrule']
    for b in sorted(betas):
        r = betas[b]; c = r['served_pct_country']
        bb = f'\\textbf{{{b}}}' if b == 70 else f'{b}'
        s.append(f"{bb} & {r['Z'] / 1e6:.2f} & {r['ZSC'] / 1e6:.2f} & {r['served_pct']:.1f} & {c['US']:.1f} & {c['CA']:.1f} & {c['MX']:.1f} & {sum(r['y']['yM'][ML:])} & {r['J']:,.0f} \\\\")
    s += ['\\bottomrule', '\\end{tabular}', '\\end{table}']
    return '\n'.join(s)


def table_nodes():
    s = ['{\\scriptsize', '\\begin{longtable}{lp{5.6cm}lrrr}', '\\caption{Nodes of the case study (coordinates in decimal degrees; capacities in M PTE/yr; markets: annual demand in M PTE)}\\label{tab:case_nodes}\\\\',
         '\\toprule', 'Set & Name & Status & Lat. & Lon. & Cap./Demand \\\\', '\\midrule', '\\endfirsthead', '\\toprule',
         'Set & Name & Status & Lat. & Lon. & Cap./Demand \\\\', '\\midrule', '\\endhead', '\\bottomrule', '\\endfoot']
    L = dict(M=ML, D=DL, C=CL, R=RL)
    for t, lab in [('S', 'Supplier'), ('M', 'Manufacturing'), ('D', 'DC'), ('C', 'Collection'), ('R', 'Recycling'), ('O', 'Secondary'), ('K', 'Market')]:
        for i, n in enumerate(nodes[t]):
            st = ('existing' if i < L[t] else 'candidate') if t in L else ''
            val = P['q_k'][i] / 1000 if t == 'K' else n[5] if t == 'S' else n[4]
            s.append(f'{lab} & {tx(n[0])} & {st} & {n[1]:.2f} & {n[2]:.2f} & {val:.1f} \\\\')
        s.append('\\addlinespace')
    s += ['\\end{longtable}', '}']
    return '\n'.join(s)


TEX = open('/home/claude/case/report_body.tex').read()
for k, v in N.items():
    TEX = TEX.replace('<<' + k + '>>', str(v))
TEX = TEX.replace('<<TAB_DIMS>>', table_dims()).replace('<<TAB_PARAMS>>', table_params()).replace('<<TAB_KPI>>', table_kpi()) \
    .replace('<<TAB_DEC>>', table_decisions()).replace('<<TAB_POLICY>>', table_policy()).replace('<<TAB_BETA>>', table_beta()) \
    .replace('<<TAB_NODES>>', table_nodes())
TEX = TEX.replace('<<DEC_OPENED_M>>', names('M', DB['M']['opened'])).replace('<<DEC_CLOSED_D>>', names('D', DB['D']['closed'])) \
    .replace('<<DEC_CLOSED_C>>', names('C', DB['C']['closed'])).replace('<<DEC_CLOSED_R>>', names('R', DB['R']['closed']))
left = re.findall(r'<<[^>]+>>', TEX)
assert not left, left
open('/home/claude/case/case_study.tex', 'w').write(TEX)
json.dump(N, open('/home/claude/case/report_numbers.json', 'w'), indent=1)
print('written', len(TEX))
for k in ['opened', 'closed', 'expanded']:
    for t in 'MDCR':
        print(k, t, DB[t][k])
print(N)

for k in near + ['baseline']:
    r = R[k]; print(k, [nodes['M'][i][0] for i in range(ML, len(r['y']['yM'])) if r['y']['yM'][i]], r['cfg']['M'][10:12], round(100*(r['Z']/B['Z']-1),4))
