import sys
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from pathlib import Path

OUT = open(r'C:\Users\AnVi\AppData\Local\Temp\p3_gen_out.txt', 'w', encoding='utf-8')
sys.stdout = OUT

SEED = 42
rng = np.random.default_rng(SEED)
sig = lambda x: 1 / (1 + np.exp(-x))
z = lambda s: (s - s.mean()) / s.std()

N, YEARS = 420, [2021, 2022, 2023, 2024, 2025]
PROC = ['Платежи', 'Кредиты', 'Закупки', 'ИТ', 'Казначейство', 'Комплаенс', 'HR', 'Отчётность']
obj = pd.DataFrame({
    'obj_id': np.arange(N),
    'unit': rng.choice([f'Подр.{i:02d}' for i in range(1, 13)], N),
    'process': rng.choice(PROC, N),
    'base_turn': rng.lognormal(4, 0.9, N),
    'u': rng.normal(0, .6, N),
    'it': rng.integers(1, 9, N),
    'aut': rng.beta(2, 3, N)})

months = rng.integers(6, 49, N).astype(float)
parts = []
for yr in YEARS:
    d = obj[['obj_id', 'unit', 'process']].copy(); d['year'] = yr
    d['log_turnover'] = np.log(obj.base_turn) + .05 * (yr - 2021) + rng.normal(0, .05, N); zt = z(d.log_turnover)
    d['incidents'] = rng.poisson(np.exp(.5 + .5 * obj.u + .15 * zt))
    d['kri'] = rng.poisson(np.exp(.1 + .5 * obj.u))
    d['anom_alerts'] = rng.poisson(np.exp(.1 + .5 * obj.u + .2 * zt))
    d['months_since_audit'] = months.copy()
    d['staff_turnover'] = np.clip(rng.beta(2, 8, N) + .08 * obj.u, 0, .6)
    d['process_change'] = rng.binomial(1, .2, N); d['reg_change'] = rng.binomial(1, .15, N)
    d['it_systems'] = obj.it; d['automation'] = obj.aut
    d['complaints'] = rng.poisson(np.exp(.3 * obj.u))
    d['logit0'] = (.6 * zt + .4 * z(d.incidents) + .3 * z(d.kri) + .25 * z(d.anom_alerts)
                   + 1.2 * (1 - np.exp(-d.months_since_audit / 24)) + 2.5 * (d.staff_turnover - .2)
                   + .6 * d.process_change * (zt > 0) + .3 * d.reg_change * (d.it_systems > 4)
                   - .8 * (d.automation - .4) + .9 * obj.u + rng.normal(0, .3, N))
    d['audited'] = rng.random(N) < sig(-.5 + .5 * zt + .6 * (d.months_since_audit / 24 - 1))
    months = np.where(d.audited, 0, months) + 12
    parts.append(d)

df = pd.concat(parts, ignore_index=True)
b = brentq(lambda b: sig(df.logit0 + b).mean() - .17, -10, 10)
df['y_true'] = (rng.random(len(df)) < sig(df.logit0 + b)).astype(int)
df['V'] = np.round(1.5 * np.exp(.55 * df.log_turnover) * rng.lognormal(0, .35, len(df)), 2)
df['c_days'] = np.clip(np.round(8 + 2.5 * df.it_systems + 3 * df.log_turnover + rng.normal(0, 2, len(df))), 5, None)
df['p_true'] = sig(df.logit0 + b)

cols = ['obj_id', 'unit', 'process', 'year', 'log_turnover', 'incidents', 'kri', 'anom_alerts',
        'months_since_audit', 'staff_turnover', 'process_change', 'reg_change', 'it_systems',
        'automation', 'complaints', 'audited', 'y_true', 'V', 'c_days', 'logit0', 'p_true']
df = df[cols].copy()
df['audited'] = df['audited'].astype(int)

path = Path(r'C:\study_07-23_2026\my_project\P3_audit_universe_synthetic.csv')
df.to_csv(path, index=False, encoding='utf-8-sig')

print('shape', df.shape, '| b =', round(b, 4))
print('y_true: %.3f | audited: %.3f' % (df.y_true.mean(), df.audited.mean()))
print('\n-- first 10 rows --')
print(df.head(10).to_string())
print('\n-- dtypes --')
print(df.dtypes.to_string())
print('\n-- describe --')
print(df[['log_turnover', 'incidents', 'kri', 'anom_alerts', 'months_since_audit', 'staff_turnover',
          'it_systems', 'automation', 'complaints', 'V', 'c_days', 'p_true']].describe().T.round(3).to_string())
print('\n-- by year --')
by = df.groupby('year').agg(rows=('obj_id', 'size'), audited_share=('audited', 'mean'), y_true_share=('y_true', 'mean'),
                            V_sum=('V', 'sum'), c_days_mean=('c_days', 'mean')).round(3)
print(by.to_string())
print('\n-- by process --')
print(df.groupby('process').agg(rows=('obj_id', 'size'), y_true=('y_true', 'mean'), V=('V', 'mean')).round(3).to_string())
print('\n-- audited: y_true --')
print(df.groupby('audited')['y_true'].agg(['size', 'mean']).round(3).to_string())
print('\nfile written:', path, path.stat().st_size, 'bytes')
OUT.flush()
