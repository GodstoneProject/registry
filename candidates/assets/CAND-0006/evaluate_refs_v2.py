# -*- coding: utf-8 -*-
"""evaluate_refs_v2.py — CSEP 回溯基线：三参考模型 vs comcat（无 ML 版）

模型：ETAS_DR(Md3, 2012-2018) / GSF_ISO / GSF_ANISO（后两者 2016-2018）
窗口：三模型共同日交集（预计 2016-10-10 → 2018-06-30）
目录：comcat 加州 1985-2018，评测取 mag≥3.95、depth≤30（匹配预报网格）
指标：
  逐日 N-test 分位数（Poisson cdf）+ 95% 通过率
  全窗 N-test：δ1=P(X≤N)、δ2=P(X≥N)（CSEP 标准，总量判决）
  分位数均匀性 KS 检验（CSEP N-test 第二分量）
  L-test：逐日联合对数似然 −Λ + Σ log λ(单元×震级档)；gamma 检验
    （观测日 LL 与全窗 LL 分布比较的标准 CSEP 做法从简——报总量与 IG）
  IG/事件：相对 ETAS_DR 与 GSF_ISO 的信息增益
产出：out/refs_v2_results.json + out/refs_v2_report.md
"""
import csv, json, os, time
import numpy as np
import h5py
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = r"D:\KimiData\kimi\tasks\2026-12-11\21-24-13-53f2003b\pack\上帝之石计划_迁移包\11_CSEP回溯基线\data"
OUT = os.path.join(DATA, "out")
os.makedirs(OUT, exist_ok=True)

MODELS = {
    "ETAS_DR_Md3": "ETAS_DROneDayMd3_1day.hdf5",
    "GSF_ISO": "GSF_ISO_1day.hdf5",
    "GSF_ANISO": "GSF_ANISO_1day.hdf5",
}
MAG_LO_EVAL, DEP_HI_EVAL = 3.95, 30.0
LOG_TINY = np.log(1e-300)


def list_days(h5_path):
    out = {}
    with h5py.File(h5_path, "r") as f:
        for year in f.keys():
            for month in f[year].keys():
                for fk in f[year][month].keys():
                    p = fk.split("_")
                    # 形如 ..._<mm>_<dd>_<yyyy>-fromXML_dat：从尾部解析
                    mm, dd = int(p[-4]), int(p[-3])
                    yyyy = int(p[-2].split("-")[0])
                    out[f"{yyyy:04d}-{mm:02d}-{dd:02d}"] = (year, month, fk)
    return out


def main():
    t0 = time.time()
    # ---- 网格（首日 ETAS 表）----
    days_map = {m: list_days(os.path.join(DATA, fn))
                for m, fn in MODELS.items()}
    for m, dd in days_map.items():
        ds = sorted(dd)
        print(f"{m}: {len(dd)} 天, {ds[0]} → {ds[-1]}", flush=True)

    with h5py.File(os.path.join(DATA, MODELS["ETAS_DR_Md3"]), "r") as f:
        y, mo, fk = days_map["ETAS_DR_Md3"][sorted(days_map["ETAS_DR_Md3"])[0]]
        tab0 = f[y][mo][fk][:]
    cells = {}
    for i in range(tab0.shape[0]):
        cells[(round(float(tab0[i, 0]), 4),
               round(float(tab0[i, 2]), 4))] = None
    cell_list = sorted(cells)
    cell_idx = {c: i for i, c in enumerate(cell_list)}
    dh = round(float(tab0[0, 1] - tab0[0, 0]), 4)
    mags_lo = sorted(set(np.round(tab0[:, 6].astype(float), 4)))
    nm = len(mags_lo)
    ncells = len(cell_list)
    print(f"网格: {ncells} 单元 × {nm} 震级档, dh={dh}, "
          f"震级档 {mags_lo[0]}..{mags_lo[-1]}", flush=True)

    # ---- 事件 → (日, 单元, 震级档) ----
    ev_by_day = {}
    n_skip = n_mag = 0
    with open(os.path.join(DATA, "comcat_ca_1985_2018.csv"), newline="") as fo:
        for r in csv.DictReader(fo):
            m = float(r["mag"]); d = float(r["depth"])
            if m < MAG_LO_EVAL or d > DEP_HI_EVAL:
                n_mag += 1
                continue
            day = r["origin_time"][:10]
            ck = (round(np.floor(float(r["lon"]) / dh) * dh, 4),
                  round(np.floor(float(r["lat"]) / dh) * dh, 4))
            c = cell_idx.get(ck)
            if c is None:
                n_skip += 1
                continue
            mb = min(int(np.searchsorted(mags_lo, m, side="right") - 1), nm - 1)
            ev_by_day.setdefault(day, []).append((c, mb))
    print(f"评测事件(mag≥{MAG_LO_EVAL},dep≤{DEP_HI_EVAL}): "
          f"{sum(len(v) for v in ev_by_day.values())}, "
          f"网格内过滤: {n_mag}, 网格外: {n_skip}", flush=True)

    common = set.intersection(*[set(v) for v in days_map.values()])
    days = sorted(common)
    print(f"共同评测日: {len(days)}, {days[0]} → {days[-1]}", flush=True)

    # ---- 行索引（cell, mag_bin) → row ----
    row_of = {}
    h5s = {}
    for m, fn in MODELS.items():
        h5s[m] = h5py.File(os.path.join(DATA, fn), "r")
        y, mo, fk = days_map[m][days[0]]
        tab = h5s[m][y][mo][fk][:]
        key = {}
        for i in range(tab.shape[0]):
            c = cell_idx.get((round(float(tab[i, 0]), 4),
                              round(float(tab[i, 2]), 4)))
            if c is None:
                continue
            mb = min(int(np.searchsorted(mags_lo, float(tab[i, 6]) + 1e-9,
                                         side="right") - 1), nm - 1)
            key[(c, mb)] = i
        row_of[m] = key
        print(f"{m}: 行索引 {len(key)} 条", flush=True)

    res = {m: dict(n=[], quant=[], ll=[], exp=[]) for m in MODELS}
    for di, d in enumerate(days):
        evs_d = ev_by_day.get(d, [])
        for m in MODELS:
            y, mo, fk = days_map[m][d]
            rates = h5s[m][y][mo][fk][:, 8].astype(np.float64)
            Lam = float(rates.sum())
            s = -Lam
            for (c, mb) in evs_d:
                i = row_of[m].get((c, mb))
                r = rates[i] if i is not None else 0.0
                s += np.log(r) if r > 0 else LOG_TINY
            q = float(stats.poisson.cdf(len(evs_d), Lam))
            res[m]["n"].append(len(evs_d))
            res[m]["quant"].append(q)
            res[m]["ll"].append(float(s))
            res[m]["exp"].append(Lam)
        if di % 100 == 0:
            print(f"[{di}/{len(days)}] {(time.time()-t0)/60:.1f} min",
                  flush=True)
    for f in h5s.values():
        f.close()

    # ---- 汇总 ----
    Ntot = max(sum(res[m]["n"]) for m in MODELS)
    summary = {}
    for m in MODELS:
        q = np.array(res[m]["quant"]); n = np.array(res[m]["n"])
        ll = np.array(res[m]["ll"]); exp = np.array(res[m]["exp"])
        N = int(n.sum()); Lam_tot = float(exp.sum())
        # CSEP N-test（总量）：δ1 = P(X ≤ N), δ2 = P(X ≥ N)
        d1 = float(stats.poisson.cdf(N, Lam_tot))
        d2 = float(stats.poisson.sf(N - 1, Lam_tot))
        # 分位数均匀性 KS
        ks = float(stats.kstest(q, "uniform").pvalue)
        summary[m] = dict(
            days=len(days), obs_total=N, exp_total=Lam_tot,
            ntest_pass_frac=float(np.mean((q > 0.025) & (q < 0.975))),
            ntest_delta1=d1, ntest_delta2=d2,
            ntest_pass_csep=bool(0.025 < d1 and 0.025 < d2),
            quantile_ks_p=ks,
            ll_total=float(ll.sum()),
            ll_per_day=float(ll.mean()),
        )
    for m in MODELS:
        summary[m]["IG_per_eq_vs_ETAS"] = (
            (summary[m]["ll_total"] - summary["ETAS_DR_Md3"]["ll_total"]) / Ntot)
        summary[m]["IG_per_eq_vs_GSF_ISO"] = (
            (summary[m]["ll_total"] - summary["GSF_ISO"]["ll_total"]) / Ntot)

    json.dump(dict(days=[days[0], days[-1]], n_days=len(days),
                   protocol=dict(mag_lo=MAG_LO_EVAL, dep_hi=DEP_HI_EVAL,
                                 window="3-model common days"),
                   summary=summary,
                   per_day={m: res[m] for m in MODELS}),
              open(os.path.join(OUT, "refs_v2_results.json"), "w",
                   encoding="utf-8"), indent=1)

    lines = ["# CSEP 回溯基线评测 v2（三参考模型 vs comcat）", "",
             f"窗口: {days[0]} → {days[-1]}（{len(days)} 天，三模型共同日）",
             f"评测事件: mag≥{MAG_LO_EVAL}, depth≤{DEP_HI_EVAL} km, "
             f"网格内总计 {Ntot}", "",
             "| 模型 | 期望总数 | 观测总数 | 逐日N-test通过率 | δ1 | δ2 | "
             "CSEP N-test | 分位KS p | LL总计 | IG/事件 vs ETAS | vs GSF_ISO |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for m in MODELS:
        s = summary[m]
        lines.append(
            f"| {m} | {s['exp_total']:.1f} | {s['obs_total']} | "
            f"{s['ntest_pass_frac']:.3f} | {s['ntest_delta1']:.4f} | "
            f"{s['ntest_delta2']:.4f} | "
            f"{'通过' if s['ntest_pass_csep'] else '否决'} | "
            f"{s['quantile_ks_p']:.3f} | {s['ll_total']:.1f} | "
            f"{s['IG_per_eq_vs_ETAS']:+.4f} | {s['IG_per_eq_vs_GSF_ISO']:+.4f} |")
    open(os.path.join(OUT, "refs_v2_report.md"), "w",
         encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print("DONE", f"{(time.time()-t0)/60:.1f} min")


if __name__ == "__main__":
    main()
