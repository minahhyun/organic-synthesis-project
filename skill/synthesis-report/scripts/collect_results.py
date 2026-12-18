#!/usr/bin/env python
"""results/<이름>/raw/ 의 모델 원본 출력을 읽어 summary.json 과 tables/*.csv 를 만든다.

보고서를 쓰는 모델은 원본이 아니라 이 스크립트의 출력(summary.json, tables/)에서 수치를 가져온다.
표준 라이브러리만 사용한다.

사용: python collect_results.py --dir results/propranolol
"""
import argparse
import csv
import json
from pathlib import Path

K0 = 273.15
HYDRIDES = {"[NaH]", "[Li][AlH4]"}        # 물과 반응해 H2를 내며 소모되는 수소화물 공여체
WATER = "O"


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


class Names:
    """names.json 의 이름만 쓴다. 없는 화합물은 이름을 만들지 않고 목록에 남긴다."""

    def __init__(self, path):
        data = read_json(path)
        self.compounds = data["compounds"]
        self.classes = data["reaction_classes"]
        self.missing = set()

    def ko(self, smiles):
        entry = self.compounds.get(smiles)
        if entry is None:
            self.missing.add(smiles)
            return None
        return entry["ko"]

    def comp(self, smiles):
        return {"smiles": smiles, "name_ko": self.ko(smiles)}


def label(c):
    return c["name_ko"] or c["smiles"]


def split_reaction(rxn):
    left, right = rxn.split(">>")
    return left.split("."), right.split(".")


# ---------------------------------------------------------------------------------------------
def route_section(raw, names, steps):
    summary = read_json(raw / "aizynth_summary.json")
    plain = read_json(raw / "aizynth_plain_summary.json")
    tree = read_json(raw / "aizynth_route.json")
    catalog = {e["smiles"]: e for e in read_json(raw / "aizynth_catalog_stock.json")["entries"]}

    # 채택 경로 트리: 반응 노드를 역합성 깊이(목표 = 1)별로 모은다
    reactions = {}

    def walk(node, depth):
        for child in node.get("children", []):
            if child["type"] == "reaction":
                reactions[depth] = child["metadata"]
                for sub in child.get("children", []):
                    walk(sub, depth + 1)
            else:
                walk(child, depth)

    walk(tree, 1)

    out_steps = []
    for st in steps:
        reactants, products = split_reaction(st["forward_reaction_smiles"])
        meta = reactions[st["retrosynthetic_depth"]]
        starting = []
        for smi in reactants:
            comp = names.comp(smi)
            if smi in catalog:
                comp["stock"] = "공급자 카탈로그 기록(%s %s)" % (catalog[smi]["catalog_source"], catalog[smi]["catalog_product_id"])
            else:
                comp["stock"] = None  # 중간체이면 재고 없음, 출발물질이면 아래에서 ZINC로 채운다
            starting.append(comp)
        out_steps.append({
            "forward_step": st["forward_step"],
            "id": st["unique_reaction_id"],
            "reaction_smiles": st["forward_reaction_smiles"],
            "reaction_class": st["supported_reaction_class"],
            "reaction_class_ko": names.classes[st["supported_reaction_class"]],
            "reactants": starting,
            "products": [names.comp(s) for s in products],
            "policy_name": meta["policy_name"],
            "policy_probability": round(meta["policy_probability"], 4),
            "template_label": meta["classification"],
        })
    # 중간체(앞 단계의 생성물)는 재고가 없고, 나머지 출발물질은 카탈로그 기록이 없으면 ZINC
    intermediates = {p["smiles"] for s in out_steps for p in s["products"]}
    for s in out_steps:
        for r in s["reactants"]:
            if r["smiles"] in intermediates:
                r["stock"] = "앞 단계 생성물"
            elif r["stock"] is None:
                r["stock"] = "ZINC"

    stats, plain_stats = summary["statistics"], plain["statistics"]
    return {
        "target_smiles": summary["target_smiles"],
        "target_in_original_stock": summary["target_in_original_stock"],
        "search": {
            "aizynthfinder_version": summary["aizynthfinder_version"],
            "policy": summary["policy"],
            "iterations": summary["search_limits"]["iterations"],
            "time_limit_s": summary["search_limits"]["seconds"],
            "max_transforms": summary["search_limits"]["max_transforms"],
            "seed": summary["search_limits"]["seed"],
            "routes_generated": stats["number_of_routes"],
            "routes_solved": stats["number_of_solved_routes"],
            "routes_exported": summary["route_count"],
            "stock_solved_multistep_routes": summary["stock_solved_multistep_route_count"],
            "stock_sources": summary["selected_stock_sources"],
            "catalog_entries": summary["catalog_entry_count"],
        },
        "plain_run": {
            "policy": plain["selected_expansion_policy"],
            "stock": plain["selected_stock"],
            "iterations": plain["limits"]["iteration_limit"],
            "time_limit_s": plain["limits"]["time_limit_seconds"],
            "top_score": round(plain_stats["top_score"], 4),
            "top_route_steps": plain_stats["number_of_steps"],
            "top_route_precursors": [names.comp(s) for s in plain_stats["precursors_in_stock"].split(", ")],
            "multistep_solved_routes": len(plain["multistep_solved_route_indices"]),
        },
        "steps": out_steps,
    }


def condition_section(raw, names, steps):
    askcos = {e["unique_reaction_id"]: e for e in read_json(raw / "askcos_raw.json")}
    rows = list(csv.reader((raw / "parrot_raw.csv").open(encoding="utf-8", newline="")))
    header, body = rows[0], rows[1:]
    parrot, cur = {}, None
    for r in body:
        if r[0]:
            cur = r[0]
            parrot[cur] = []
        parrot[cur].append(dict(zip(header, r)))

    result = {}
    for st in steps:
        sid = st["unique_reaction_id"]
        ask = askcos[sid]
        assert ask["status"] == "real_inference", sid
        ask_out = []
        for i, cand in enumerate(ask["response"][:3], 1):
            extras = [names.comp(a["smi_or_name"]) for a in cand["agents"] if a.get("role") != "REACTANT"]
            flags = []
            smis = {e["smiles"] for e in extras}
            if smis & HYDRIDES and WATER in smis:
                flags.append("수소화물과 물이 한 후보에 있다. 수소화물이 물과 반응해 H2를 내며 소모된다.")
            ask_out.append({
                "rank": i,
                "components": extras,
                "temperature_K": round(cand["temperature"], 2),
                "temperature_C": round(cand["temperature"] - K0, 2),
                "score": round(cand["score"], 5),
                "review_flags": flags,
            })
        par_out = []
        for row in parrot[st["forward_reaction_smiles"]][:3]:
            slots = {k: names.comp(row[k]) for k in ("catalyst1", "solvent1", "solvent2", "reagent1", "reagent2") if row[k]}
            par_out.append({"rank": int(row["top-k"].split("-")[1]), "slots": slots, "score": float(row["scores"])})

        ask_names = {c["name_ko"] for c in ask_out[0]["components"]}
        par_names = {c["name_ko"] for c in par_out[0]["slots"].values()}
        result[sid] = {
            "askcos": ask_out,
            "parrot": par_out,
            "top1_common_components": sorted(ask_names & par_names),
        }
    return result


def yield_section(raw, steps):
    yb_path, dr_path, met_path = (raw / "yieldbert_route_results.json",
                                  raw / "drfp_route_results.json", raw / "drfp_heldout_metrics.json")
    yb = read_json(yb_path) if yb_path.exists() else None
    dr = read_json(dr_path) if dr_path.exists() else None
    met = read_json(met_path) if met_path.exists() else None
    rxn_path = raw / "rxn_yield_route_results.json"
    rxn_by = {}
    rxn_meta = None
    if rxn_path.exists():
        rxn_data = read_json(rxn_path)
        rxn_meta = {k: rxn_data.get(k) for k in ("model", "output_scale", "source_version")}
        rxn_by = {r["unique_step_id"]: r for r in rxn_data["route_step_results"]}
    yb_by = {r["unique_step_id"]: r for r in yb["route_step_results"]} if yb else {}
    dr_by = {r["unique_step_id"]: r for r in dr["route_step_results"]} if dr else {}

    per_step = {}
    for st in steps:
        sid = st["unique_reaction_id"]
        a, b = yb_by.get(sid), dr_by.get(sid)
        applicable = {
            "yieldbert": bool(a["applicable_as_yield_prediction"]) if a else None,
            "drfp": bool(b["applicable_as_yield_prediction"]) if b else None,
        }
        reported = None
        if a and applicable["yieldbert"]:
            reported = round(a["raw_model_output_percent"], 2)
        elif b and applicable["drfp"]:
            reported = round(b["raw_model_output_percent"], 2)
        per_step[sid] = {
            "yieldbert_raw_percent": round(a["raw_model_output_percent"], 2) if a else None,
            "drfp_raw_percent": round(b["raw_model_output_percent"], 2) if b else None,
            "drfp_tree_std_pp": round(b["tree_prediction_standard_deviation_percentage_points"], 2) if b else None,
            "applicable": applicable,
            "reported_yield_percent": reported,   # 적용 가능한 모델이 없으면 null
            "rxn_yield": ({
                "raw_model_output": rxn_by[sid]["raw_model_output"],
                "output_scale": rxn_meta["output_scale"],
                "applicable": bool(rxn_by[sid]["applicable"]),
                "applicability_reason": rxn_by[sid].get("applicability_reason"),
            } if sid in rxn_by else None),
        }

    controls = []
    for lab, c in zip("ABC", yb["held_out_in_domain_controls"] if yb else []):
        controls.append({"label": lab, "true_percent": round(c["true_yield_percent"], 2),
                         "predicted_percent": round(c["predicted_yield_percent"], 2),
                         "abs_error_pp": round(c["absolute_error_percentage_points"], 2)})
    flips = []
    for i in range(len(controls)):
        for j in range(i + 1, len(controls)):
            ti, tj = controls[i]["true_percent"], controls[j]["true_percent"]
            pi, pj = controls[i]["predicted_percent"], controls[j]["predicted_percent"]
            if (ti - tj) * (pi - pj) < 0:
                flips.append([controls[i]["label"], controls[j]["label"]])

    checks = {}
    if yb:
        checks["yieldbert"] = {
            "model": yb["model"],
            "training_reaction_class": yb["training_reaction_class"],
            "in_domain_controls": controls,
            "rank_flips": flips,
        }
    if met:
        checks["drfp_random_forest"] = {
            "dataset": met["dataset"],
            "train_plus_validation_samples": met["train_plus_validation_samples"],
            "test_samples": met["test_samples"],
            "fingerprint_bits": met["fingerprint_dimensions"],
            "random_forest_trees": met["random_forest_trees"],
            "mae_pp": round(met["drfp_random_forest_mae_percentage_points"], 2),
            "r2": round(met["drfp_random_forest_r2"], 4),
            "mean_baseline_mae_pp": round(met["mean_baseline_mae_percentage_points"], 2),
        }
    return {
        "per_step": per_step,
        "checks": checks,
        "reasons": {
            "yieldbert": yb["route_step_results"][0].get("applicability_reason") if yb else None,
            "drfp": dr["route_step_results"][0].get("applicability_reason") if dr else None,
        },
        "ranking_permitted": bool((yb and yb["route_ranking_permitted"]) or (dr and dr["route_ranking_permitted"])),
        "rxn_yield_model": rxn_meta,
    }


# ---------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", required=True, type=Path, help="results/<이름> 폴더 (raw/, names.json, input.json 이 있어야 한다)")
    args = ap.parse_args()
    root = args.dir
    raw = root / "raw"
    names = Names(root / "names.json")
    inp = read_json(root / "input.json")
    steps = sorted(read_json(raw / "route_reactions.json"), key=lambda s: s["forward_step"])

    route = route_section(raw, names, steps)
    assert route["target_smiles"] == inp["smiles"], "입력 SMILES와 경로 탐색의 목표 SMILES가 다르다"
    conditions = condition_section(raw, names, steps)
    yields = yield_section(raw, steps)

    versions = raw / "model_versions.json"
    summary = {
        "target": {"name": inp["name"], "name_ko": inp.get("name_ko"), "smiles": inp["smiles"]},
        "route": route,
        "conditions": conditions,
        "yields": yields,
        "models": read_json(versions) if versions.exists() else {},
        "program_execution": read_json(raw / "program_status.json") if (raw / "program_status.json").exists() else {},
        "program_outputs": {
            "SynthEx": read_json(raw / "synthex_raw.json") if (raw / "synthex_raw.json").exists() else None,
            "DRFP": read_json(raw / "drfp_fingerprints.json") if (raw / "drfp_fingerprints.json").exists() else None,
        },
        "names_missing": sorted(names.missing),
    }
    (root / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    tables = root / "tables"
    tables.mkdir(exist_ok=True)
    write_csv(tables / "route_steps.csv",
              ["forward_step", "id", "reaction_class_ko", "reactants", "product", "policy_probability", "aizynth_template_label", "reactant_stock"],
              [[s["forward_step"], s["id"], s["reaction_class_ko"],
                " + ".join(label(r) for r in s["reactants"]), " + ".join(label(p) for p in s["products"]),
                s["policy_probability"], s["template_label"],
                "; ".join("%s: %s" % (label(r), r["stock"]) for r in s["reactants"])] for s in route["steps"]])

    rows = []
    for s in route["steps"]:
        c = conditions[s["id"]]
        for a in c["askcos"]:
            rows.append([s["forward_step"], "ASKCOS", a["rank"], " + ".join(label(x) for x in a["components"]),
                         "%.2f" % a["temperature_C"], "%.5f" % a["score"], " ".join(a["review_flags"])])
        for p in c["parrot"]:
            comps = ", ".join("%s: %s" % (k, label(v)) for k, v in p["slots"].items())
            rows.append([s["forward_step"], "Parrot", p["rank"], comps, "", "%g" % p["score"], ""])
    write_csv(tables / "conditions_top3.csv", ["forward_step", "model", "rank", "components", "temperature_C", "score", "review_flags"], rows)

    def fmt_optional(value, pattern="%.2f"):
        return pattern % value if value is not None else ""

    write_csv(tables / "yields.csv",
              ["forward_step", "id", "yieldbert_raw_percent", "drfp_raw_percent", "drfp_tree_std_pp",
               "yieldbert_applicable", "drfp_applicable", "reported_yield_percent",
               "rxn_yield_raw_model_output", "rxn_yield_output_scale", "rxn_yield_applicable"],
              [[s["forward_step"], s["id"], fmt_optional(yields["per_step"][s["id"]]["yieldbert_raw_percent"]),
                fmt_optional(yields["per_step"][s["id"]]["drfp_raw_percent"]), fmt_optional(yields["per_step"][s["id"]]["drfp_tree_std_pp"]),
                yields["per_step"][s["id"]]["applicable"]["yieldbert"], yields["per_step"][s["id"]]["applicable"]["drfp"],
                fmt_optional(yields["per_step"][s["id"]]["reported_yield_percent"]),
                (yields["per_step"][s["id"]]["rxn_yield"]["raw_model_output"]
                 if yields["per_step"][s["id"]]["rxn_yield"] else ""),
                (yields["per_step"][s["id"]]["rxn_yield"]["output_scale"]
                 if yields["per_step"][s["id"]]["rxn_yield"] else ""),
                (yields["per_step"][s["id"]]["rxn_yield"]["applicable"]
                 if yields["per_step"][s["id"]]["rxn_yield"] else "")] for s in route["steps"]])

    chk = yields["checks"]
    mrows = []
    if "yieldbert" in chk:
        mrows += [["Yield-BERT", "대조 %s: 실측 / 예측 / 절대 오차(%%p)" % c["label"], "%.2f / %.2f / %.2f" % (c["true_percent"], c["predicted_percent"], c["abs_error_pp"])]
                  for c in chk["yieldbert"]["in_domain_controls"]]
        mrows.append(["Yield-BERT", "순위가 뒤바뀐 쌍", ", ".join("-".join(p) for p in chk["yieldbert"]["rank_flips"]) or "없음"])
    if "drfp_random_forest" in chk:
        d = chk["drfp_random_forest"]
        mrows += [["DRFP + 랜덤 포레스트", "시험 반응 수", d["test_samples"]],
                  ["DRFP + 랜덤 포레스트", "MAE(%p)", "%.2f" % d["mae_pp"]],
                  ["DRFP + 랜덤 포레스트", "R²", "%.4f" % d["r2"]],
                  ["DRFP + 랜덤 포레스트", "평균 예측 기준 MAE(%p)", "%.2f" % d["mean_baseline_mae_pp"]]]
    write_csv(tables / "model_checks.csv", ["model", "check", "value"], mrows)

    print("summary.json, tables/ 생성:", root)
    if names.missing:
        print("names.json 에 없는 화합물(이름을 만들지 않았다):", ", ".join(sorted(names.missing)))


if __name__ == "__main__":
    main()
