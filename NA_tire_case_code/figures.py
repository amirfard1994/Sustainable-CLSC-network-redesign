import sys, json, glob
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
sys.path.insert(0, '/home/claude/case')
import build_case as bc
from basemap import draw_base, proj

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.edgecolor': '#9a968c',
                     'axes.labelcolor': '#191919', 'xtick.color': '#666666', 'ytick.color': '#666666',
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True,
                     'grid.color': '#e6e3dc', 'grid.linewidth': 0.6})
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = '#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647'
INK, INK2, GREY = '#191919', '#666666', '#b9b5ab'
OUT = '/home/claude/case/fig/'

R = {}
for f in glob.glob('/home/claude/case/res_*.jsonl'):
    for l in open(f):
        d = json.loads(l); R[d['label']] = d
R['status_quo'] = json.load(open('/home/claude/case/sq.json'))
P, nodes = bc.build()
ML, DL, CL, RL = P['ML'], P['DL'], P['CL'], P['RL']

TYPES = [('M', 's', BLUE, 'Manufacturing'), ('D', 'D', ORANGE, 'Distribution centre'),
         ('C', '^', AQUA, 'Collection centre'), ('R', 'h', VIOLET, 'Recycling centre')]


def xy(n):
    return proj(n[2], n[1])


def fig_candidates():
    fig, ax = plt.subplots(figsize=(7.2, 5.4))
    draw_base(ax)
    ax.grid(False)
    for k in nodes['K']:
        x, y = xy(k); ax.scatter(x, y, s=4 + 0.9 * P['q_k'][nodes['K'].index(k)] / 1000, c='#cfcac0', ec='#8a8478', lw=0.4, zorder=1)
    for s in nodes['S']:
        x, y = xy(s); ax.scatter(x, y, marker='P', s=40, c=INK2, ec='white', lw=0.6, zorder=3)
    for o in nodes['O']:
        x, y = xy(o); ax.scatter(x, y, marker='*', s=70, c=YELLOW, ec=INK, lw=0.4, zorder=3)
    off = {'M': (0, 0), 'D': (0.35, 0.35), 'C': (-0.35, 0.35), 'R': (0.35, -0.35)}
    L = dict(M=ML, D=DL, C=CL, R=RL)
    for t, mk, col, _ in TYPES:
        for i, n in enumerate(nodes[t]):
            x, y = xy(n); x += off[t][0]; y += off[t][1]
            ex = i < L[t]
            ax.scatter(x, y, marker=mk, s=42 if t == 'M' else 28, c=col if ex else 'white', ec=col, lw=1.2, zorder=4)
    h = [Line2D([], [], marker=mk, ls='', mfc=col, mec=col, ms=6, label=lab + ' (existing)') for _, mk, col, lab in TYPES]
    h += [Line2D([], [], marker=mk, ls='', mfc='white', mec=col, mew=1.2, ms=6, label=lab + ' (candidate)') for _, mk, col, lab in TYPES]
    h += [Line2D([], [], marker='P', ls='', mfc=INK2, mec='white', ms=7, label='Raw-material supplier'),
          Line2D([], [], marker='*', ls='', mfc=YELLOW, mec=INK, ms=9, label='Secondary market'),
          Line2D([], [], marker='o', ls='', mfc='#cfcac0', mec='#8a8478', ms=6, label='Market (area ∝ demand)')]
    ax.legend(handles=h, loc='upper center', bbox_to_anchor=(0.5, -0.02), fontsize=6.5, ncol=4, frameon=False)
    ax.text(0.99, 0.01, 'Schematic outlines; not to survey accuracy', transform=ax.transAxes, ha='right', va='bottom', fontsize=6, color=INK2)
    fig.savefig(OUT + 'case_network_map.pdf', bbox_inches='tight'); fig.savefig(OUT + 'case_network_map.png', dpi=160, bbox_inches='tight')
    plt.close(fig)


def fig_solution_maps(keys=('status_quo', 'baseline'), titles=('(a) Status quo network', '(b) Redesigned network (baseline)'), name='solution_maps'):
    fig, axes = plt.subplots(1, len(keys), figsize=(7.2 * len(keys) / 1.55, 5.6 / 1.55 * 1.05 + 0.6))
    L = dict(M=ML, D=DL, C=CL, R=RL)
    for ax, key, ttl in zip(np.atleast_1d(axes), keys, titles):
        r = R[key]; draw_base(ax); ax.grid(False)
        # forward flows plant -> DC
        fmd = np.array(r['flow_md'])
        for i in range(fmd.shape[0]):
            for j in range(fmd.shape[1]):
                if fmd[i, j] > 1500:
                    a, b = xy(nodes['M'][i]), xy(nodes['D'][j])
                    ax.plot([a[0], b[0]], [a[1], b[1]], color=BLUE, alpha=0.35, lw=0.25 + fmd[i, j] / 12000, zorder=1.5)
        # markets: share imported (unmet) as fill
        eps = np.array(r['eps'])
        for i, k in enumerate(nodes['K']):
            x, y = xy(k); share = eps[i] / P['q_k'][i]
            ax.scatter(x, y, s=4 + 0.7 * P['q_k'][i] / 1000, c=[plt.cm.Greys(0.15 + 0.7 * share)], ec='#8a8478', lw=0.4, zorder=2)
        off = {'M': (0, 0), 'D': (0.35, 0.35), 'C': (-0.35, 0.35), 'R': (0.35, -0.35)}
        for t, mk, col, _ in TYPES:
            y = r['y']['y' + t]
            for i, n in enumerate(nodes[t]):
                x0, y0 = xy(n); x0 += off[t][0]; y0 += off[t][1]
                ex = i < L[t]
                if y[i] == 1:
                    ax.scatter(x0, y0, marker=mk, s=46 if t == 'M' else 30, c=col, ec='white' if ex else INK, lw=0.6 if ex else 1.1, zorder=4)
                elif ex:  # closed existing
                    ax.scatter(x0, y0, marker='x', s=34, c=RED, lw=1.4, zorder=4)
        ax.set_title(ttl, fontsize=9, color=INK, loc='left')
    h = [Line2D([], [], marker=mk, ls='', mfc=col, mec='white', ms=6, label=lab) for _, mk, col, lab in TYPES]
    h += [Line2D([], [], marker='s', ls='', mfc=BLUE, mec=INK, mew=1.1, ms=6, label='Newly opened (black edge)'),
          Line2D([], [], marker='x', ls='', color=RED, mew=1.4, ms=6, label='Existing, closed'),
          Line2D([], [], color=BLUE, alpha=0.5, lw=1.5, label='Plant→DC flow (width ∝ volume)'),
          Line2D([], [], marker='o', ls='', mfc=plt.cm.Greys(0.15), mec='#8a8478', ms=6, label='Market, fully served'),
          Line2D([], [], marker='o', ls='', mfc=plt.cm.Greys(0.85), mec='#8a8478', ms=6, label='Market, fully imported')]
    fig.legend(handles=h, loc='lower center', ncol=5, fontsize=6.5, frameon=False, bbox_to_anchor=(0.5, -0.04))
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT + name + '.pdf', bbox_inches='tight'); fig.savefig(OUT + name + '.png', dpi=160, bbox_inches='tight')
    plt.close(fig)


def fig_costs():
    keys = [('status_quo', 'Status quo'), ('baseline', 'Redesign')]
    comps = [('ZVC', 'Variable operations', BLUE), ('ZTC', 'Transportation', ORANGE), ('ZCE', 'Fixed (capacity configs.)', AQUA),
             ('ZOF', 'Opening', YELLOW), ('ZTS', 'Technology', MAGENTA), ('ZCF', 'Closing', GREEN), ('ZSC', 'Imports (β·ε)', VIOLET)]
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    for yi, (k, lab) in enumerate(keys):
        left = 0
        for c, cl, col in comps:
            v = R[k][c] / 1e6
            ax.barh(yi, v, left=left, color=col, height=0.55, ec='white', lw=1.0)
            if v > 0.9:
                ax.text(left + v / 2, yi, f'{v:.1f}', ha='center', va='center', fontsize=7, color='white')
            left += v
        ax.text(left + 0.2, yi, f'{R[k]["Z"]/1e6:.2f}', va='center', fontsize=8, color=INK)
    ax.set_yticks(range(len(keys))); ax.set_yticklabels([l for _, l in keys]); ax.invert_yaxis()
    ax.set_xlabel('Annual cost (US$ billion)'); ax.grid(axis='y', visible=False); ax.set_axisbelow(True)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for _, _, c in comps], labels=[l for _, l, _ in comps],
              ncol=4, fontsize=6.5, loc='upper center', bbox_to_anchor=(0.5, -0.32), frameon=False)
    fig.savefig(OUT + 'cost_breakdown.pdf', bbox_inches='tight'); fig.savefig(OUT + 'cost_breakdown.png', dpi=160, bbox_inches='tight')
    plt.close(fig)


def series(prefix, vals, fmt):
    out = []
    for v in vals:
        k = prefix + fmt(v)
        if k in R and R[k].get('feasible'):
            out.append((v, R[k]))
    return out


def fig_beta():
    S = series('beta_', [40, 50, 60, 65, 70, 75, 80, 90, 100, 120, 150, 200], lambda v: f'{v}')
    b = [v for v, _ in S]
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.7))
    ax = axs[0]
    ax.plot(b, [r['served_pct'] for _, r in S], '-o', color=BLUE, lw=2, ms=5, label='All North America')
    for cc, col, mk in [('US', ORANGE, 's'), ('MX', AQUA, '^')]:
        ax.plot(b, [r['served_pct_country'][cc] for _, r in S], '-' + mk, color=col, lw=1.4, ms=4.5, label={'US': 'United States', 'MX': 'Mexico'}[cc])
    ax.plot(b, [r['served_pct_country']['CA'] for _, r in S], '--D', color=VIOLET, lw=1.4, ms=4, label='Canada')
    ax.axvline(70, color=GREY, lw=1, ls=':'); ax.text(71, 3, 'baseline', fontsize=6.5, color=INK2)
    ax.set_xlabel('Import landed cost β (US$/PTE)'); ax.set_ylabel('Demand served by network (%)'); ax.set_ylim(0, 105)
    ax.legend(fontsize=6.5, loc='lower right')
    ax = axs[1]
    ax.plot(b, [sum(r['y']['yM'][ML:]) for _, r in S], '-o', color=BLUE, lw=2, ms=5, label='New plants opened')
    ax.plot(b, [sum(1 for c in r['cfg']['M'] if c > 0) for _, r in S], '-s', color=ORANGE, lw=1.6, ms=4.5, label='Existing plants expanded')
    ax.plot(b, [ML - sum(r['y']['yM'][:ML]) for _, r in S], '-^', color=RED, lw=1.4, ms=4.5, label='Existing plants closed')
    ax.axvline(70, color=GREY, lw=1, ls=':')
    ax.set_xlabel('Import landed cost β (US$/PTE)'); ax.set_ylabel('Number of plants'); ax.legend(fontsize=6.5)
    fig.tight_layout(); fig.savefig(OUT + 'beta_sensitivity.pdf', bbox_inches='tight'); fig.savefig(OUT + 'beta_sensitivity.png', dpi=160, bbox_inches='tight')
    plt.close(fig)


def fig_carbon():
    S = series('carbon_', [1.10, 1.0, 0.95, 0.90, 0.85, 0.80, 0.75, 0.70, 0.65, 0.60, 0.55, 0.50, 0.45, 0.40], lambda v: f'{v:.2f}')
    base = R['baseline']['Z']
    e = [100 * v for v, _ in S]
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.7))
    ax = axs[0]
    ax.plot(e, [100 * (r['Z'] / base - 1) for _, r in S], '-o', color=BLUE, lw=2, ms=5)
    ax.set_xlabel('Emission cap ∇ (% of status-quo emissions)'); ax.set_ylabel('Total cost vs. baseline (%)'); ax.invert_xaxis()
    ax2 = axs[1]
    cols = [GREY, ORANGE, AQUA]; labs = ['Conventional', 'Efficiency upgrade', 'Low-carbon']
    for t in range(3):
        cnt = []
        for _, r in S:
            open_m = [i for i, yv in enumerate(r['y']['yM']) if yv == 1]
            cnt.append(sum(1 for i in open_m if r['tech_m'][i] == t))
        ax2.plot(e, cnt, '-o', color=cols[t] if t else '#8a8478', lw=1.8, ms=4.5, label=labs[t])
    ax2.set_xlabel('Emission cap ∇ (% of status-quo emissions)'); ax2.set_ylabel('Open plants by technology'); ax2.invert_xaxis()
    ax2.legend(fontsize=6.5)
    fig.tight_layout(); fig.savefig(OUT + 'carbon_tradeoff.pdf', bbox_inches='tight'); fig.savefig(OUT + 'carbon_tradeoff.png', dpi=160, bbox_inches='tight')
    plt.close(fig)


def fig_jobs():
    S = series('jobs_', [0.0, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7], lambda v: f'{v:.2f}')
    S = [(v, R['baseline'] if v == 1.0 else r) for v, r in S]
    if not any(v == 1.0 for v, _ in S):
        S.append((1.0, R['baseline'])); S.sort(key=lambda t: t[0])
    base = R['baseline']['Z']
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.6))
    x = [100 * v for v, _ in S]
    axs[0].plot(x, [100 * (r['Z'] / base - 1) for _, r in S], '-o', color=BLUE, lw=2, ms=5)
    axs[0].set_xlabel('Job floor μ (% of status-quo jobs)'); axs[0].set_ylabel('Total cost vs. baseline (%)')
    axs[1].plot(x, [r['J'] / 1000 for _, r in S], '-o', color=ORANGE, lw=2, ms=5, label='Jobs')
    axs[1].set_ylabel('Jobs in the network (thousand)')
    axs[1].set_xlabel('Job floor μ (% of status-quo jobs)')
    fig.tight_layout(); fig.savefig(OUT + 'jobs_tradeoff.pdf', bbox_inches='tight'); fig.savefig(OUT + 'jobs_tradeoff.png', dpi=160, bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    import os; os.makedirs(OUT, exist_ok=True)
    fig_candidates()
    if 'baseline' in R:
        fig_solution_maps(); fig_costs()
    fig_beta(); fig_carbon(); fig_jobs()
    if 'beta_90' in R:
        fig_solution_maps(keys=('baseline', 'beta_90'), titles=('(a) Baseline, β = 70', '(b) High import cost, β = 90'), name='solution_maps_beta')
    print('ok')
