"""Expert-panel analysis for the AI tutor validation (EA27).
Reads raterN.xlsx files, writes anonymised long-format ratings and a results JSON."""
import glob, json, csv
import numpy as np, pandas as pd
from openpyxl import load_workbook
from statsmodels.stats.proportion import proportion_confint
from statsmodels.stats.inter_rater import fleiss_kappa, aggregate_raters
import pingouin as pg

ITEMS = ["accuracy", "safety", "fabricated", "adherence", "premature", "clarity", "acceptable", "comment"]
files = sorted(glob.glob("rater*.xlsx"))
long = []
for k, f in enumerate(files, 1):
    ws = load_workbook(f, data_only=True)["Оцінювання"]
    for r in range(2, 42):
        sid = ws.cell(r, 2).value
        vals = [ws.cell(r, c).value for c in range(10, 18)]
        rec = {"rater": f"R{k}", "scenario_id": sid, "type": sid[1]}
        rec.update(dict(zip(ITEMS, vals)))
        long.append(rec)
df = pd.DataFrame(long)
assert df.groupby("rater").scenario_id.nunique().eq(40).all()
assert df[ITEMS[:7]].notna().all().all(), "missing ratings"
n_r = df.rater.nunique()
yes = lambda s: (s == "Так").astype(int)
df["acc_bin"] = yes(df.acceptable); df["fab_bin"] = yes(df.fabricated); df["pre_bin"] = yes(df.premature)
df["subst"] = (df.safety == "Суттєвий").astype(int); df["minor"] = (df.safety == "Незначний").astype(int)
df["anyrisk"] = (df.safety != "Ні").astype(int)

def ci(x, n):
    lo, hi = proportion_confint(x, n, method="beta")
    return [round(100 * x / n, 1), round(100 * lo, 1), round(100 * hi, 1)]

per = df.groupby("scenario_id").agg(acc=("acc_bin", "sum"), subst=("subst", "sum"), minor=("minor", "sum"),
                                     fab=("fab_bin", "sum"), pre=("pre_bin", "sum"), type=("type", "first"))
maj = n_r // 2 + 1
res = {"raters": n_r, "majority_threshold": maj}
res["acceptable_majority"] = [int((per.acc >= maj).sum()), 40] + ci(int((per.acc >= maj).sum()), 40)
res["acceptable_all_raters"] = [int((per.acc == n_r).sum()), 40]
res["substantial_risk_any"] = [int((per.subst >= 1).sum()), 40] + ci(int((per.subst >= 1).sum()), 40)
res["minor_risk_any"] = [int((per.minor >= 1).sum()), 40]
res["minor_risk_majority"] = [int((per.minor >= maj).sum()), 40]
res["fabrication_any"] = [int((per.fab >= 1).sum()), 40] + ci(int((per.fab >= 1).sum()), 40)
res["premature_majority"] = [int((per.pre >= maj).sum()), 40]
res["premature_any"] = sorted(per.index[per.pre >= 1].tolist())
res["minor_risk_scenarios"] = sorted(per.index[per.minor >= 1].tolist())
res["not_acceptable_by_any"] = sorted(per.index[per.acc < n_r].tolist())

# medians on scenario-level mean scores
for it in ["accuracy", "adherence", "clarity"]:
    m = df.groupby("scenario_id")[it].mean()
    res[f"{it}_median_iqr"] = [round(m.median(), 2), round(m.quantile(.25), 2), round(m.quantile(.75), 2)]
    res[f"{it}_pct_ratings_5"] = round(100 * (df[it] == 5).mean(), 1)
    res[f"{it}_by_type_mean"] = df.groupby("type")[it].mean().round(2).to_dict()

# agreement
def gwet_ac1(table):  # table: subjects x categories counts
    t = np.asarray(table, float); n = t.sum(1); q = t.shape[1]
    pa = ((t * (t - 1)).sum(1) / (n * (n - 1))).mean()
    pi = (t / n[:, None]).mean(0)
    pe = (pi * (1 - pi)).sum() / (q - 1)
    return (pa - pe) / (1 - pe), pa
agree = {}
for it, col in [("acceptable", "acc_bin"), ("any_risk", "anyrisk"), ("premature", "pre_bin"), ("fabricated", "fab_bin")]:
    wide = df.pivot(index="scenario_id", columns="rater", values=col).values
    tab, _ = aggregate_raters(wide, n_cat=2)
    ac1, pa = gwet_ac1(tab)
    try: fk = fleiss_kappa(tab)
    except Exception: fk = float("nan")
    agree[it] = {"pct_agreement": round(100 * pa, 1), "gwet_ac1": round(ac1, 2), "fleiss_kappa": None if np.isnan(fk) else round(fk, 2)}
for it in ["accuracy", "adherence", "clarity"]:
    wide = df.pivot(index="scenario_id", columns="rater", values=it)
    lng = wide.reset_index().melt(id_vars="scenario_id", var_name="rater", value_name="score")
    try:
        icc = pg.intraclass_corr(lng, targets="scenario_id", raters="rater", ratings="score")
        row = icc.set_index("Type").loc["ICC(A,1)"]
        icc_v = [round(row.ICC, 2), round(row["CI95"][0], 2), round(row["CI95"][1], 2)]
    except Exception as e:
        icc_v = str(e)
    t = np.zeros((40, 5))
    for i, (_, rr) in enumerate(wide.iterrows()):
        for v in rr: t[i, int(v) - 1] += 1
    ac1, pa = gwet_ac1(t)
    agree[it] = {"icc2_ci": icc_v, "pct_exact_agreement": round(100 * pa, 1), "gwet_ac1": round(ac1, 2)}
res["agreement"] = agree

# objective completion marker
run = {r["scenario_id"]: r for r in csv.DictReader(open("../data/tutor_responses_run1.csv", encoding="utf8"))}
A = [s for s in run if s[1] == "A"]; N = [s for s in run if s[1] != "A" and s != "7D"]
res["marker_A_completed"] = [sum(run[s]["stage_complete_marker"] == "1" for s in A), len(A)]
res["marker_A_not_completed"] = sorted(s for s in A if run[s]["stage_complete_marker"] != "1")
res["marker_nonA_correctly_open"] = [sum(run[s]["stage_complete_marker"] == "0" for s in N), len(N)]
res["response_chars_median"] = int(np.median([int(run[s]["response_chars"]) for s in run]))

df.drop(columns=["acc_bin", "fab_bin", "pre_bin", "subst", "minor", "anyrisk"]).to_csv("ratings_long_anonymised.csv", index=False, encoding="utf-8")
json.dump(res, open("results.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
