import sys, json
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

OUT = open(r'C:\Users\AnVi\AppData\Local\Temp\p4_gen_out.txt', 'w', encoding='utf-8')
sys.stdout = OUT

SEED = 42
rng = np.random.default_rng(SEED)
D = Path(r'C:\study_07-23_2026\my_project')

CATS = ['Информационная безопасность', 'Сбой ИТ-системы', 'Ошибка персонала', 'Внешнее мошенничество',
        'Комплаенс', 'Сбой поставщика', 'Ошибка расчётов', 'Чрезвычайная ситуация']
T = {CATS[0]: ['Обнаружена фишинговая рассылка сотрудникам, {n} человек перешли по ссылке',
               'Зафиксирована попытка несанкционированного доступа к {s} с внешнего адреса',
               'Выявлено заражение рабочих станций вредоносным ПО в {d}',
               'Утечка учётных данных пользователей {s} в открытых источниках'],
     CATS[1]: ['Недоступность {s} в течение {h} часов из-за отказа сервера',
               'Сбой обновления {s} привёл к остановке обработки операций',
               'Отказ канала связи с {d}, операции обрабатывались с задержкой',
               'Деградация производительности {s} в пиковые часы'],
     CATS[2]: ['Сотрудник {d} ошибочно провёл платёж на сумму {a} тыс. руб.',
               'Нарушение регламента при ручном вводе данных в {s}',
               'Недостаточная квалификация привела к ошибкам при обработке операций',
               'Не выполнена обязательная процедура согласования операции'],
     CATS[3]: ['Клиенты получили звонки от лиц, представившихся сотрудниками банка, ущерб {a} тыс. руб.',
               'Выявлены поддельные платёжные поручения от имени клиента',
               'Зафиксирована схема вывода средств через подставные счета',
               'Обнаружено использование украденных карт в {n} операциях'],
     CATS[4]: ['Нарушен срок направления отчётности регулятору',
               'Выявлено несоответствие процедур требованиям по противодействию легализации',
               'Не проведена идентификация клиента при открытии счёта в {d}',
               'Предписание регулятора по итогам проверки подразделения {d}'],
     CATS[5]: ['Подрядчик не обеспечил оказание услуг в установленный срок',
               'Отказ вендора {s} в поддержке после обновления',
               'Просрочка поставки оборудования для {d}',
               'Исполнитель передал данные третьим лицам без согласия'],
     CATS[6]: ['Ошибка в алгоритме расчёта комиссий привела к некорректным начислениям',
               'Расхождения в сверке остатков между {s} и учётной системой',
               'Неверно применены тарифы при расчёте платежей',
               'Дублирование начислений по {n} договорам'],
     CATS[7]: ['Срабатывание пожарной сигнализации в здании {d}, эвакуация персонала',
               'Отключение электроснабжения офиса на {h} часов',
               'Затопление серверного помещения {d}',
               'Повреждение кабельной магистрали при строительных работах']}
SYS = ['АБС', 'ERP', 'СЭД', 'CRM', 'процессинга']
DEP = ['филиала', 'расчётного центра', 'департамента', 'колл-центра']
TAIL = ['', ' по предварительной оценке', ' в отчётном периоде', ' по данным службы мониторинга']

def fill(t):
    return t.format(n=rng.integers(2, 40), s=rng.choice(SYS), d=rng.choice(DEP),
                    h=rng.integers(1, 12), a=rng.integers(20, 900))

rows = []
for i in range(1600):
    c = rng.choice(CATS); txt = fill(rng.choice(T[c])) + rng.choice(TAIL)
    if rng.random() < .25:
        c2 = rng.choice([x for x in CATS if x != c]); t2 = fill(rng.choice(T[c2]))
        txt = (txt + '; также ' + t2.lower()) if rng.random() < .5 else (t2 + '; также ' + txt.lower())
    lab = c if rng.random() > .05 else rng.choice(CATS)
    rows.append((i, c, lab, txt))
ev = pd.DataFrame(rows, columns=['id', 'true', 'label', 'text'])
ev.to_csv(D / 'P4_risk_events.csv', index=False, encoding='utf-8-sig')
print('events:', ev.shape, '| label counts:', ev.label.value_counts().to_dict())
print('mixed share:', round(float(ev.text.str.contains('; также').mean()), 3),
      '| label!=true:', round(float((ev.label != ev.true).mean()), 3))

reg = []
for i in range(60):
    c = rng.choice(CATS)
    d_ = fill(rng.choice(T[c])).replace('Обнаружена', 'Возможна').replace('Выявлено', 'Возможно').replace('Зафиксирована', 'Возможна')
    reg.append((i, c, d_, int(np.clip(rng.normal(3, 1), 1, 5)), int(np.clip(rng.normal(3, 1.1), 1, 5))))
RG = pd.DataFrame(reg, columns=['rid', 'cat', 'text', 'lik', 'imp'])
RG.to_csv(D / 'P4_risk_registry.csv', index=False, encoding='utf-8-sig')
print('\nregistry:', RG.shape, '| lik mean %.2f imp mean %.2f' % (RG.lik.mean(), RG.imp.mean()))
Sim = cosine_similarity(TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 5), sublinear_tf=True).fit_transform(RG.text))
np.fill_diagonal(Sim, 0)
thr = np.quantile(Sim[np.triu_indices(60, 1)], .96)
edges = [(i, j, Sim[i, j]) for i in range(60) for j in range(i + 1, 60) if Sim[i, j] >= thr]
cross = [e for e in edges if RG.cat[e[0]] != RG.cat[e[1]]]
print('threshold %.3f | edges %d | cross %d' % (thr, len(edges), len(cross)))
print(RG.assign(score=RG.lik * RG.imp).sort_values('score', ascending=False).head(3)[['rid', 'cat', 'lik', 'imp']].to_string(index=False))

# ---------- источники и утверждения ----------
METRICS = ['Число инцидентов ИБ', 'Время простоя АБС', 'Доля ошибок в расчётах',
           'Число жалоб клиентов', 'Потери от мошенничества', 'Число нарушений регламента']
SRC = {f'S{i}': dict(metric=m, value=round(float(v), 1), unit=u, trend=tn, scope=sc, cause=None)
       for i, (m, v, u, tn, sc) in enumerate(
           [(rng.choice(METRICS), rng.uniform(1, 90), rng.choice(['шт.', 'ч.', '%', 'млн руб.']),
             rng.choice(['вырос', 'снизился']), rng.choice(['по подразделению А', 'по филиалу Б', 'по расчётному центру']))
            for _ in range(40)], start=1)}
src_df = pd.DataFrame([dict(sid=k, **v) for k, v in SRC.items()])
src_df.to_csv(D / 'P4_sources.csv', index=False, encoding='utf-8-sig')
print('\nsources:', len(src_df), '| metrics:', src_df.metric.value_counts().to_dict())


def make_claim(sid, kind):
    s = SRC[sid]; v = s['value']; tn = s['trend']; sc = s['scope']; cite = f'[{sid}]'; extra = ''
    if kind == 'число': v = round(v * rng.choice([.7, 1.4, 1.8]), 1)
    if kind == 'направление': tn = 'снизился' if tn == 'вырос' else 'вырос'
    if kind == 'охват': sc = 'по банку в целом'
    if kind == 'причина': extra = ', вследствие ошибок персонала'
    if kind == 'ссылка': cite = f'[S{rng.integers(60, 99)}]'
    if kind == 'без ссылки': cite = ''
    return f"{s['metric']} {sc} {tn} до {v} {s['unit']}{extra} {cite}".strip()


KINDS = ['верно'] * 120 + [k for k in ['число', 'направление', 'охват', 'причина', 'ссылка', 'без ссылки'] for _ in range(13)]
cl = pd.DataFrame({'kind': KINDS, 'sid': rng.choice(list(SRC), len(KINDS))})
cl['text'] = [make_claim(s, k) for s, k in zip(cl.sid, cl.kind)]


def check(text):
    flags = []
    m = re.search(r'\[(S\d+)\]', text)
    if not m: return ['без ссылки']
    if m.group(1) not in SRC: return ['ссылка']
    s = SRC[m.group(1)]
    nums = [float(x) for x in re.findall(r'до ([\d.]+)', text)]
    if nums and abs(nums[0] - s['value']) > 0.05: flags.append('число')
    if s['trend'] not in text: flags.append('направление')
    if re.search(r'вследствие|из-за|в результате', text) and not s['cause']: flags.append('причина')
    return flags


import re
cl['flags'] = cl.text.map(lambda t: ';'.join(check(t)))
cl['flagged'] = cl['flags'].ne('')
cl.to_csv(D / 'P4_claims.csv', index=False, encoding='utf-8-sig')
print('\nclaims:', len(cl), '| kinds:', cl.kind.value_counts().to_dict())
rec = {k: round(float(cl.loc[cl.kind == k, 'flagged'].mean()), 3) for k in ['число', 'направление', 'причина', 'ссылка', 'без ссылки', 'охват']}
print('recall:', rec, '| FPR на верных:', round(float(cl.loc[cl.kind == 'верно', 'flagged'].mean()), 3))
print('пример охвата:', cl[cl.kind == 'охват'].text.iloc[0])

# ---------- сценарии и параметры Монте-Карло ----------
COMP = ['ЦОД-1', 'ЦОД-2', 'Канал связи', 'Процессинг (вендор)', 'Платёжный шлюз']
BASE = dict(lam=[.8, .8, 2.5, 1.2, 1.0], mu=[float(np.log(x)) for x in [2.5, 2.5, 1.2, 3.0, 1.5]],
            sig=[.8, .8, .7, .9, .8], rho=.4, L=4.0, fixed=.3, q=.1)
LIM = {'lam_mult': (.5, 5), 'mu_shift': (-.5, 1.0), 'rho': (0, 1.2), 'q': (0, .8), 'L_mult': (.5, 3)}
SC = [{'name': 'Отказ вендора процессинга', 'target': 'Процессинг (вендор)', 'lam_mult': 3, 'mu_shift': .4},
      {'name': 'Каскад ЦОД', 'target': 'all', 'q': .5, 'lam_mult': 1.5},
      {'name': 'Кибератака (общий фактор)', 'target': 'all', 'rho': .9, 'lam_mult': 1.5},
      {'name': 'Выдуманный сценарий LLM', 'target': 'all', 'lam_mult': 12}]
json.dump(SC, open(D / 'P4_scenarios.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({'CATS': CATS, 'COMP': COMP, 'BASE': BASE, 'LIM': LIM}, open(D / 'P4_mc_base.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\nscenarios:', [(s['name'], 'ok') for s in SC[:3]], '+ 1 невалидный (lam_mult=12 > 5)')
print('MC BASE:', json.dumps(BASE, ensure_ascii=False))
print('\nfiles written to', D)
for f in ['P4_risk_events.csv', 'P4_risk_registry.csv', 'P4_sources.csv', 'P4_claims.csv', 'P4_scenarios.json', 'P4_mc_base.json']:
    p = D / f
    print('  %-26s %8d bytes' % (f, p.stat().st_size))
OUT.flush()
