import sys
import numpy as np
import pandas as pd
from pathlib import Path

OUTTXT = open(r'C:\Users\AnVi\AppData\Local\Temp\p2_gen_out.txt', 'w', encoding='utf-8')
sys.stdout = OUTTXT

SEED = 42
rng = np.random.default_rng(SEED)

REAL = Path(r"C:\study_07-23_2026\my_project\BKPF_BSEG.csv")
OUT = Path(r"C:\study_07-23_2026\my_project\BKPF_BSEG_synthetic.csv")

# ---------- домены и статистики из реального BKPF_BSEG.csv ----------
src = pd.read_csv(REAL, usecols=["USNAM", "SAKNR", "BLART", "TCODE", "SHKZG", "CPUTM", "WRBTR"],
                  dtype="string", low_memory=False)

amt = pd.to_numeric(src["WRBTR"].astype("string").str.strip().str.replace(",", ".", regex=False),
                    errors="coerce")
acc = pd.to_numeric(src["SAKNR"], errors="coerce")
ok = amt > 0

ACC = sorted(a for a in acc[ok].dropna().astype(int).unique().tolist() if a != 0)
ACC = [str(a) for a in ACC]                                  # ['140000','160000','160010']
AMT_POOL = {a: amt[ok & (acc == int(a))].to_numpy() for a in ACC}   # эмпирические суммы по счёту
LOG_MED = {a: float(np.median(np.log(AMT_POOL[a]))) for a in ACC}   # медиана лог-суммы по счёту

USERS = [f"USER{i}" for i in range(1, 31)]                   # 30 авторов, как в P2
RARE_USER = "USER99"                                         # редкий автор для типа C

hrs = (pd.to_timedelta(src["CPUTM"].astype("string").str.strip()).dt.total_seconds() // 3600).astype(int)
HOUR_P = hrs.value_counts(normalize=True).sort_index()

BLART_P = src["BLART"].value_counts(normalize=True)
TC_BY_BLART = src.groupby("BLART")["TCODE"].agg(lambda s: s.value_counts().idxmax()).to_dict()
SHKZG_P = src["SHKZG"].value_counts(normalize=True)

HOME = {u: [str(x) for x in rng.choice(ACC, 2, replace=False)] for u in USERS}

print("ACC", ACC)
print("LOG_MED", {k: round(v, 3) for k, v in LOG_MED.items()})
print("pool sizes", {k: len(v) for k, v in AMT_POOL.items()})
print("HOUR_P", HOUR_P.round(3).to_dict())
print("BLART_P", BLART_P.round(3).to_dict())
print("TC_BY_BLART", TC_BY_BLART)
print("SHKZG_P", SHKZG_P.round(3).to_dict())


def make_period(n, start, id0, anomalies=False):
    d = pd.DataFrame({"Unnamed: 0": np.arange(n) + id0})
    d["USNAM"] = rng.choice(USERS, n)
    d["SAKNR"] = [rng.choice(HOME[u]) if rng.random() < .9 else rng.choice(ACC) for u in d["USNAM"]]

    day = rng.integers(0, 90, n)
    date = pd.Timestamp(start) + pd.to_timedelta(day, "D")
    hour = rng.choice(HOUR_P.index.values, n, p=HOUR_P.values)
    d["BUDAT"] = date
    d["CPUDT"] = date
    d["CPUTM"] = pd.to_timedelta(hour * 3600 + rng.integers(0, 3600, n), "s")

    # базовые суммы: эмпирически из реальных значений того же счёта
    d["WRBTR"] = [float(rng.choice(AMT_POOL[a])) for a in d["SAKNR"]]
    d["atype"] = ""

    if anomalies:
        free = list(rng.permutation(n))

        def take(k):
            return [free.pop() for _ in range(k)]

        a = take(50)                                              # A: круглые крупные
        d.loc[a, "WRBTR"] = rng.choice([5_000_000, 10_000_000, 25_000_000], len(a))
        d.loc[a, "atype"] = "A"

        b = take(50)                                              # B: чуть ниже лимита 10 000 000
        d.loc[b, "WRBTR"] = np.round(rng.uniform(9_900_000, 9_999_999.99, len(b)), 2)
        d.loc[b, "atype"] = "B"

        c = take(40)                                              # C: ночь + редкий автор
        d.loc[c, "USNAM"] = RARE_USER
        d.loc[c, "CPUTM"] = pd.Timedelta(hours=2, minutes=17)
        d.loc[c, "atype"] = "C"

        e = take(50)                                              # D: чужой счёт, крупная для счёта сумма
        for i in e:
            u = d.at[i, "USNAM"]
            foreign = str(rng.choice([x for x in ACC if x not in HOME[u]]))
            d.at[i, "SAKNR"] = foreign
            val = np.exp(LOG_MED[foreign] + 1.6 + rng.normal(0, 0.3))
            d.at[i, "WRBTR"] = round(float(min(val, AMT_POOL[foreign].max())), 2)
        d.loc[e, "atype"] = "D"

        for _ in range(4):                                        # E: 4 всплеска по 20 проводок
            u = rng.choice(USERS)
            day0 = pd.Timestamp(start) + pd.Timedelta(days=int(rng.integers(5, 85)))
            ix = take(20)
            d.loc[ix, "USNAM"] = u
            d.loc[ix, "BUDAT"] = day0
            d.loc[ix, "CPUDT"] = day0
            d.loc[ix, "CPUTM"] = pd.to_timedelta(rng.integers(9 * 3600, 17 * 3600, 20), "s")
            d.loc[ix, "WRBTR"] = np.round(rng.uniform(1_000_000, 3_000_000, 20), 2)
            d.loc[ix, "atype"] = "E"

    # ---------- остальные SAP-поля ----------
    d["DMBTR"] = d["WRBTR"]
    d["MANDT"] = "800"
    d["BUKRS"] = "1000"
    d["GJAHR"] = "2023"
    d["BUZEI"] = "1"
    d["WAERS"] = "EUR"
    d["KOSTL"] = "0"
    d["SHKZG"] = rng.choice(SHKZG_P.index.values, n, p=SHKZG_P.values)
    blart = rng.choice(BLART_P.index.values, n, p=BLART_P.values)
    d["BLART"] = blart
    d["TCODE"] = [TC_BY_BLART[x] for x in blart]
    d["BELNR"] = (id0 + np.arange(n) + 1_400_000_000).astype(str)
    d["is_anomaly"] = (d["atype"] != "").astype(int)
    d["Fraud"] = d["is_anomaly"]
    d["Fraud (2. Label)"] = d["is_anomaly"]
    return d


q1 = make_period(20_000, "2023-01-01", 0, anomalies=False)
q2 = make_period(20_000, "2023-04-01", 20_000, anomalies=True)
syn = pd.concat([q1, q2], ignore_index=True)

cols = ["Unnamed: 0", "MANDT", "BUKRS", "BELNR", "GJAHR", "BUZEI", "SHKZG", "DMBTR", "WRBTR",
        "KOSTL", "SAKNR", "BLART", "BUDAT", "CPUDT", "CPUTM", "USNAM", "TCODE", "WAERS",
        "Fraud", "Fraud (2. Label)", "atype", "is_anomaly"]
syn = syn[cols].copy()
syn["BUDAT"] = syn["BUDAT"].dt.strftime("%Y-%m-%d")
syn["CPUDT"] = syn["CPUDT"].dt.strftime("%Y-%m-%d")
syn["CPUTM"] = (pd.Timestamp("2000-01-01") + syn["CPUTM"]).dt.strftime("%H:%M:%S")

syn.to_csv(OUT, index=False)

print("\nwritten rows", len(syn))
print("atype Q2:", q2["atype"].value_counts().drop("").to_dict(), "| share", round(q2["is_anomaly"].mean(), 4))
print("amount Q2 by type:")
print(q2.groupby("atype")["WRBTR"].agg(["count", "median", "min", "max"]).round(0).to_string())
print("round-rule noise in clean Q1:", round(float(((q1["WRBTR"] >= 10_000) & (q1["WRBTR"] % 1000 == 0)).mean()), 5))
print("near-limit hits in clean Q1:", int(q1["WRBTR"].between(9_900_000, 9_999_999.99).sum()))
OUTTXT.flush()
