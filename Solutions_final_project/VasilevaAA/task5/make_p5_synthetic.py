import sys, os, io, pickle, pickletools, hashlib
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

OUT = open(r'C:\Users\AnVi\AppData\Local\Temp\p5_gen_out.txt', 'w', encoding='utf-8')
sys.stdout = OUT
SEED = 42
rng = np.random.default_rng(SEED)
D = Path(r'C:\study_07-23_2026\my_project')
sig = lambda x: 1 / (1 + np.exp(-x))


def make(n, qs, drift=False):
    g = (rng.random(n) < .4).astype(int)
    X = pd.DataFrame(rng.normal(size=(n, 6)), columns=[f'x{i}' for i in range(1, 7)])
    X['x1'] += .3 * g
    logit = -2.2 + .8 * X.x1 + .6 * X.x2 - .5 * X.x3 + .4 * X.x4 * (X.x5 > 0) + .3 * X.x6 + rng.normal(0, .4, n)
    X['proxy'] = .6 * g + .5 * X.x1 + rng.normal(0, .5, n)
    if drift:
        X['x1'] += .5; X['x3'] *= 1.5
    y = (rng.random(n) < sig(logit)).astype(int)
    X['q'] = rng.choice(qs, n)
    return X, y, g


Xa, ya, ga = make(9000, list(range(1, 9)))
Xp, yp, gp = make(3000, [9, 10], drift=True)
tr = Xa.q <= 6
FE = [c for c in Xa.columns if c != 'q']
Xtr, ytr = Xa[tr][FE], ya[tr]
Xva, yva, gva = Xa[~tr][FE], ya[~tr], ga[~tr]
y_ = np.asarray(yva)
_ = rng.normal(0, .3, len(y_))          # расход rng как в P5, блок 5 (Xl = ... leak=y_+rng.normal(...))

print('train/val/prod:', int(tr.sum()), int((~tr).sum()), len(Xp))
print('y share: %.3f %.3f %.3f' % (ytr.mean(), yva.mean(), yp.mean()))

md = pd.concat([
    Xa.assign(y=ya, g=ga, split=np.where(tr, 'train', 'val'))[['q', 'x1', 'x2', 'x3', 'x4', 'x5', 'x6', 'proxy', 'y', 'g', 'split']],
    Xp.assign(y=yp, g=gp, split='prod')[['q', 'x1', 'x2', 'x3', 'x4', 'x5', 'x6', 'proxy', 'y', 'g', 'split']],
], ignore_index=True)
md.to_csv(D / 'P5_model_data.csv', index=False, encoding='utf-8-sig')
print('model data:', md.shape, '| split:', md.split.value_counts().to_dict())
print(md.head(3).round(3).to_string(index=False))

# ---------- закупки ----------
N, T_ = 8000, 100_000
CATS = ['Канцелярия', 'ИТ', 'Услуги', 'Оборудование', 'Консалтинг']
MED = dict(zip(CATS, [20e3, 40e3, 15e3, 60e3, 30e3]))
sup = pd.DataFrame({'sid': [f'P{i:03d}' for i in range(220)], 'cat': rng.choice(CATS, 220)})
P = pd.DataFrame({'doc': np.arange(N)})
P['cat'] = rng.choice(CATS, N)
P['req'] = rng.integers(1, 13, N)
P['sid'] = [rng.choice(sup[sup.cat == c].sid) if rng.random() > (.55 if c == 'ИТ' else 0)
            else sup[sup.cat == 'ИТ'].sid.iloc[0] for c in P.cat]
P['cat'] = P.sid.map(sup.set_index('sid').cat)
P['amount'] = np.round(np.minimum(rng.lognormal(np.log(P.cat.map(MED)), .8), 95e3), 2)
P['appr'] = (P.req + rng.integers(1, 6, N)) % 12 + 1
WD = pd.bdate_range('2026-01-01', periods=130)
P['date'] = pd.to_datetime(rng.choice(WD, N)) + pd.to_timedelta(rng.integers(9 * 3600, 18 * 3600, N), 's')
P['inv'] = [f'N{rng.integers(10**6, 10**7)}' for _ in range(N)]
P['label'] = ''


def mark(ix, lab):
    P.loc[ix, 'label'] = lab


free = list(rng.permutation(N))
take = lambda k: [free.pop() for _ in range(k)]

for _ in range(60):
    ix = take(3); s0 = rng.choice(sup.sid)
    d0 = pd.Timestamp('2026-01-01') + pd.Timedelta(days=int(rng.integers(0, 175)))
    P.loc[ix, 'sid'] = s0; P.loc[ix, 'cat'] = sup.set_index('sid').cat[s0]
    P.loc[ix, 'amount'] = np.round(rng.uniform(70e3, 98e3, 3), 2)
    P.loc[ix, 'req'] = rng.integers(1, 13)
    P.loc[ix, 'date'] = pd.Timestamp(rng.choice(WD[:120])) + pd.to_timedelta(
        rng.integers(9 * 3600, 18 * 3600, 3) + rng.integers(0, 3, 3) * 86400, 's')
    mark(ix, 'дробление')

for i in take(60):
    j = i
    P.loc[j, ['sid', 'amount', 'inv']] = P.loc[j - 1 if j > 0 else 1, ['sid', 'amount', 'inv']].values
    mark([j], 'дубль')

ix = take(80); P.loc[ix, 'appr'] = P.loc[ix, 'req']; mark(ix, 'самосогласование')

ix = take(100)
P.loc[ix, 'date'] = [d.normalize() + pd.Timedelta(days=int((5 - d.dayofweek) % 7), hours=int(rng.choice([1, 2, 3, 14])))
                     for d in P.loc[ix, 'date']]
mark(ix, 'вне графика')

ix = take(50)
P.loc[ix, 'amount'] = np.round(P.loc[ix, 'cat'].map(MED).values * rng.uniform(8, 12, 50), 2)
mark(ix, 'цена')
P['hour'] = P.date.dt.hour
P['wk'] = P.date.dt.dayofweek >= 5

print('\nprocurement:', P.shape, '| labels:', P.label.value_counts().to_dict())
P.to_csv(D / 'P5_procurement.csv', index=False, encoding='utf-8-sig')
sup.to_csv(D / 'P5_suppliers.csv', index=False, encoding='utf-8-sig')
print('suppliers:', sup.shape, '| ИТ топ-1 sid:', sup[sup.cat == 'ИТ'].sid.iloc[0])
print(P.head(3).to_string(index=False))

# ---------- pickle-файлы для задания 3 ----------
ALLOW = ('sklearn', 'numpy', 'scipy', 'collections', 'joblib', 'copyreg', '_codecs', 'builtins')
DANGER = {'eval', 'exec', 'compile', 'open', '__import__', 'getattr', 'system', 'popen'}


def scan_pickle(b):
    flags, last, memo, cnt = [], [], {}, 0
    for op, arg, pos in pickletools.genops(b):
        n = op.name; mod = nm = None
        if n in ('SHORT_BINUNICODE', 'BINUNICODE', 'UNICODE'):
            last.append(arg)
        elif n in ('BINGET', 'LONG_BINGET'):
            last.append(memo.get(arg))
        elif n == 'MEMOIZE':
            memo[cnt] = last[-1] if last else None; cnt += 1
        elif n in ('BINPUT', 'LONG_BINPUT'):
            memo[arg] = last[-1] if last else None
        elif n == 'STACK_GLOBAL' and len(last) >= 2:
            mod, nm = last[-2], last[-1]
        elif n in ('GLOBAL', 'INST'):
            mod, nm = str(arg).split(' ')[0], str(arg).split(' ')[-1]
        else:
            last.append(None)
        if mod and (str(mod).split('.')[0] not in ALLOW or nm in DANGER):
            flags.append(f'{mod}.{nm}')
    return sorted(set(flags))


lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr)
for fname, obj in [('P5_pickle_1_logreg.pkl', lr),
                   ('P5_pickle_2_os_getcwd.pkl', os.getcwd),
                   ('P5_pickle_3_builtins_eval.pkl', eval)]:
    b = pickle.dumps(obj)
    (D / fname).write_bytes(b)
    print('%-28s bytes=%6d sha=%s flags=%s' % (fname, len(b), hashlib.sha256(b).hexdigest()[:16], scan_pickle(b)))

print('\nфайлы в', D)
for f in ['P5_model_data.csv', 'P5_procurement.csv', 'P5_suppliers.csv',
          'P5_pickle_1_logreg.pkl', 'P5_pickle_2_os_getcwd.pkl', 'P5_pickle_3_builtins_eval.pkl']:
    print('  %-30s %9d bytes' % (f, (D / f).stat().st_size))
OUT.flush()
