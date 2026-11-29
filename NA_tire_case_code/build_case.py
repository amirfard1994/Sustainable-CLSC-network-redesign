"""Build the North American tire CLSC case study for Problem R.

Units used throughout
  flows       : thousand passenger-tire equivalents (kPTE); 1 PTE = 25 lb (11.3 kg)
  money       : thousand US dollars ($k)  ->  a unit cost in $k/kPTE equals $/PTE
  distance    : road km (great-circle x 1.25 circuity)
  emissions   : tonnes CO2 (factors in kg/PTE = t/kPTE)
  jobs        : full-time positions
All fixed (opening, closing, capacity, technology) costs are annualised with a
capital recovery factor (8 %, 20 years), because Problem R describes one
representative year of steady-state operation.
"""
import json
import numpy as np
import pandas as pd

RNG = np.random.default_rng(2026)
CRF = 0.08 * 1.08 ** 20 / (1.08 ** 20 - 1)          # 0.10185
CIRCUITY = 1.25

# ---------------------------------------------------------------- nodes
# (name, lat, lon, country, extra...)
SUPPLIERS = [  # name, lat, lon, cc, price $/PTE, capacity M PTE/yr, role
    ('Houston TX', 29.76, -95.37, 'US', 26.0, 120, 'synthetic rubber, carbon black'),
    ('Lake Charles LA', 30.23, -93.22, 'US', 26.3, 60, 'synthetic rubber, carbon black'),
    ('Savannah GA', 32.08, -81.09, 'US', 26.5, 70, 'natural rubber import port'),
    ('Charleston SC', 32.78, -79.93, 'US', 26.6, 50, 'natural rubber import port'),
    ('Wilmington DE', 39.74, -75.55, 'US', 26.8, 60, 'natural rubber import port'),
    ('Akron OH', 41.08, -81.52, 'US', 27.5, 40, 'chemicals, compounds'),
    ('Long Beach CA', 33.77, -118.19, 'US', 26.7, 40, 'natural rubber import port'),
    ('Sarnia ON', 42.97, -82.40, 'CA', 27.0, 40, 'synthetic rubber'),
    ('Altamira TAM', 22.39, -97.94, 'MX', 25.8, 50, 'synthetic rubber, port'),
]

# Existing manufacturing clusters: name, lat, lon, cc, capacity (M PTE/yr)
MFG_EXIST = [
    ('Upstate SC cluster (Greenville)', 34.85, -82.39, 'US', 45),
    ('North Georgia cluster (Dalton)', 34.77, -84.97, 'US', 15),
    ('Middle Tennessee cluster (Clarksville)', 36.53, -87.36, 'US', 30),
    ('NW Ohio cluster (Findlay)', 41.04, -83.65, 'US', 15),
    ('Southern Illinois (Mt. Vernon)', 38.32, -88.90, 'US', 12),
    ('Oklahoma (Lawton)', 34.60, -98.39, 'US', 22),
    ('Mississippi–Alabama (Tupelo)', 34.26, -88.70, 'US', 22),
    ('NC–VA cluster (Wilson)', 35.72, -77.92, 'US', 40),
    ('Ontario–Quebec (Napanee)', 44.25, -76.95, 'CA', 12),
    ('Nova Scotia (Truro)', 45.36, -63.28, 'CA', 14),
    ('Bajio (Silao)', 20.94, -101.43, 'MX', 16),
    ('San Luis Potosi', 22.15, -100.98, 'MX', 18),
]
MFG_CAND = [  # name, lat, lon, cc, capacity
    ('Saltillo COA', 25.42, -101.00, 'MX', 10),
    ('Monterrey NL', 25.69, -100.32, 'MX', 10),
    ('Tulsa OK', 36.15, -95.99, 'US', 10),
    ('Savannah GA region', 32.20, -81.40, 'US', 12),
    ('Dallas–Fort Worth TX', 32.90, -97.04, 'US', 12),
    ('Phoenix AZ', 33.45, -112.07, 'US', 10),
    ('Bowling Green KY', 36.99, -86.44, 'US', 10),
    ('London ON', 42.98, -81.25, 'CA', 8),
]

DC_EXIST = [
    ('Atlanta GA (McDonough)', 33.45, -84.15, 'US', 40), ('Blakeslee PA', 41.09, -75.60, 'US', 45),
    ('Dallas–Fort Worth TX', 32.98, -97.32, 'US', 40), ('Chicago IL', 41.81, -87.83, 'US', 35),
    ('Riverside CA', 33.95, -117.40, 'US', 40), ('Salt Lake City UT', 40.76, -111.89, 'US', 15),
    ('Memphis TN', 35.15, -90.05, 'US', 30), ('Toronto ON', 43.65, -79.38, 'CA', 25),
    ('Mexico City', 19.43, -99.13, 'MX', 20), ('Monterrey NL', 25.69, -100.32, 'MX', 10),
]
DC_CAND = [
    ('Orlando FL', 28.54, -81.38, 'US', 30), ('Houston TX', 29.76, -95.37, 'US', 30),
    ('Phoenix AZ', 33.45, -112.07, 'US', 30), ('Denver CO', 39.74, -104.99, 'US', 25),
    ('Tacoma WA', 47.25, -122.44, 'US', 30), ('Kansas City MO', 39.10, -94.58, 'US', 30),
    ('Columbus OH', 39.96, -83.00, 'US', 30), ('Montreal QC', 45.50, -73.57, 'CA', 25),
    ('Calgary AB', 51.05, -114.07, 'CA', 15), ('Guadalajara JAL', 20.67, -103.35, 'MX', 20),
]

COL_EXIST = [
    ('Atlanta GA', 33.75, -84.39, 'US', 35), ('Chicago IL', 41.88, -87.63, 'US', 35),
    ('Dallas TX', 32.78, -96.80, 'US', 30), ('Los Angeles CA', 34.05, -118.24, 'US', 35),
    ('Columbus OH', 39.96, -83.00, 'US', 25), ('Newark NJ', 40.74, -74.17, 'US', 30),
    ('Toronto ON', 43.65, -79.38, 'CA', 25), ('Montreal QC', 45.50, -73.57, 'CA', 15),
    ('Mexico City', 19.43, -99.13, 'MX', 5),
]
COL_CAND = [
    ('Orlando FL', 28.54, -81.38, 'US', 25), ('Houston TX', 29.76, -95.37, 'US', 25),
    ('Phoenix AZ', 33.45, -112.07, 'US', 25), ('Denver CO', 39.74, -104.99, 'US', 25),
    ('Seattle WA', 47.61, -122.33, 'US', 25), ('Minneapolis MN', 44.98, -93.27, 'US', 25),
    ('Kansas City MO', 39.10, -94.58, 'US', 25), ('Charlotte NC', 35.23, -80.84, 'US', 25),
    ('Nashville TN', 36.16, -86.78, 'US', 25), ('Edmonton AB', 53.55, -113.49, 'CA', 15),
    ('Monterrey NL', 25.69, -100.32, 'MX', 15), ('Guadalajara JAL', 20.67, -103.35, 'MX', 15),
]

# Recycling: name, lat, lon, cc, capacity, product ('crumb'/'tdf')
REC_EXIST = [
    ('Columbus OH', 39.88, -83.09, 'US', 25, 'crumb'), ('Cameron NC', 35.33, -79.25, 'US', 22, 'crumb'),
    ('Phoenix AZ', 33.40, -112.10, 'US', 18, 'crumb'), ('Los Angeles CA', 33.90, -118.22, 'US', 30, 'crumb'),
    ('Delta BC', 49.09, -123.06, 'CA', 10, 'crumb'), ('Brantford ON', 43.14, -80.26, 'CA', 20, 'crumb'),
    ('Atlanta GA', 33.65, -84.42, 'US', 25, 'tdf'), ('Baltimore MD', 39.29, -76.61, 'US', 20, 'tdf'),
    ('Monterrey NL', 25.75, -100.25, 'MX', 4, 'tdf'),
]
REC_CAND = [
    ('Mobile AL', 30.69, -88.04, 'US', 20, 'tdf'), ('Houston TX', 29.70, -95.30, 'US', 20, 'tdf'),
    ('Chicago IL', 41.75, -87.70, 'US', 20, 'crumb'), ('Kansas City MO', 39.05, -94.60, 'US', 20, 'tdf'),
    ('Denver CO', 39.70, -104.95, 'US', 20, 'crumb'), ('Montreal QC', 45.55, -73.60, 'CA', 20, 'crumb'),
    ('Jacksonville FL', 30.33, -81.66, 'US', 20, 'crumb'), ('Guadalajara JAL', 20.60, -103.40, 'MX', 12, 'tdf'),
    ('Mexico City', 19.50, -99.20, 'MX', 12, 'tdf'),
]

SECONDARY = [  # name, lat, lon, cc, capacity M PTE/yr, main use
    ('Midlothian TX cement kilns', 32.48, -96.99, 'US', 40, 'TDF'),
    ('Phoenix AZ asphalt rubber', 33.45, -112.07, 'US', 20, 'rubberized asphalt'),
    ('Southern California RAC & molded goods', 34.00, -117.80, 'US', 35, 'ground rubber'),
    ('Alabama pulp & paper / cement', 33.52, -86.80, 'US', 40, 'TDF'),
    ('Florida RAC & cement', 28.00, -82.46, 'US', 15, 'mixed'),
    ('Missouri cement kilns', 37.98, -90.04, 'US', 40, 'TDF'),
    ('Lehigh Valley PA cement & molded goods', 40.60, -75.47, 'US', 35, 'mixed'),
    ('Ontario–Quebec molded products', 43.70, -79.40, 'CA', 25, 'ground rubber'),
    ('Nuevo Leon cement co-processing', 25.69, -100.32, 'MX', 30, 'TDF'),
    ('Pacific Northwest (WA/BC)', 47.61, -122.33, 'US', 15, 'mixed'),
]

# Markets: name, lat, lon, cc, population (millions)
MARKETS = [
    ('New England (Boston)', 42.36, -71.06, 'US', 15.40), ('New York', 40.71, -74.01, 'US', 19.87),
    ('New Jersey', 40.22, -74.76, 'US', 9.50), ('Pennsylvania', 40.27, -76.88, 'US', 13.08),
    ('MD–DE–DC', 39.29, -76.61, 'US', 8.01), ('Virginia', 37.54, -77.44, 'US', 8.81),
    ('KY–WV', 38.04, -84.50, 'US', 6.36), ('North Carolina', 35.78, -78.64, 'US', 11.05),
    ('South Carolina', 34.00, -81.03, 'US', 5.48), ('Georgia', 33.75, -84.39, 'US', 11.18),
    ('Florida', 28.54, -81.38, 'US', 23.37), ('AL–MS', 33.52, -86.80, 'US', 8.10),
    ('Tennessee', 36.16, -86.78, 'US', 7.23), ('Ohio', 39.96, -83.00, 'US', 11.88),
    ('Michigan', 42.33, -83.05, 'US', 10.14), ('Indiana', 39.77, -86.16, 'US', 6.92),
    ('Illinois', 41.88, -87.63, 'US', 12.71), ('Wisconsin', 43.04, -87.91, 'US', 5.96),
    ('MN–ND–SD', 44.98, -93.27, 'US', 7.51), ('IA–NE', 41.59, -93.62, 'US', 5.25),
    ('MO–KS', 39.10, -94.58, 'US', 9.22), ('Louisiana', 29.95, -90.07, 'US', 4.60),
    ('AR–OK', 36.15, -95.99, 'US', 7.19), ('North Texas (Dallas)', 32.78, -96.80, 'US', 12.50),
    ('Houston', 29.76, -95.37, 'US', 11.00), ('Central Texas (San Antonio)', 29.42, -98.49, 'US', 7.79),
    ('CO–WY', 39.74, -104.99, 'US', 6.55), ('Arizona', 33.45, -112.07, 'US', 7.58),
    ('New Mexico', 35.08, -106.65, 'US', 2.13), ('UT–ID–MT', 40.76, -111.89, 'US', 6.64),
    ('Nevada', 36.17, -115.14, 'US', 3.27), ('Southern California', 34.05, -118.24, 'US', 23.50),
    ('Northern California', 37.77, -122.42, 'US', 15.93), ('Washington–Alaska', 47.61, -122.33, 'US', 8.70),
    ('Oregon', 45.52, -122.68, 'US', 4.27),
    ('British Columbia', 49.28, -123.12, 'CA', 5.70), ('Alberta', 51.05, -114.07, 'CA', 4.96),
    ('Saskatchewan–Manitoba', 49.90, -97.14, 'CA', 2.74), ('Ontario', 43.65, -79.38, 'CA', 16.26),
    ('Quebec', 45.50, -73.57, 'CA', 9.06), ('Atlantic Canada', 44.65, -63.58, 'CA', 2.67),
    ('Valle de Mexico', 19.43, -99.13, 'MX', 26.20), ('West (Guadalajara)', 20.67, -103.35, 'MX', 14.90),
    ('Bajio (Leon)', 21.12, -101.68, 'MX', 14.40), ('Northeast (Monterrey)', 25.69, -100.32, 'MX', 12.40),
    ('Baja California (Tijuana)', 32.51, -117.04, 'MX', 4.60), ('Sonora–Sinaloa', 29.07, -110.96, 'MX', 5.90),
    ('Chihuahua–Durango', 28.63, -106.07, 'MX', 5.50), ('Puebla–Central', 19.04, -98.21, 'MX', 13.00),
    ('Veracruz', 19.17, -96.13, 'MX', 8.10), ('Guerrero–Oaxaca', 17.07, -96.73, 'MX', 7.60),
    ('Southeast (Merida)', 20.97, -89.62, 'MX', 13.00),
]

# ------------------------------------------------------- country totals
# Annual demand in million PTE (see report, Table of sources)
#   US : 336.3 M tires (USTMA 2025); medium truck ~29.8 M (OE 4.6 + repl. 25.2) at 4 PTE each
#   CA : ~35 M PTE (350,000 t of tires discarded per year)
#   MX : ~37-40 M scrap tires/yr; 45 M PTE including truck tires
US_UNITS, US_TRUCK = 336.3, 29.8
DEMAND_MPTE = {'US': (US_UNITS - US_TRUCK) + 4 * US_TRUCK, 'CA': 35.0, 'MX': 45.0}
ALPHA = {'US': 0.79, 'CA': 0.97, 'MX': 0.10}        # EOL tires entering managed collection
LC = {'US': 0.90, 'CA': 0.90, 'MX': 0.85}            # share of collected tires fit for processing
LR = 0.18                                            # high-quality share returned to manufacturing

# ----------------------------------------------------------- economics
RAW_PER_PTE = 26.0          # $/PTE, ~11.3 kg x ~$2.3/kg blended compound
VM = {'US': 23.0, 'CA': 23.5, 'MX': 17.0}             # conversion cost $/PTE
RETREAD_EXTRA = 3.0                                   # vbar_m = v_m + 3
VD = {'US': 2.5, 'CA': 2.6, 'MX': 1.8}
VC = {'US': 1.2, 'CA': 1.3, 'MX': 0.8}
VR = {'crumb': 2.3, 'tdf': 1.0}
PRO = {'crumb': 2.2, 'tdf': 0.9}                      # revenue $/PTE from secondary markets
# capex per PTE of annual capacity ($/PTE-yr)
CAPEX_GREEN = {'US': 160.0, 'CA': 160.0, 'MX': 76.0}  # e.g. ATW Tulsa $686M/4.3M; Yokohama Saltillo $380M/5M
CAPEX_BROWN = {'US': 120.0, 'CA': 120.0, 'MX': 60.0}
OVERHEAD_M = {'US': 3.5, 'CA': 3.5, 'MX': 2.5}        # fixed overhead $/PTE-capacity/yr
EXPANSION = [0.0, 0.15, 0.30, 0.50]                   # capacity configurations g

# truck economics: ATRI 2025 truckload $2.21/mile; 15 % empty miles
TL_PER_KM = 2.21 / 1.609344 * 1.15                    # $/loaded km
LOAD_TIRES = 1000                                     # PTE per trailer (finished or whole scrap)
LOAD_DENSE = 1770                                     # PTE-equivalent per 20 t dense load
CO2_PER_KM = 10.21 / (1.609344 * 7.7) * 1.15          # kg CO2 per loaded km (10.21 kg/gal, 7.7 mpg)

# manufacturing / recycling technologies (annualised cost $k, emissions kg/PTE)
MFG_TECH = [('Conventional (gas boilers, grid power)', 0.0, 7.5),
            ('Efficiency upgrade (heat recovery, electric curing)', 6000.0, 5.6),
            ('Low-carbon (renewable power, electrified steam)', 15000.0, 2.6)]
REC_TECH = [('Grid-powered ambient grinding', 0.0, 0.66),
            ('High-efficiency grinding + on-site solar', 600.0, 0.40),
            ('Renewable-powered processing', 1500.0, 0.10)]

# jobs
JOBS = dict(jm=150, wm={'US': 0.12, 'CA': 0.12, 'MX': 0.15},
            jd=30, wd=0.004, jc=12, wc=0.003, jr=20, wr=0.008)


def hav(a, b):
    la1, lo1, la2, lo2 = map(np.radians, (a[0], a[1], b[0], b[1]))
    h = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * np.arcsin(np.sqrt(h))


def dist(A, B):
    return np.array([[max(CIRCUITY * hav(a[1:3], b[1:3]), 30.0) for b in B] for a in A])


def lane(A, B, base):
    """Per PTE-km rate with +-10 % lane noise and +15 % for cross-border lanes."""
    m = np.empty((len(A), len(B)))
    for i, a in enumerate(A):
        for j, b in enumerate(B):
            m[i, j] = base * RNG.uniform(0.9, 1.1) * (1.15 if a[3] != b[3] else 1.0)
    return m


def build(beta=70.0):
    M = MFG_EXIST + MFG_CAND; D = DC_EXIST + DC_CAND; C = COL_EXIST + COL_CAND; R = REC_EXIST + REC_CAND
    S, O, K = SUPPLIERS, SECONDARY, MARKETS
    P = {}
    P['dis_sm'] = dist(S, M); P['dis_md'] = dist(M, D); P['dis_dk'] = dist(D, K)
    P['dis_kc'] = dist(K, C); P['dis_cr'] = dist(C, R); P['dis_rm'] = dist(R, M); P['dis_ro'] = dist(R, O)
    tl_fin, tl_dense, tl_mid = TL_PER_KM / LOAD_TIRES, TL_PER_KM / LOAD_DENSE, TL_PER_KM / 1300
    co_fin, co_dense, co_mid = CO2_PER_KM / LOAD_TIRES, CO2_PER_KM / LOAD_DENSE, CO2_PER_KM / 1300
    P['tr_sm'] = lane(S, M, tl_dense); P['tr_md'] = lane(M, D, tl_fin); P['tr_dk'] = lane(D, K, tl_fin)
    P['tr_kc'] = lane(K, C, tl_fin); P['tr_cr'] = lane(C, R, tl_fin); P['tr_rm'] = lane(R, M, tl_mid)
    P['tr_ro'] = lane(R, O, tl_dense)
    for key, fac in [('cr_sm', co_dense), ('cr_md', co_fin), ('cr_dk', co_fin), ('cr_kc', co_fin),
                     ('cr_cr', co_fin), ('cr_rm', co_mid), ('cr_ro', co_dense)]:
        src = {'sm': (S, M), 'md': (M, D), 'dk': (D, K), 'kc': (K, C), 'cr': (C, R), 'rm': (R, M), 'ro': (R, O)}[key[3:]]
        P[key] = np.full((len(src[0]), len(src[1])), fac)

    # demand by population share within country
    pops = {}
    for k in K:
        pops[k[3]] = pops.get(k[3], 0) + k[4]
    P['q_k'] = np.array([DEMAND_MPTE[k[3]] * 1000 * k[4] / pops[k[3]] for k in K])
    P['alpha'] = np.array([ALPHA[k[3]] for k in K])

    ML, DL, CL, RL = len(MFG_EXIST), len(DC_EXIST), len(COL_EXIST), len(REC_EXIST)
    G = len(EXPANSION)
    # ---- manufacturing
    um = np.array([m[4] * 1000.0 for m in M])
    jobs_at_cap = lambda m, cap: JOBS['jm'] + JOBS['wm'][m[3]] * cap
    fm = np.zeros(len(M))
    for i, m in enumerate(M):
        if i < ML:   # closing: severance ($50k/job) + decommissioning ($10/PTE-cap), annualised
            fm[i] = CRF * (50.0 * jobs_at_cap(m, um[i]) + 10.0 * um[i])
        else:        # opening: annualised greenfield capex + fixed overhead
            fm[i] = um[i] * (CAPEX_GREEN[m[3]] * CRF + OVERHEAD_M[m[3]])
    umg = np.array([[um[i] * e for e in EXPANSION] for i in range(ML)])
    fumg = np.array([[um[i] * OVERHEAD_M[M[i][3]] + umg[i, g] * (CAPEX_BROWN[M[i][3]] * CRF + OVERHEAD_M[M[i][3]])
                      for g in range(G)] for i in range(ML)])
    P.update(um=um, fm=fm, umg=umg, fumg=fumg)
    P['vm'] = np.array([VM[m[3]] for m in M]); P['vbarm'] = P['vm'] + RETREAD_EXTRA
    P['fjm'] = np.full(len(M), JOBS['jm'], float); P['wm'] = np.array([JOBS['wm'][m[3]] for m in M])
    P['ftm'] = np.array([t[1] for t in MFG_TECH]); P['gtm'] = np.array([t[2] for t in MFG_TECH])

    # ---- distribution centres
    ud = np.array([d[4] * 1000.0 for d in D])
    fd = np.zeros(len(D))
    for i, d in enumerate(D):
        fd[i] = CRF * (50.0 * (JOBS['jd'] + JOBS['wd'] * ud[i]) + 0.3 * ud[i]) if i < DL else ud[i] * (1.5 * CRF + 0.25)
    udg = np.array([[ud[i] * e for e in EXPANSION] for i in range(DL)])
    fudg = np.array([[ud[i] * 0.25 + udg[i, g] * (1.5 * 0.75 * CRF + 0.25) for g in range(G)] for i in range(DL)])
    P.update(ud=ud, fd=fd, udg=udg, fudg=fudg, vd=np.array([VD[d[3]] for d in D]),
             fjd=np.full(len(D), JOBS['jd'], float), wd=np.full(len(D), JOBS['wd']))

    # ---- collection
    uc = np.array([c[4] * 1000.0 for c in C])
    fc = np.zeros(len(C))
    for i, c in enumerate(C):
        fc[i] = CRF * (50.0 * (JOBS['jc'] + JOBS['wc'] * uc[i]) + 0.1 * uc[i]) if i < CL else uc[i] * (0.3 * CRF + 0.08)
    ucg = np.array([[uc[i] * e for e in EXPANSION] for i in range(CL)])
    fucg = np.array([[uc[i] * 0.08 + ucg[i, g] * (0.3 * 0.75 * CRF + 0.08) for g in range(G)] for i in range(CL)])
    P.update(uc=uc, fc=fc, ucg=ucg, fucg=fucg, vc=np.array([VC[c[3]] for c in C]),
             lc=np.array([LC[c[3]] for c in C]), fjc=np.full(len(C), JOBS['jc'], float), wc=np.full(len(C), JOBS['wc']))

    # ---- recycling
    ur = np.array([r[4] * 1000.0 for r in R])
    fr = np.zeros(len(R))
    for i, r in enumerate(R):
        fr[i] = CRF * (50.0 * (JOBS['jr'] + JOBS['wr'] * ur[i]) + 0.5 * ur[i]) if i < RL else ur[i] * (2.0 * CRF + 0.4)
    urg = np.array([[ur[i] * e for e in EXPANSION] for i in range(RL)])
    furg = np.array([[ur[i] * 0.4 + urg[i, g] * (2.0 * 0.75 * CRF + 0.4) for g in range(G)] for i in range(RL)])
    P.update(ur=ur, fr=fr, urg=urg, furg=furg, vr=np.array([VR[r[5]] for r in R]),
             pro=np.array([PRO[r[5]] * (0.9 if r[3] == 'MX' else 1.0) for r in R]),
             lr=np.full(len(R), LR), fjr=np.full(len(R), JOBS['jr'], float), wr=np.full(len(R), JOBS['wr']))
    P['fnr'] = np.array([t[1] for t in REC_TECH]); P['gnr'] = np.array([t[2] for t in REC_TECH])

    # ---- suppliers and secondary markets
    P['ps'] = np.array([s[4] for s in S]); P['us'] = np.array([s[5] * 1000.0 for s in S])
    P['uo'] = np.array([o[4] * 1000.0 for o in O])

    P['betta'] = beta; P['delta'] = 1e12; P['mu'] = 0.0
    P.update(S=len(S), M=len(M), D=len(D), K=len(K), C=len(C), R=len(R), O=len(O), T=len(MFG_TECH),
             N=len(REC_TECH), G=G, ML=ML, DL=DL, CL=CL, RL=RL)
    nodes = dict(S=S, M=M, D=D, C=C, R=R, O=O, K=K)
    return P, nodes


VEC = ['q_k', 'fm', 'fr', 'fd', 'fc', 'fjm', 'fjr', 'fjd', 'fjc', 'ftm', 'gtm', 'ps', 'alpha', 'lc', 'lr', 'us', 'uo',
       'um', 'ud', 'uc', 'ur', 'fnr', 'gnr', 'vm', 'vbarm', 'vd', 'vc', 'vr', 'wm', 'wd', 'wc', 'wr', 'pro']
MAT = ['dis_sm', 'dis_md', 'dis_kc', 'dis_dk', 'dis_rm', 'dis_cr', 'dis_ro', 'tr_sm', 'tr_md', 'tr_dk', 'tr_kc', 'tr_cr',
       'tr_rm', 'tr_ro', 'cr_sm', 'cr_md', 'cr_dk', 'cr_kc', 'cr_cr', 'cr_rm', 'cr_ro', 'umg', 'udg', 'urg', 'ucg',
       'fumg', 'fudg', 'furg', 'fucg']


def write_xlsx(P, nodes, path):
    """Same sheet layout as the T1..T28 test instances, plus node sheets."""
    with pd.ExcelWriter(path, engine='openpyxl') as w:
        pd.DataFrame([[None]]).to_excel(w, sheet_name='Sheet1', header=False, index=False)
        for n in MAT:
            df = pd.DataFrame(P[n], index=range(1, P[n].shape[0] + 1), columns=range(1, P[n].shape[1] + 1))
            df.to_excel(w, sheet_name=n)
        for n in VEC:
            pd.DataFrame([P[n]], columns=range(1, len(P[n]) + 1)).to_excel(w, sheet_name=n, index=False)
        for n in ['betta', 'delta', 'mu']:
            pd.DataFrame([[P[n]]]).to_excel(w, sheet_name=n, header=False, index=False)
        cols = {'S': ['name', 'lat', 'lon', 'country', 'price_$perPTE', 'capacity_MPTE', 'role'],
                'M': ['name', 'lat', 'lon', 'country', 'capacity_MPTE'], 'D': ['name', 'lat', 'lon', 'country', 'capacity_MPTE'],
                'C': ['name', 'lat', 'lon', 'country', 'capacity_MPTE'],
                'R': ['name', 'lat', 'lon', 'country', 'capacity_MPTE', 'product'],
                'O': ['name', 'lat', 'lon', 'country', 'capacity_MPTE', 'use'],
                'K': ['name', 'lat', 'lon', 'country', 'population_M']}
        ex = {'M': len(MFG_EXIST), 'D': len(DC_EXIST), 'C': len(COL_EXIST), 'R': len(REC_EXIST)}
        for key, rows in nodes.items():
            df = pd.DataFrame(rows, columns=cols[key]); df.index = range(1, len(df) + 1)
            if key in ex:
                df['status'] = ['existing' if i < ex[key] else 'candidate' for i in range(len(df))]
            if key == 'K':
                df['demand_kPTE'] = P['q_k']; df['alpha'] = P['alpha']
            df.to_excel(w, sheet_name='nodes_' + key)


if __name__ == '__main__':
    P, nodes = build()
    print('demand M PTE', P['q_k'].sum() / 1000, 'existing mfg cap', P['um'][:P['ML']].sum() / 1000)
    print('CRF', CRF, 'tr_fin $/PTE-km', TL_PER_KM / LOAD_TIRES, 'CO2 kg/PTE-km', CO2_PER_KM / LOAD_TIRES)
    print('fm (k$)', np.round(P['fm'])); print('fumg', np.round(P['fumg'][:3]))
