"""
Standard Benders decomposition (BD) for Problem R
(Sustainable CLSC network redesign with capacity configurations,
technology selection and demand shortage) implemented in GAMSPy.

It follows the formulation section (Eqs. total_cost ... recycler_capacity3)
and the solution section (MP, PS, DS, optimality/feasibility cuts, Algorithm 1).

    Master Problem (MP):  binaries y, h, theta  + auxiliary phi (= varphi^DS)
    Primal subproblem (PS): flows x, shortages eps (LP, for fixed binaries)
    Dual subproblem (DS):  Eqs. DS_obj, DS_1 ... DS_13 (LP)

Optimality cut  : phi >= DS-objective(y, h, theta | dual solution)        (Eq. cut)
Feasibility cut : 0   >= DS-objective(y, h, theta | extreme ray of DS)

Extreme ray: when the DS is unbounded (PS infeasible), a "ray" LP is solved with
the same left-hand sides, homogeneous (zero) right-hand sides and box bounds
[-1, 1] on all dual variables. Its optimum gives a normalized direction of
unbounded increase, which is what a solver's "unbounded ray" would give.

Requirements:  pip install gamspy pandas numpy
The bundled demo license limits model size (roughly 2000 rows/columns for
LP/MIP). For larger instances use a GAMSPy academic license:
    gamspy install license <your-license>

Usage:
    python benders_problem_R_gamspy.py                      # default instance
    python benders_problem_R_gamspy.py --compare-mip        # also solve Problem R directly
    python benders_problem_R_gamspy.py --solver HIGHS --time-limit 600
"""

from __future__ import annotations

import argparse
import time

import numpy as np
import pandas as pd

import gamspy as gp
from gamspy import (
    Container,
    Equation,
    Model,
    ModelStatus,
    Options,
    Parameter,
    Sense,
    Set,
    Sum,
    Variable,
)

OPTIMAL = (ModelStatus.OptimalGlobal, ModelStatus.OptimalLocal)


def _ix(tup):
    """Index a GAMSPy symbol with one or several sets."""
    return tup[0] if len(tup) == 1 else tup


# =============================================================================
# 1. DATA (synthetic instance; replace generate_data() with your own data)
# =============================================================================
def generate_data(seed: int = 1, sizes: dict | None = None) -> dict:
    """Random but consistent instance. Every array is ordered like the labels.

    Existing facilities (L) are the first n*L elements of each facility set,
    potential facilities (NL) are the rest. Capacity option g1 is 'no expansion'
    (zero capacity, zero cost) so that sum_g h = y is always satisfiable.
    """
    sz = dict(S=3, ML=2, MNL=2, DL=3, DNL=2, CL=2, CNL=2, RL=1, RNL=2,
              K=8, O=2, T=2, N=2, G=3)
    if sizes:
        sz.update(sizes)
    rng = np.random.default_rng(seed)

    nM, nD = sz["ML"] + sz["MNL"], sz["DL"] + sz["DNL"]
    nC, nR = sz["CL"] + sz["CNL"], sz["RL"] + sz["RNL"]
    lab = lambda p, n: [f"{p}{i + 1}" for i in range(n)]
    L = dict(s=lab("s", sz["S"]), m=lab("m", nM), d=lab("d", nD), c=lab("c", nC),
             r=lab("r", nR), k=lab("k", sz["K"]), o=lab("o", sz["O"]),
             t=lab("t", sz["T"]), n=lab("n", sz["N"]), g=lab("g", sz["G"]))
    L["ml"], L["mnl"] = L["m"][:sz["ML"]], L["m"][sz["ML"]:]
    L["dl"], L["dnl"] = L["d"][:sz["DL"]], L["d"][sz["DL"]:]
    L["cl"], L["cnl"] = L["c"][:sz["CL"]], L["c"][sz["CL"]:]
    L["rl"], L["rnl"] = L["r"][:sz["RL"]], L["r"][sz["RL"]:]

    # coordinates -> distances (theta)
    xy = {key: rng.uniform(0, 100, (len(L[key]), 2)) for key in ["s", "m", "d", "k", "c", "r", "o"]}
    dist = lambda a, b: np.linalg.norm(xy[a][:, None, :] - xy[b][None, :, :], axis=2) + 1.0

    P = {}
    arcs = {"SM": ("s", "m"), "MD": ("m", "d"), "DK": ("d", "k"), "KC": ("k", "c"),
            "CR": ("c", "r"), "RM": ("r", "m"), "RO": ("r", "o")}
    for a, (i, j) in arcs.items():
        P["dist" + a] = dist(i, j)                                   # vartheta
        P["gam" + a] = rng.uniform(0.04, 0.08, (len(L[i]), len(L[j])))  # gamma (cost / unit-km)
        P["xi" + a] = rng.uniform(0.002, 0.004, (len(L[i]), len(L[j])))  # xi (CO2 / unit-km)

    q = rng.uniform(200, 500, sz["K"]).round()
    Q = q.sum()
    alpha = rng.uniform(0.6, 0.9, sz["K"])
    P.update(q=q, alpha=alpha)

    isL = lambda key: np.array([e in L[key + "l"] for e in L[key]])

    # fixed opening (NL) / closing (L) costs, defined on the full set
    for key, lo, hi in [("m", 60000, 90000), ("d", 15000, 25000), ("c", 10000, 20000), ("r", 40000, 60000)]:
        P["fOpen" + key.upper()] = np.where(~isL(key), rng.uniform(lo, hi, len(L[key])), 0.0).round()
        P["fClose" + key.upper()] = np.where(isL(key), rng.uniform(0.2 * lo, 0.3 * hi, len(L[key])), 0.0).round()

    # base capacities
    P["uS"] = np.full(sz["S"], 0.6 * Q)
    P["uM"] = rng.uniform(0.35, 0.5, nM) * Q
    P["uD"] = rng.uniform(0.25, 0.35, nD) * Q
    P["uC"] = rng.uniform(0.3, 0.45, nC) * alpha.mean() * Q
    P["uR"] = rng.uniform(0.4, 0.6, nR) * alpha.mean() * Q
    P["uO"] = np.full(sz["O"], 0.4 * alpha.mean() * Q)

    # capacity configurations for existing facilities (g1 = no expansion)
    step_u = np.linspace(0.0, 0.4, sz["G"])     # extra capacity as fraction of base
    step_c = np.linspace(0.0, 0.35, sz["G"])    # cost as fraction of opening-cost scale
    for key, scale in [("M", 75000), ("D", 20000), ("C", 15000), ("R", 50000)]:
        lkey = key.lower()
        mask = isL(lkey)[:, None]
        P["u" + key + "G"] = np.where(mask, P["u" + key][:, None] * step_u[None, :], 0.0)
        P["psi" + key + "G"] = np.where(mask, scale * step_c[None, :], 0.0).round()
    P["uMmax"] = P["uM"] + P["uMG"].max(axis=1)
    P["uRmax"] = P["uR"] + P["uRG"].max(axis=1)

    # technologies (t1/n1 cheap & dirty, last one clean & expensive)
    P["zetaM"] = np.linspace(5000, 20000, sz["T"])
    P["zetaR"] = np.linspace(4000, 15000, sz["N"])
    P["etaM"] = np.linspace(1.0, 0.5, sz["T"])
    P["etaR"] = np.linspace(0.8, 0.4, sz["N"])

    # unit costs
    P["pS"] = rng.uniform(20, 30, sz["S"])
    P["vM"] = rng.uniform(5, 10, nM)
    P["vbarM"] = rng.uniform(3, 6, nM)
    P["vD"] = rng.uniform(2, 4, nD)
    P["vC"] = rng.uniform(1, 3, nC)
    P["vR"] = rng.uniform(4, 8, nR)
    P["pO"] = rng.uniform(10, 20, nR)   # secondary-market price (revenue)
    P["beta"] = 150.0                   # shortage penalty

    # social parameters
    P["jM"], P["jD"] = rng.integers(30, 60, nM), rng.integers(10, 20, nD)
    P["jC"], P["jR"] = rng.integers(8, 15, nC), rng.integers(20, 40, nR)
    P["wM"], P["wD"] = rng.uniform(0.01, 0.02, nM), rng.uniform(0.005, 0.01, nD)
    P["wC"], P["wR"] = rng.uniform(0.005, 0.01, nC), rng.uniform(0.01, 0.02, nR)
    P["lC"] = rng.uniform(0.8, 0.95, nC)   # usable fraction after collection
    P["lR"] = rng.uniform(0.4, 0.7, nR)    # high-quality fraction for retreading

    # sustainability limits: jobs above what the existing network gives alone
    fixed_jobs_L = sum(P["j" + K][isL(K.lower())].sum() for K in "MDCR")
    P["mu"] = float(round(1.15 * fixed_jobs_L))
    P["nabla"] = float(round(1.6 * Q))     # carbon cap
    return {"labels": L, "par": P}


# =============================================================================
# 2. GAMSPy CONTAINER: sets and parameters
# =============================================================================
def build_container(data: dict, max_iter: int):
    L, P = data["labels"], data["par"]
    cont = Container()

    S = {}
    for key in ["s", "m", "d", "c", "r", "k", "o", "t", "n", "g"]:
        S[key] = Set(cont, key, records=L[key])
    for key in ["m", "d", "c", "r"]:
        S[key + "l"] = Set(cont, key + "l", domain=S[key], records=L[key + "l"],
                           description=f"existing {key}")
        S[key + "nl"] = Set(cont, key + "nl", domain=S[key], records=L[key + "nl"],
                            description=f"potential {key}")
    S["it"] = Set(cont, "it", records=[f"it{i}" for i in range(1, max_iter + 1)])
    S["cs"] = Set(cont, "cs", domain=S["it"], description="active Benders cuts")

    s, m, d, c, r, k, o, t, n, g = (S[x] for x in ["s", "m", "d", "c", "r", "k", "o", "t", "n", "g"])
    dom = {  # domain of every data parameter
        "q": [k], "alpha": [k], "uS": [s], "uO": [o], "pS": [s],
        "uM": [m], "uMmax": [m], "vM": [m], "vbarM": [m], "jM": [m], "wM": [m],
        "uD": [d], "vD": [d], "jD": [d], "wD": [d],
        "uC": [c], "vC": [c], "jC": [c], "wC": [c], "lC": [c],
        "uR": [r], "uRmax": [r], "vR": [r], "pO": [r], "jR": [r], "wR": [r], "lR": [r],
        "fOpenM": [m], "fCloseM": [m], "fOpenD": [d], "fCloseD": [d],
        "fOpenC": [c], "fCloseC": [c], "fOpenR": [r], "fCloseR": [r],
        "uMG": [m, g], "uDG": [d, g], "uCG": [c, g], "uRG": [r, g],
        "psiMG": [m, g], "psiDG": [d, g], "psiCG": [c, g], "psiRG": [r, g],
        "zetaM": [t], "zetaR": [n], "etaM": [t], "etaR": [n],
        "beta": [], "mu": [], "nabla": [],
    }
    arcs = {"SM": [s, m], "MD": [m, d], "DK": [d, k], "KC": [k, c],
            "CR": [c, r], "RM": [r, m], "RO": [r, o]}
    for a, dm in arcs.items():
        for pre in ["dist", "gam", "xi"]:
            dom[pre + a] = dm

    Par = {}
    for name, dm in dom.items():
        val = P[name]
        Par[name] = Parameter(cont, name, domain=dm,
                              records=np.asarray(val, dtype=float) if dm else float(val))

    # fixed binaries passed from the MP to the PS / DS (y-bar, h-bar, theta-bar)
    Ybar = {
        "yM": Parameter(cont, "ybarM", domain=[m]), "yD": Parameter(cont, "ybarD", domain=[d]),
        "yC": Parameter(cont, "ybarC", domain=[c]), "yR": Parameter(cont, "ybarR", domain=[r]),
        "hM": Parameter(cont, "hbarM", domain=[m, g]), "hD": Parameter(cont, "hbarD", domain=[d, g]),
        "hC": Parameter(cont, "hbarC", domain=[c, g]), "hR": Parameter(cont, "hbarR", domain=[r, g]),
        "thM": Parameter(cont, "thbarM", domain=[m, t]), "thR": Parameter(cont, "thbarR", domain=[r, n]),
    }
    return cont, S, Par, Ybar


# =============================================================================
# 3. MODEL BLOCKS
# =============================================================================
def fixed_cost_expr(S, Par, Y):
    """Z_OF + Z_CF + Z_CE + Z_TS  (Eqs. fixed_costs_open ... fixed_technology)."""
    m, d, c, r, t, n, g = (S[x] for x in ["m", "d", "c", "r", "t", "n", "g"])
    ml, mnl, dl, dnl, cl, cnl, rl, rnl = (S[x] for x in ["ml", "mnl", "dl", "dnl", "cl", "cnl", "rl", "rnl"])
    Z_OF = (Sum(mnl, Par["fOpenM"][mnl] * Y["yM"][mnl]) + Sum(dnl, Par["fOpenD"][dnl] * Y["yD"][dnl])
            + Sum(cnl, Par["fOpenC"][cnl] * Y["yC"][cnl]) + Sum(rnl, Par["fOpenR"][rnl] * Y["yR"][rnl]))
    Z_CF = (Sum(ml, Par["fCloseM"][ml] * (1 - Y["yM"][ml])) + Sum(dl, Par["fCloseD"][dl] * (1 - Y["yD"][dl]))
            + Sum(cl, Par["fCloseC"][cl] * (1 - Y["yC"][cl])) + Sum(rl, Par["fCloseR"][rl] * (1 - Y["yR"][rl])))
    Z_CE = (Sum((ml, g), Par["psiMG"][ml, g] * Y["hM"][ml, g]) + Sum((dl, g), Par["psiDG"][dl, g] * Y["hD"][dl, g])
            + Sum((cl, g), Par["psiCG"][cl, g] * Y["hC"][cl, g]) + Sum((rl, g), Par["psiRG"][rl, g] * Y["hR"][rl, g]))
    Z_TS = Sum((m, t), Par["zetaM"][t] * Y["thM"][m, t]) + Sum((r, n), Par["zetaR"][n] * Y["thR"][r, n])
    return Z_OF + Z_CF + Z_CE + Z_TS


def fixed_jobs_expr(S, Par, Y):
    """Z_FJ (Eq. fixed_jobs)."""
    m, d, c, r = S["m"], S["d"], S["c"], S["r"]
    return (Sum(m, Par["jM"][m] * Y["yM"][m]) + Sum(d, Par["jD"][d] * Y["yD"][d])
            + Sum(c, Par["jC"][c] * Y["yC"][c]) + Sum(r, Par["jR"][r] * Y["yR"][r]))


def build_flow_block(cont, S, Par, Y, tag):
    """Flow variables + operational constraints of Problem R.

    Y holds either the MP binary variables (full MIP) or the y-bar parameters (PS).
    Returns (variables, equations, operational cost Z_VC + Z_SC + Z_TC).
    """
    s, m, d, c, r, k, o, t, n, g = (S[x] for x in ["s", "m", "d", "c", "r", "k", "o", "t", "n", "g"])
    ml, mnl, dl, dnl, cl, cnl, rl, rnl = (S[x] for x in ["ml", "mnl", "dl", "dnl", "cl", "cnl", "rl", "rnl"])
    p = Par
    V = lambda name, dm: Variable(cont, f"{name}_{tag}", type="positive", domain=dm)
    X = {"xS": V("xS", [s, m]), "xM": V("xM", [m, t, d]), "xD": V("xD", [d, k]), "eps": V("eps", [k]),
         "xK": V("xK", [k, c]), "xC": V("xC", [c, r]), "xR": V("xR", [r, n, m]), "xO": V("xO", [r, n, o])}
    xS, xM, xD, eps, xK, xC, xR, xO = (X[x] for x in ["xS", "xM", "xD", "eps", "xK", "xC", "xR", "xO"])
    E = lambda name, dm=None: Equation(cont, f"{name}_{tag}", domain=dm)

    # objective components (Eqs. variable_costs, shortage, transportation_costs)
    Z_VC = (Sum((s, m), (p["pS"][s] + p["vM"][m]) * xS[s, m])
            + Sum((r, n, m), (p["vbarM"][m] + p["vR"][r]) * xR[r, n, m])
            + Sum((d, k), p["vD"][d] * xD[d, k])
            + Sum((k, c), p["vC"][c] * xK[k, c])
            + Sum((r, n, o), (p["vR"][r] - p["pO"][r]) * xO[r, n, o]))
    Z_SC = p["beta"] * Sum(k, eps[k])
    Z_TC = (Sum((s, m), p["distSM"][s, m] * p["gamSM"][s, m] * xS[s, m])
            + Sum((m, t, d), p["distMD"][m, d] * p["gamMD"][m, d] * xM[m, t, d])
            + Sum((d, k), p["distDK"][d, k] * p["gamDK"][d, k] * xD[d, k])
            + Sum((k, c), p["distKC"][k, c] * p["gamKC"][k, c] * xK[k, c])
            + Sum((c, r), p["distCR"][c, r] * p["gamCR"][c, r] * xC[c, r])
            + Sum((r, n, m), p["distRM"][r, m] * p["gamRM"][r, m] * xR[r, n, m])
            + Sum((r, n, o), p["distRO"][r, o] * p["gamRO"][r, o] * xO[r, n, o]))

    # carbon (Eqs. carbon_technology, carbon_transportation, total_carbon)
    Z_CT = (Sum((m, t, d), p["etaM"][t] * xM[m, t, d])
            + Sum((r, n, m), p["etaR"][n] * xR[r, n, m]) + Sum((r, n, o), p["etaR"][n] * xO[r, n, o]))
    Z_CC = (Sum((s, m), p["distSM"][s, m] * p["xiSM"][s, m] * xS[s, m])
            + Sum((m, t, d), p["distMD"][m, d] * p["xiMD"][m, d] * xM[m, t, d])
            + Sum((d, k), p["distDK"][d, k] * p["xiDK"][d, k] * xD[d, k])
            + Sum((k, c), p["distKC"][k, c] * p["xiKC"][k, c] * xK[k, c])
            + Sum((c, r), p["distCR"][c, r] * p["xiCR"][c, r] * xC[c, r])
            + Sum((r, n, m), p["distRM"][r, m] * p["xiRM"][r, m] * xR[r, n, m])
            + Sum((r, n, o), p["distRO"][r, o] * p["xiRO"][r, o] * xO[r, n, o]))
    carbon = E("carbon"); carbon[...] = Z_CT + Z_CC <= p["nabla"]

    # jobs (Eqs. fixed_jobs, variable_jobs, total_jobs)
    Z_VJ = (Sum((m, t, d), p["wM"][m] * xM[m, t, d]) + Sum((d, k), p["wD"][d] * xD[d, k])
            + Sum((c, r), p["wC"][c] / p["lC"][c] * xC[c, r])
            + Sum((r, n, m), p["wR"][r] * xR[r, n, m]) + Sum((r, n, o), p["wR"][r] * xO[r, n, o]))
    jobs = E("jobs"); jobs[...] = fixed_jobs_expr(S, Par, Y) + Z_VJ >= p["mu"]

    # flow balances
    balM = E("balM", [m]); balM[m] = Sum((r, n), xR[r, n, m]) + Sum(s, xS[s, m]) == Sum((t, d), xM[m, t, d])
    balD = E("balD", [d]); balD[d] = Sum((m, t), xM[m, t, d]) == Sum(k, xD[d, k])
    balC = E("balC", [c]); balC[c] = p["lC"][c] * Sum(k, xK[k, c]) == Sum(r, xC[c, r])
    balR = E("balR", [r]); balR[r] = Sum(c, xC[c, r]) == Sum((n, m), xR[r, n, m]) + Sum((n, o), xO[r, n, o])

    # markets
    dem = E("dem", [k]); dem[k] = Sum(d, xD[d, k]) == p["q"][k] - eps[k]
    waste = E("waste", [k]); waste[k] = Sum(c, xK[k, c]) == p["alpha"][k] * (p["q"][k] - eps[k])
    reclim = E("reclim", [r]); reclim[r] = Sum((m, n), xR[r, n, m]) == p["lR"][r] * Sum(c, xC[c, r])

    # capacities
    capS = E("capS", [s]); capS[s] = Sum(m, xS[s, m]) <= p["uS"][s]
    capMnl = E("capMnl", [m]); capMnl[mnl] = (Sum(s, xS[s, mnl]) + Sum((r, n), xR[r, n, mnl])
                                              <= p["uM"][mnl] * Y["yM"][mnl])
    techM = E("techM", [m, t]); techM[m, t] = Sum(d, xM[m, t, d]) <= p["uMmax"][m] * Y["thM"][m, t]
    capDnl = E("capDnl", [d]); capDnl[dnl] = Sum(k, xD[dnl, k]) <= p["uD"][dnl] * Y["yD"][dnl]
    capCnl = E("capCnl", [c]); capCnl[cnl] = Sum(k, xK[k, cnl]) <= p["uC"][cnl] * Y["yC"][cnl]
    capRnl = E("capRnl", [r]); capRnl[rnl] = Sum(c, xC[c, rnl]) <= p["uR"][rnl] * Y["yR"][rnl]
    techR = E("techR", [r, n]); techR[r, n] = (Sum(m, xR[r, n, m]) + Sum(o, xO[r, n, o])
                                               <= p["uRmax"][r] * Y["thR"][r, n])
    capO = E("capO", [o]); capO[o] = Sum((r, n), xO[r, n, o]) <= p["uO"][o]
    capMl = E("capMl", [m]); capMl[ml] = (Sum(s, xS[s, ml]) + Sum((r, n), xR[r, n, ml])
                                          <= p["uM"][ml] * Y["yM"][ml] + Sum(g, p["uMG"][ml, g] * Y["hM"][ml, g]))
    capDl = E("capDl", [d]); capDl[dl] = (Sum(k, xD[dl, k])
                                          <= p["uD"][dl] * Y["yD"][dl] + Sum(g, p["uDG"][dl, g] * Y["hD"][dl, g]))
    capCl = E("capCl", [c]); capCl[cl] = (Sum(k, xK[k, cl])
                                          <= p["uC"][cl] * Y["yC"][cl] + Sum(g, p["uCG"][cl, g] * Y["hC"][cl, g]))
    capRl = E("capRl", [r]); capRl[rl] = (Sum(c, xC[c, rl])
                                          <= p["uR"][rl] * Y["yR"][rl] + Sum(g, p["uRG"][rl, g] * Y["hR"][rl, g]))

    eqs = [carbon, jobs, balM, balD, balC, balR, dem, waste, reclim, capS, capMnl, techM,
           capDnl, capCnl, capRnl, techR, capO, capMl, capDl, capCl, capRl]
    return X, eqs, Z_VC + Z_SC + Z_TC


# dual variables of the DS: name -> (sign, domain keys)
DUALS = {
    "bN": ("negative", []), "bMu": ("positive", []),
    "eM": ("free", ["m"]), "eD": ("free", ["d"]), "eC": ("free", ["c"]), "eR": ("free", ["r"]),
    "eK": ("free", ["k"]), "fK": ("free", ["k"]), "fR": ("free", ["r"]),
    "fS": ("negative", ["s"]), "fM": ("negative", ["m"]), "fhM": ("negative", ["m", "t"]),
    "fD": ("negative", ["d"]), "fC": ("negative", ["c"]), "fhR": ("negative", ["r"]),
    "qRN": ("negative", ["r", "n"]), "qO": ("negative", ["o"]),
    "qM": ("negative", ["m"]), "qD": ("negative", ["d"]), "qC": ("negative", ["c"]), "qhR": ("negative", ["r"]),
}


def dual_objective(S, Par, Y, val):
    """Right-hand side of Eq. DS_obj / Eq. cut.

    val(name, *idx) returns the dual quantity: a DS variable (inside the DS)
    or a stored dual value of a given iteration (inside the Benders cut).
    Y holds y-bar parameters (DS) or MP binary variables (cut).
    """
    s, m, k, o, t, n, g, r = (S[x] for x in ["s", "m", "k", "o", "t", "n", "g", "r"])
    ml, mnl, dl, dnl, cl, cnl, rl, rnl = (S[x] for x in ["ml", "mnl", "dl", "dnl", "cl", "cnl", "rl", "rnl"])
    p = Par
    return (p["nabla"] * val("bN")
            + (p["mu"] - fixed_jobs_expr(S, Par, Y)) * val("bMu")
            + Sum(k, p["q"][k] * val("eK", k))
            + Sum(k, p["alpha"][k] * p["q"][k] * val("fK", k))
            + Sum(s, p["uS"][s] * val("fS", s))
            + Sum(mnl, p["uM"][mnl] * Y["yM"][mnl] * val("fM", mnl))
            + Sum((m, t), p["uMmax"][m] * Y["thM"][m, t] * val("fhM", m, t))
            + Sum(dnl, p["uD"][dnl] * Y["yD"][dnl] * val("fD", dnl))
            + Sum(cnl, p["uC"][cnl] * Y["yC"][cnl] * val("fC", cnl))
            + Sum(rnl, p["uR"][rnl] * Y["yR"][rnl] * val("fhR", rnl))
            + Sum((r, n), p["uRmax"][r] * Y["thR"][r, n] * val("qRN", r, n))
            + Sum(o, p["uO"][o] * val("qO", o))
            + Sum(ml, (p["uM"][ml] * Y["yM"][ml] + Sum(g, p["uMG"][ml, g] * Y["hM"][ml, g])) * val("qM", ml))
            + Sum(dl, (p["uD"][dl] * Y["yD"][dl] + Sum(g, p["uDG"][dl, g] * Y["hD"][dl, g])) * val("qD", dl))
            + Sum(cl, (p["uC"][cl] * Y["yC"][cl] + Sum(g, p["uCG"][cl, g] * Y["hC"][cl, g])) * val("qC", cl))
            + Sum(rl, (p["uR"][rl] * Y["yR"][rl] + Sum(g, p["uRG"][rl, g] * Y["hR"][rl, g])) * val("qhR", rl)))


def build_dual_subproblem(cont, S, Par, Ybar, tag, homogeneous=False):
    """DS (Eqs. DS_obj, DS_1-DS_13). With homogeneous=True the right-hand sides are 0
    and all duals are boxed in [-1, 1]: this is the extreme-ray LP used for feasibility cuts."""
    s, m, d, c, r, k, o, t, n = (S[x] for x in ["s", "m", "d", "c", "r", "k", "o", "t", "n"])
    ml, mnl, dl, dnl, cl, cnl, rl, rnl = (S[x] for x in ["ml", "mnl", "dl", "dnl", "cl", "cnl", "rl", "rnl"])
    p = Par
    U = {}
    for name, (sign, dm) in DUALS.items():
        U[name] = Variable(cont, f"{name}_{tag}", type=sign, domain=[S[x] for x in dm] or None)
        if homogeneous:
            U[name].lo[...] = 0 if sign == "positive" else -1
            U[name].up[...] = 0 if sign == "negative" else 1
    bN, bMu, eM, eD, eC, eR, eK, fK, fR, fS, fM, fhM, fD, fC, fhR, qRN, qO, qM, qD, qC, qhR = U.values()
    R = (lambda e: 0) if homogeneous else (lambda e: e)
    E = lambda name, dm: Equation(cont, f"{name}_{tag}", domain=dm)

    # x^S_sm  (DS_1, DS_2)
    ds1 = E("DS1", [s, m]); ds1[s, mnl] = (p["distSM"][s, mnl] * p["xiSM"][s, mnl] * bN + eM[mnl] + fS[s] + fM[mnl]
                                           <= R(p["pS"][s] + p["vM"][mnl] + p["distSM"][s, mnl] * p["gamSM"][s, mnl]))
    ds2 = E("DS2", [s, m]); ds2[s, ml] = (p["distSM"][s, ml] * p["xiSM"][s, ml] * bN + eM[ml] + fS[s] + qM[ml]
                                          <= R(p["pS"][s] + p["vM"][ml] + p["distSM"][s, ml] * p["gamSM"][s, ml]))
    # x^M_mtd (DS_3)
    ds3 = E("DS3", [m, t, d]); ds3[m, t, d] = ((p["etaM"][t] + p["distMD"][m, d] * p["xiMD"][m, d]) * bN
                                               + p["wM"][m] * bMu - eM[m] + eD[d] + fhM[m, t]
                                               <= R(p["distMD"][m, d] * p["gamMD"][m, d]))
    # x^D_dk  (DS_4, DS_5)
    ds4 = E("DS4", [d, k]); ds4[dnl, k] = (p["distDK"][dnl, k] * p["xiDK"][dnl, k] * bN + p["wD"][dnl] * bMu
                                           - eD[dnl] + eK[k] + fD[dnl]
                                           <= R(p["vD"][dnl] + p["distDK"][dnl, k] * p["gamDK"][dnl, k]))
    ds5 = E("DS5", [d, k]); ds5[dl, k] = (p["distDK"][dl, k] * p["xiDK"][dl, k] * bN + p["wD"][dl] * bMu
                                          - eD[dl] + eK[k] + qD[dl]
                                          <= R(p["vD"][dl] + p["distDK"][dl, k] * p["gamDK"][dl, k]))
    # eps_k   (DS_6)
    ds6 = E("DS6", [k]); ds6[k] = eK[k] + p["alpha"][k] * fK[k] <= R(p["beta"])
    # x^K_kc  (DS_7, DS_8)
    ds7 = E("DS7", [k, c]); ds7[k, cnl] = (p["distKC"][k, cnl] * p["xiKC"][k, cnl] * bN + p["lC"][cnl] * eC[cnl]
                                           + fK[k] + fC[cnl]
                                           <= R(p["vC"][cnl] + p["distKC"][k, cnl] * p["gamKC"][k, cnl]))
    ds8 = E("DS8", [k, c]); ds8[k, cl] = (p["distKC"][k, cl] * p["xiKC"][k, cl] * bN + p["lC"][cl] * eC[cl]
                                          + fK[k] + qC[cl]
                                          <= R(p["vC"][cl] + p["distKC"][k, cl] * p["gamKC"][k, cl]))
    # x^C_cr  (DS_9, DS_10)
    ds9 = E("DS9", [c, r]); ds9[c, rnl] = (p["distCR"][c, rnl] * p["xiCR"][c, rnl] * bN
                                           + p["wC"][c] / p["lC"][c] * bMu - eC[c] + eR[rnl]
                                           - p["lR"][rnl] * fR[rnl] + fhR[rnl]
                                           <= R(p["distCR"][c, rnl] * p["gamCR"][c, rnl]))
    ds10 = E("DS10", [c, r]); ds10[c, rl] = (p["distCR"][c, rl] * p["xiCR"][c, rl] * bN
                                             + p["wC"][c] / p["lC"][c] * bMu - eC[c] + eR[rl]
                                             - p["lR"][rl] * fR[rl] + qhR[rl]
                                             <= R(p["distCR"][c, rl] * p["gamCR"][c, rl]))
    # x^R_rnm (DS_11, DS_12)
    ds11 = E("DS11", [r, n, m]); ds11[r, n, mnl] = (
        (p["etaR"][n] + p["distRM"][r, mnl] * p["xiRM"][r, mnl]) * bN + p["wR"][r] * bMu
        + eM[mnl] - eR[r] + fR[r] + fM[mnl] + qRN[r, n]
        <= R(p["vbarM"][mnl] + p["vR"][r] + p["distRM"][r, mnl] * p["gamRM"][r, mnl]))
    ds12 = E("DS12", [r, n, m]); ds12[r, n, ml] = (
        (p["etaR"][n] + p["distRM"][r, ml] * p["xiRM"][r, ml]) * bN + p["wR"][r] * bMu
        + eM[ml] - eR[r] + fR[r] + qRN[r, n] + qM[ml]
        <= R(p["vbarM"][ml] + p["vR"][r] + p["distRM"][r, ml] * p["gamRM"][r, ml]))
    # x^O_rno (DS_13)
    ds13 = E("DS13", [r, n, o]); ds13[r, n, o] = (
        (p["etaR"][n] + p["distRO"][r, o] * p["xiRO"][r, o]) * bN + p["wR"][r] * bMu
        - eR[r] + qRN[r, n] + qO[o]
        <= R(p["vR"][r] - p["pO"][r] + p["distRO"][r, o] * p["gamRO"][r, o]))

    val = lambda name, *idx: U[name][_ix(idx)] if idx else U[name]
    model = Model(cont, name=f"DS_{tag}", problem="LP", sense=Sense.MAX,
                  equations=[ds1, ds2, ds3, ds4, ds5, ds6, ds7, ds8, ds9, ds10, ds11, ds12, ds13],
                  objective=dual_objective(S, Par, Ybar, val))
    return U, model


# =============================================================================
# 4. BENDERS ALGORITHM (Algorithm 1)
# =============================================================================
class BendersR:
    def __init__(self, data, solver="CPLEX", time_limit=3600.0, tol=1e-6, max_iter=500, verbose=True):
        self.solver, self.time_limit, self.tol, self.max_iter = solver, time_limit, tol, max_iter
        self.verbose = verbose
        self.cont, self.S, self.Par, self.Ybar = build_container(data, max_iter)
        self._build_master()
        self.Uds, self.DS = build_dual_subproblem(self.cont, self.S, self.Par, self.Ybar, "ds")
        self.Uray, self.RAY = build_dual_subproblem(self.cont, self.S, self.Par, self.Ybar, "ray", homogeneous=True)
        self._store = {name: [] for name in DUALS}
        self._cuts, self._ctype = [], []

    # ---------------- master problem --------------------------------------
    def _build_master(self):
        cont, S, Par = self.cont, self.S, self.Par
        m, d, c, r, t, n, g, it, cs = (S[x] for x in ["m", "d", "c", "r", "t", "n", "g", "it", "cs"])
        ml, dl, cl, rl = S["ml"], S["dl"], S["cl"], S["rl"]
        B = lambda name, dm: Variable(cont, name, type="binary", domain=dm)
        self.Y = Y = {"yM": B("yM", [m]), "yD": B("yD", [d]), "yC": B("yC", [c]), "yR": B("yR", [r]),
                      "hM": B("hM", [m, g]), "hD": B("hD", [d, g]), "hC": B("hC", [c, g]), "hR": B("hR", [r, g]),
                      "thM": B("thM", [m, t]), "thR": B("thR", [r, n])}
        self.phi = Variable(cont, "phi", description="varphi^DS")
        # phi >= 0 as in the paper is valid only if the PS cost cannot be negative.
        # Secondary-market revenue can make it negative, so use a valid lower bound.
        rev = Par["uO"].records["value"].sum() * Par["pO"].records["value"].max()
        self.phi.lo[...] = min(0.0, -float(rev))

        techM = Equation(cont, "mp_techM", domain=[m]); techM[m] = Sum(t, Y["thM"][m, t]) == Y["yM"][m]
        techR = Equation(cont, "mp_techR", domain=[r]); techR[r] = Sum(n, Y["thR"][r, n]) == Y["yR"][r]
        selM = Equation(cont, "mp_selM", domain=[m]); selM[ml] = Sum(g, Y["hM"][ml, g]) == Y["yM"][ml]
        selD = Equation(cont, "mp_selD", domain=[d]); selD[dl] = Sum(g, Y["hD"][dl, g]) == Y["yD"][dl]
        selC = Equation(cont, "mp_selC", domain=[c]); selC[cl] = Sum(g, Y["hC"][cl, g]) == Y["yC"][cl]
        selR = Equation(cont, "mp_selR", domain=[r]); selR[rl] = Sum(g, Y["hR"][rl, g]) == Y["yR"][rl]
        self.mp_logic = [techM, techR, selM, selD, selC, selR]

        # stored dual values per iteration: cut_<name>(it, ...)
        self.D = {name: Parameter(cont, f"cut_{name}", domain=[it] + [S[x] for x in dm])
                  for name, (_, dm) in DUALS.items()}
        self.ctype = Parameter(cont, "ctype", domain=[it], description="1 optimality cut, 0 feasibility cut")
        val = lambda name, *idx: self.D[name][_ix((it,) + idx)]
        cut = Equation(cont, "benders_cut", domain=[it])
        cut[it].where[cs[it]] = self.phi * self.ctype[it] >= dual_objective(S, Par, Y, val)   # Eq. cut

        self.fixed_cost = fixed_cost_expr(S, Par, Y)
        self.MP = Model(cont, name="MP", problem="MIP", sense=Sense.MIN,
                        equations=self.mp_logic + [cut], objective=self.fixed_cost + self.phi)

    # ---------------- helpers ---------------------------------------------
    def _opts(self, t_left):
        return Options(time_limit=max(1.0, t_left), relative_optimality_gap=0.0, absolute_optimality_gap=0.0)

    def _fix_binaries(self):
        """y-bar <- rounded MP solution."""
        S, Y, Yb = self.S, self.Y, self.Ybar
        for key, idx in [("yM", ["m"]), ("yD", ["d"]), ("yC", ["c"]), ("yR", ["r"]),
                         ("hM", ["m", "g"]), ("hD", ["d", "g"]), ("hC", ["c", "g"]), ("hR", ["r", "g"]),
                         ("thM", ["m", "t"]), ("thR", ["r", "n"])]:
            ix = _ix(tuple(S[x] for x in idx))
            Yb[key][ix] = 0
            Yb[key][ix].where[Y[key].l[ix] > 0.5] = 1

    def _snapshot(self):
        """Current y-bar as a hashable object (for the incumbent / repeat detection)."""
        out = []
        for key in sorted(self.Ybar):
            rec = self.Ybar[key].records
            if rec is not None and not rec.empty:
                out += [(key,) + tuple(map(str, row[:-1])) for row in rec.itertuples(index=False) if row[-1] > 0.5]
        return tuple(sorted(out))

    def _add_cut(self, U, label, is_opt):
        """Store the dual vector U (DS solution or ray) as Benders cut 'label'."""
        for name in DUALS:
            var, dim = U[name], len(DUALS[name][1])
            if dim == 0:
                v = var.toValue()
                if abs(v) > 1e-12:
                    self._store[name].append(pd.DataFrame({"it": [label], "value": [v]}))
            else:
                rec = var.records
                if rec is None or rec.empty:
                    continue
                df = rec.iloc[:, :dim].astype(str).copy()
                df.insert(0, "it", label)
                df["value"] = rec["level"].to_numpy()
                df = df[df["value"].abs() > 1e-12]
                if not df.empty:
                    self._store[name].append(df)
            if self._store[name]:
                self.D[name].setRecords(pd.concat(self._store[name], ignore_index=True))
        self._cuts.append(label)
        self._ctype.append((label, 1.0 if is_opt else 0.0))
        self.S["cs"].setRecords(self._cuts)
        self.ctype.setRecords(pd.DataFrame(self._ctype, columns=["it", "value"]))

    def _log(self, *a):
        if self.verbose:
            print(*a, flush=True)

    # ---------------- main loop -------------------------------------------
    def solve(self):
        t0 = time.time()
        left = lambda: self.time_limit - (time.time() - t0)
        hist = []

        # Step 1: initial MP without cuts (Section initial_sol)
        self.MP.solve(solver=self.solver, options=self._opts(left()))
        if self.MP.status not in OPTIMAL and self.MP.status != ModelStatus.Integer:
            raise RuntimeError(f"Initial MP not solved: {self.MP.status}")
        LB, UB = self.MP.objective_value, float("inf")
        fixed_val = LB - self.phi.toValue()
        self._fix_binaries()
        best = None
        self._log(f"{'it':>4} {'cut':>5} {'UB_it':>14} {'UB':>14} {'LB':>14} {'gap%':>9} {'time':>8}")
        self._log(f"{0:>4} {'-':>5} {'-':>14} {'-':>14} {LB:14.2f} {'-':>9} {time.time() - t0:8.1f}")

        for itn in range(1, self.max_iter + 1):
            if left() <= 0:
                break
            label = f"it{itn}"

            # Step: solve DS for fixed binaries
            self.DS.solve(solver=self.solver, options=self._opts(left()))
            if self.DS.status in OPTIMAL:
                UB_it = fixed_val + self.DS.objective_value           # PS value + fixed costs
                if UB_it < UB:
                    UB, best = UB_it, self._snapshot()
                    self._best_records = {k: v.records.copy() if v.records is not None else None
                                          for k, v in self.Ybar.items()}
                self._add_cut(self.Uds, label, is_opt=True)            # optimality cut
                ctype = "opt"
            else:
                # DS unbounded (PS infeasible) -> extreme ray -> feasibility cut
                self.RAY.solve(solver=self.solver, options=self._opts(left()))
                if self.RAY.status not in OPTIMAL or self.RAY.objective_value <= 1e-7:
                    raise RuntimeError(f"DS status {self.DS.status}, no improving ray found "
                                       f"(ray obj = {self.RAY.objective_value}).")
                UB_it = float("inf")
                self._add_cut(self.Uray, label, is_opt=False)
                ctype = "feas"

            # Step: solve updated MP -> new LB, new binaries
            self.MP.solve(solver=self.solver, options=self._opts(left()))
            if self.MP.status not in OPTIMAL and self.MP.status != ModelStatus.Integer:
                if self.MP.status in (ModelStatus.InfeasibleGlobal, ModelStatus.InfeasibleLocal,
                                      ModelStatus.IntegerInfeasible):
                    raise RuntimeError("MP infeasible: Problem R has no feasible solution.")
                self._log(f"MP stopped with status {self.MP.status}")
                break
            # Eq. LB (if the MP hit its time limit, its best bound is still a valid LB)
            LB_it = (self.MP.objective_value if self.MP.status in OPTIMAL
                     else self.MP.objective_estimation)
            LB = max(LB, LB_it)
            fixed_val = self.MP.objective_value - self.phi.toValue()
            self._fix_binaries()

            gap = (UB - LB) / max(abs(UB), 1e-9) if UB < float("inf") else float("inf")
            hist.append(dict(iteration=itn, cut=ctype, UB_it=UB_it, UB=UB, LB=LB, gap=gap,
                             time=time.time() - t0))
            self._log(f"{itn:>4} {ctype:>5} {UB_it:14.2f} {UB:14.2f} {LB:14.2f} "
                      f"{100 * gap:9.4f} {time.time() - t0:8.1f}")
            if gap <= self.tol:
                break

        self.history = pd.DataFrame(hist)
        self.UB, self.LB, self.cpu = UB, LB, time.time() - t0
        if best is None:
            raise RuntimeError("No feasible solution found within the limits.")
        # restore the incumbent binaries into y-bar
        for k, rec in self._best_records.items():
            if rec is not None:
                self.Ybar[k].setRecords(rec)
            else:
                self.Ybar[k][...] = 0
        return UB, LB

    # ---------------- recover flows of the best solution -----------------
    def recover_primal(self):
        X, eqs, opcost = build_flow_block(self.cont, self.S, self.Par, self.Ybar, "ps")
        ps = Model(self.cont, name="PS", problem="LP", sense=Sense.MIN, equations=eqs, objective=opcost)
        ps.solve(solver=self.solver)
        fixed = fixed_cost_expr(self.S, self.Par, self.Ybar)
        tmp = Parameter(self.cont, "fixed_best"); tmp[...] = fixed
        self.ps_value, self.fixed_value = ps.objective_value, tmp.toValue()
        self.X = X
        return X

    def design_report(self):
        rows = []
        for key, rec in self._best_records.items():
            if rec is None:
                continue
            for row in rec.itertuples(index=False):
                if row[-1] > 0.5:
                    rows.append({"decision": key, "index": ",".join(map(str, row[:-1]))})
        return pd.DataFrame(rows)


# =============================================================================
# 5. OPTIONAL: Problem R solved directly as one MIP (for validation)
# =============================================================================
def solve_full_mip(bd: BendersR, time_limit=3600.0):
    X, eqs, opcost = build_flow_block(bd.cont, bd.S, bd.Par, bd.Y, "mip")
    full = Model(bd.cont, name="ProblemR", problem="MIP", sense=Sense.MIN,
                 equations=bd.mp_logic + eqs, objective=bd.fixed_cost + opcost)
    t0 = time.time()
    full.solve(solver=bd.solver, options=Options(time_limit=time_limit, relative_optimality_gap=0.0))
    return full.objective_value, full.status, time.time() - t0


# =============================================================================
# 6. MAIN
# =============================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solver", default="CPLEX", help="LP/MIP solver, e.g. CPLEX, GUROBI, HIGHS")
    ap.add_argument("--time-limit", type=float, default=3600.0)
    ap.add_argument("--tol", type=float, default=1e-6, help="relative gap (UB-LB)/UB to stop")
    ap.add_argument("--max-iter", type=int, default=500)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--compare-mip", action="store_true", help="also solve Problem R directly")
    args = ap.parse_args()

    data = generate_data(seed=args.seed)
    bd = BendersR(data, solver=args.solver, time_limit=args.time_limit, tol=args.tol, max_iter=args.max_iter)
    UB, LB = bd.solve()
    bd.recover_primal()

    print("\n================ Benders decomposition ================")
    print(f"UB (best solution) : {UB:,.2f}")
    print(f"LB                 : {LB:,.2f}")
    print(f"Gap                : {100 * (UB - LB) / max(abs(UB), 1e-9):.4f}%")
    print(f"Iterations         : {len(bd.history)}   CPU: {bd.cpu:.1f}s")
    print(f"Check: fixed {bd.fixed_value:,.2f} + PS {bd.ps_value:,.2f} = {bd.fixed_value + bd.ps_value:,.2f}")
    print("\nStrategic decisions of the best solution:")
    print(bd.design_report().to_string(index=False))
    eps = bd.X["eps"].records
    if eps is not None and not eps.empty:
        print(f"\nTotal shortage: {eps['level'].sum():,.2f}")

    bd.history.to_csv("benders_history.csv", index=False)
    bd.design_report().to_csv("benders_design.csv", index=False)
    for name, var in bd.X.items():
        if var.records is not None:
            rec = var.records[var.records["level"].abs() > 1e-6]
            rec.to_csv(f"flow_{name}.csv", index=False)

    if args.compare_mip:
        z, st, cpu = solve_full_mip(bd, args.time_limit)
        print("\n================ Direct MIP (Problem R) ================")
        print(f"Objective: {z:,.2f}   status: {st}   CPU: {cpu:.1f}s")
        print(f"Difference vs Benders UB: {abs(z - UB):.6f}")


if __name__ == "__main__":
    main()
