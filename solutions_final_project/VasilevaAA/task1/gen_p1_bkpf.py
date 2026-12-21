import sys
import numpy as np
import pandas as pd
from pathlib import Path

OUT = open(r'C:\Users\AnVi\AppData\Local\Temp\p1_bkpf_gen_out.txt', 'w', encoding='utf-8')
sys.stdout = OUT
SEED = 42
rng = np.random.default_rng(SEED)
D = Path(r'C:\study_07-23_2026\my_project')

src = pd.read_csv(D / 'BKPF_BSEG.csv',
                  usecols=['USNAM', 'SAKNR', 'BLART', 'TCODE', 'SHKZG', 'CPUTM', 'WRBTR', 'MANDT', 'BUKRS', 'GJAHR', 'WAERS', 'KOSTL'],
                  dtype='string', low_memory=False)
w = pd.to_numeric(src['WRBTR'].astype('string').str.strip().str.replace(',', '.', regex=False), errors='coerce')
sa = pd.to_numeric(src['SAKNR'], errors='coerce')

USERS = src['USNAM'].value_counts(normalize=True)
ACC_P = sa.value_counts(normalize=True)
BLART_P = src['BLART'].value_counts(normalize=True)
TC_BY_BLART = src.groupby('BLART')['TCODE'].agg(lambda s: s.value_counts().idxmax()).to_dict()
SHKZG_P = src['SHKZG'].value_counts(normalize=True)
hrs = (pd.to_timedelta(src['CPUTM'].astype('string').str.strip()).dt.total_seconds() // 3600).astype(int)
HOUR_P = hrs.value_counts(normalize=True).sort_index()

ACCS = [int(a) for a in ACC_P.index]
ACC_PROB = ACC_P.values
print('USERS', USERS.round(3).to_dict())
print('ACC probs', ACC_P.round(3).to_dict())
print('BLART', BLART_P.round(3).to_dict())
print('SHKZG', SHKZG_P.round(3).to_dict())
print('HOUR_P', HOUR_P.round(3).to_dict())


def excluded(v):
    """значения, которые сами по себе зажигают правила/полосы near (их отдаём только аномалиям)"""
    if v <= 0: return True
    if v >= 10_000 and v % 1000 == 0: return True            # rounds_num (>=10к, кратно 1000)
    if 9_500 <= v <= 9_999.99: return True                   # «ниже 10 000»
    if 950_000 <= v < 1_000_000: return True                 # «ниже 1 000 000» и near L=1M
    if 95_000 <= v < 100_000: return True                    # near L=100k
    return False


POOL = {}
for a in ACCS:
    vals = w[(sa == a) & (w > 0)]
    vals = vals[~vals.map(excluded)]
    POOL[a] = vals.to_numpy()
print('pool sizes', {a: len(v) for a, v in POOL.items()})

ROUND_BIG = [25_000, 50_000, 100_000, 250_000, 500_000, 1_000_000, 5_000_000]


def make_quarter(n_total, counts, start, ndays):
    n_anom = sum(counts.values())
    n_base = n_total - n_anom
    n = n_total
    d = pd.DataFrame({'USNAM': rng.choice(USERS.index.values, n, p=USERS.values)})
    acc = rng.choice(ACCS, n, p=ACC_PROB)
    d['SAKNR'] = acc.astype(str)
    blart = rng.choice(BLART_P.index.values, n, p=BLART_P.values)
    d['BLART'] = blart
    d['TCODE'] = [TC_BY_BLART[b] for b in blart]
    d['SHKZG'] = rng.choice(SHKZG_P.index.values, n, p=SHKZG_P.values)
    d['WRBTR'] = [float(rng.choice(POOL[a])) for a in acc]
    day = rng.integers(0, ndays, n)
    date = pd.Timestamp(start) + pd.to_timedelta(day, 'D')
    hour = rng.choice(HOUR_P.index.values, n, p=HOUR_P.values)
    sec = hour * 3600 + rng.integers(0, 3600, n)
    d['BUDAT'] = date
    d['CPUDT'] = date
    d['CPUTM'] = pd.to_timedelta(sec, 's')
    d['Fraud'] = 0

    free = list(rng.permutation(n))
    take = lambda k: [free.pop() for _ in range(k)]
    a = take(counts['A']); d.loc[a, 'WRBTR'] = rng.choice(ROUND_BIG, len(a)); d.loc[a, 'Fraud'] = 1
    b = take(counts['B'])
    cb = np.round(rng.uniform(9_500, 9_999.99, len(b)), 2)
    d.loc[b, 'WRBTR'] = cb; d.loc[b, 'Fraud'] = 1
    c = take(counts['C'])
    cc = np.round(rng.uniform(990_000, 999_999.99, len(c)), 2)
    cc = np.where(np.mod(cc, 1000) == 0, cc + 0.01, cc); cc = np.minimum(cc, 999_999.99)
    d.loc[c, 'WRBTR'] = cc; d.loc[c, 'Fraud'] = 1
    dn = take(counts['D'])
    night_h = rng.choice([0, 1, 2, 3, 4, 5, 22, 23], len(dn))
    d.loc[dn, 'CPUTM'] = pd.to_timedelta(night_h * 3600 + rng.integers(0, 3600, len(dn)), 's'); d.loc[dn, 'Fraud'] = 1
    e = take(counts['E']); d.loc[e, 'WRBTR'] = 0.0; d.loc[e, 'Fraud'] = 1
    d['atype'] = ''
    for idx, tag in ((a, 'A'), (b, 'B'), (c, 'C'), (dn, 'D'), (e, 'E')):
        d.loc[idx, 'atype'] = tag
    return d


q1 = make_quarter(12_000, {'A': 45, 'B': 45, 'C': 45, 'D': 40, 'E': 30}, '2023-01-01', 90)
q2 = make_quarter(10_500, {'A': 40, 'B': 40, 'C': 40, 'D': 35, 'E': 25}, '2023-04-01', 91)
d = pd.concat([q1, q2], ignore_index=True)

d['DMBTR'] = d['WRBTR']
d['MANDT'] = '800'; d['BUKRS'] = '1000'; d['GJAHR'] = '2023'; d['WAERS'] = 'EUR'; d['KOSTL'] = '0'
d['BUZEI'] = '1'
d = d.sort_values(['BUDAT', 'CPUTM']).reset_index(drop=True)
d['BELNR'] = (1_400_000_000 + np.arange(len(d))).astype(str)
d['Unnamed: 0'] = np.arange(len(d))
d['Fraud (2. Label)'] = d['Fraud']

cols = ['Unnamed: 0', 'MANDT', 'BUKRS', 'BELNR', 'GJAHR', 'BUZEI', 'WRBTR', 'DMBTR', 'WAERS', 'SHKZG',
        'SAKNR', 'BLART', 'BUDAT', 'CPUDT', 'CPUTM', 'USNAM', 'TCODE', 'KOSTL', 'Fraud', 'Fraud (2. Label)', 'atype']
out = d[cols].copy()
out['BUDAT'] = out['BUDAT'].dt.strftime('%Y-%m-%d')
out['CPUDT'] = out['CPUDT'].dt.strftime('%Y-%m-%d')
out['CPUTM'] = (pd.Timestamp('2000-01-01') + out['CPUTM']).dt.strftime('%H:%M:%S')
out.to_csv(D / 'BKPF_BSEG_p1_synthetic.csv', index=False, encoding='utf-8-sig')

print('\nrows', len(out), '| Q1', len(q1), '| Q2', len(q2))
print('Fraud Q1: %.4f | Q2: %.4f' % (q1.Fraud.mean(), q2.Fraud.mean()))
print('Fraud by atype (all):', out.groupby('atype').Fraud.mean().round(3).to_dict())
print('atype counts:', out.atype.value_counts().to_dict())
print(out.head(6).to_string(index=False))
OUT.flush()
