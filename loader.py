import openpyxl, numpy as np

VEC = ['q_k','fm','fr','fd','fc','fjm','fjr','fjd','fjc','ftm','gtm','ps','alpha','lc','lr','us','uo','um','ud','uc','ur','fnr','gnr','vm','vbarm','vd','vc','vr','wm','wd','wc','wr','pro']
MAT = ['dis_sm','dis_md','dis_kc','dis_dk','dis_rm','dis_cr','dis_ro','tr_sm','tr_md','tr_dk','tr_kc','tr_cr','tr_rm','tr_ro','cr_sm','cr_md','cr_dk','cr_kc','cr_cr','cr_rm','cr_ro','umg','udg','urg','ucg','fumg','fudg','furg','fucg']
SCAL = ['betta','delta','mu']

def load(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    P = {}
    for n in VEC:
        rows = list(wb[n].iter_rows(values_only=True))
        # row 0 = header indices, row 1 = values
        P[n] = np.array([v for v in rows[-1] if v is not None], dtype=float)
    for n in MAT:
        rows = list(wb[n].iter_rows(values_only=True))
        P[n] = np.array([[v for v in r[1:]] for r in rows[1:]], dtype=float)
    for n in SCAL:
        rows = list(wb[n].iter_rows(values_only=True))
        P[n] = float(rows[0][0])
    P['ML'] = P['umg'].shape[0]; P['DL'] = P['udg'].shape[0]
    P['RL'] = P['urg'].shape[0]; P['CL'] = P['ucg'].shape[0]
    P['G'] = P['umg'].shape[1]
    P['S'], P['M'] = P['dis_sm'].shape
    P['D'] = P['dis_md'].shape[1]; P['K'] = P['dis_dk'].shape[1]
    P['C'] = P['dis_kc'].shape[1]; P['R'] = P['dis_cr'].shape[1]
    P['O'] = P['dis_ro'].shape[1]; P['T'] = len(P['ftm']); P['N'] = len(P['fnr'])
    return P
