#!/usr/bin/env python
"""Validate collected model outputs, record per-program evidence, then run the project collector.

This gate never invents missing model results. It writes raw/program_status.json, and only
invokes collect_results.py when every input required by that existing collector is present.
"""
import argparse
import json
import csv
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REQUIRED = {
    "AiZynthFinder": ["aizynth_summary.json", "aizynth_plain_summary.json", "aizynth_route.json",
                      "aizynth_catalog_stock.json", "route_reactions.json"],
    "ASKCOS": ["askcos_raw.json"],
    "Parrot": ["parrot_raw.csv"],
    "RXN Yield": ["rxn_yield_route_results.json"],
    "DRFP": ["drfp_fingerprints.json"],
    "SynthEx": ["synthex_raw.json"],
}
# These optional files describe additional yield models, not outputs of the six required tools.
OPTIONAL_YIELD_FILES = {"yieldbert_route_results.json", "drfp_route_results.json", "drfp_heldout_metrics.json"}
ALLOWED_DESTINATIONS = {n for files in REQUIRED.values() for n in files} | OPTIONAL_YIELD_FILES


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def stage_manifest(raw, manifest_path):
    """Copy declared native outputs into canonical raw names without overwriting files."""
    if not manifest_path:
        return []
    manifest = load_json(manifest_path)
    mapping = manifest.get("files")
    if not isinstance(mapping, dict):
        raise ValueError("manifest must contain a 'files' object mapping canonical names to source paths")
    staged = []
    plan = []
    for dest_name, source_value in mapping.items():
        if dest_name not in ALLOWED_DESTINATIONS:
            raise ValueError("unsupported canonical output name: %s" % dest_name)
        source = Path(source_value).expanduser().resolve()
        dest = raw / dest_name
        if not source.is_file():
            raise FileNotFoundError("declared output not found: %s" % source)
        if dest.exists():
            raise FileExistsError("refusing to overwrite existing output: %s" % dest)
        plan.append((source, dest, dest_name))
    for source, dest, dest_name in plan:
        shutil.copy2(str(source), str(dest))
        staged.append(dest_name)
    return staged


def validate_outputs(raw, root):
    errors = {name: [] for name in REQUIRED}
    errors["Yield-BERT (legacy)"] = []
    try:
        inp = load_json(root / "input.json")
        if not isinstance(inp.get("smiles"), str) or not inp["smiles"]:
            errors["AiZynthFinder"].append("input.json requires non-empty smiles")
        names = load_json(root / "names.json") if (root / "names.json").exists() else None
        if names is not None and not all(k in names for k in ("compounds", "reaction_classes")):
            errors["AiZynthFinder"].append("names.json requires compounds and reaction_classes")
    except Exception as exc:
        errors["AiZynthFinder"].append("project input/name schema: %s" % type(exc).__name__)

    steps = []
    try:
        steps = load_json(raw / "route_reactions.json")
        required = {"forward_step", "unique_reaction_id", "forward_reaction_smiles",
                    "supported_reaction_class", "retrosynthetic_depth"}
        if not isinstance(steps, list) or not steps:
            raise ValueError("must be a non-empty list")
        for i, step in enumerate(steps):
            if not isinstance(step, dict) or not required.issubset(step):
                raise ValueError("step %d missing required fields" % i)
        ids = [s["unique_reaction_id"] for s in steps]
        if len(ids) != len(set(ids)):
            raise ValueError("unique_reaction_id values must be unique")
        if names is not None:
            unknown = sorted({s["supported_reaction_class"] for s in steps} - set(names["reaction_classes"]))
            if unknown:
                raise ValueError("reaction classes missing from names.json: %s" % unknown)
    except Exception as exc:
        errors["AiZynthFinder"].append("route_reactions.json: %s" % str(exc))
        ids = []

    def json_object(filename, tool, required_keys=()):
        try:
            value = load_json(raw / filename)
            if not isinstance(value, dict) or not set(required_keys).issubset(value):
                raise ValueError("expected JSON object with keys %s" % ", ".join(required_keys))
            return value
        except Exception as exc:
            errors[tool].append("%s: %s" % (filename, str(exc)))
            return None

    az = json_object("aizynth_summary.json", "AiZynthFinder", (
        "target_smiles", "target_in_original_stock", "aizynthfinder_version", "policy",
        "search_limits", "route_count", "stock_solved_multistep_route_count",
        "selected_stock_sources", "catalog_entry_count", "statistics"))
    if az:
        for section, keys in (("search_limits", {"iterations", "seconds", "max_transforms", "seed"}),
                              ("statistics", {"number_of_routes", "number_of_solved_routes"})):
            if not isinstance(az.get(section), dict) or not keys.issubset(az[section]):
                errors["AiZynthFinder"].append("aizynth_summary.json has incomplete %s" % section)
    if az and "smiles" in locals() and az["target_smiles"] != inp["smiles"]:
        errors["AiZynthFinder"].append("summary target_smiles differs from input.json")
    plain = json_object("aizynth_plain_summary.json", "AiZynthFinder", (
        "selected_expansion_policy", "selected_stock", "limits", "statistics", "multistep_solved_route_indices"))
    if plain:
        if not {"iteration_limit", "time_limit_seconds"}.issubset(plain.get("limits", {})):
            errors["AiZynthFinder"].append("aizynth_plain_summary.json has incomplete limits")
        if not {"top_score", "number_of_steps", "precursors_in_stock"}.issubset(plain.get("statistics", {})):
            errors["AiZynthFinder"].append("aizynth_plain_summary.json has incomplete statistics")
    tree = json_object("aizynth_route.json", "AiZynthFinder", ("children",))
    catalog = json_object("aizynth_catalog_stock.json", "AiZynthFinder", ("entries",))
    if catalog and not isinstance(catalog["entries"], list):
        errors["AiZynthFinder"].append("aizynth_catalog_stock.json entries must be a list")
    if tree and ids:
        # The route tree may be empty for an unsolved target; route_reactions still cannot be fabricated.
        if not isinstance(tree["children"], list):
            errors["AiZynthFinder"].append("aizynth_route.json children must be a list")
        else:
            reaction_depths = set()
            def inspect_tree(node, depth=1):
                if not isinstance(node, dict) or not isinstance(node.get("children", []), list):
                    raise ValueError("tree nodes require a children list")
                for child in node.get("children", []):
                    if not isinstance(child, dict):
                        raise ValueError("tree child must be an object")
                    if child.get("type") == "reaction":
                        meta = child.get("metadata", {})
                        if not {"policy_name", "policy_probability", "classification"}.issubset(meta):
                            raise ValueError("reaction metadata missing policy_name/policy_probability/classification")
                        reaction_depths.add(depth)
                        for sub in child.get("children", []):
                            inspect_tree(sub, depth + 1)
                    else:
                        inspect_tree(child, depth)
            try:
                inspect_tree(tree)
                for step in steps:
                    if step["retrosynthetic_depth"] not in reaction_depths:
                        raise ValueError("no reaction node for depth %s" % step["retrosynthetic_depth"])
            except Exception as exc:
                errors["AiZynthFinder"].append("aizynth_route.json: %s" % exc)
    if catalog and isinstance(catalog.get("entries"), list):
        for entry in catalog["entries"]:
            if not isinstance(entry, dict) or not {"smiles", "catalog_source", "catalog_product_id"}.issubset(entry):
                errors["AiZynthFinder"].append("catalog entry missing smiles/catalog_source/catalog_product_id")
                break

    ask = None
    try:
        ask = load_json(raw / "askcos_raw.json")
        if not isinstance(ask, list):
            raise ValueError("expected a list keyed by each entry's unique_reaction_id")
        ask_by_id = {e["unique_reaction_id"]: e for e in ask if isinstance(e, dict) and "unique_reaction_id" in e}
        for sid in ids:
            entry = ask_by_id.get(sid)
            if (not isinstance(entry, dict) or entry.get("status") != "real_inference"
                    or not isinstance(entry.get("response"), list) or not entry["response"]):
                errors["ASKCOS"].append("missing real_inference response for %s" % sid)
                continue
            for cand in entry["response"]:
                if not isinstance(cand, dict) or not {"agents", "temperature", "score"}.issubset(cand):
                    errors["ASKCOS"].append("malformed candidate for %s" % sid)
                    break
                if not isinstance(cand["agents"], list) or any(
                        not isinstance(agent, dict) or "smi_or_name" not in agent for agent in cand["agents"]):
                    errors["ASKCOS"].append("malformed agents for %s" % sid)
                    break
                if any(isinstance(cand[k], bool) or not isinstance(cand[k], (int, float))
                       for k in ("temperature", "score")):
                    errors["ASKCOS"].append("temperature/score must be numeric for %s" % sid)
                    break
    except Exception as exc:
        errors["ASKCOS"].append("askcos_raw.json: %s" % str(exc))

    parrot_path = raw / "parrot_raw.csv"
    if parrot_path.exists():
        try:
            with parrot_path.open(encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                fields = reader.fieldnames or []
                required = {"top-k", "catalyst1", "solvent1", "solvent2", "reagent1", "reagent2", "scores"}
                if not fields or fields[0] not in ("rxn_smiles", "reaction_smiles", "rxn") or not required.issubset(fields):
                    raise ValueError("first column must be reaction SMILES and condition/rank/score columns must exist")
                rows = list(reader)
                keys = {row.get(fields[0], "") for row in rows}
                for row in rows:
                    try:
                        int(row["top-k"].split("-")[1])
                        float(row["scores"])
                    except Exception:
                        errors["Parrot"].append("Parrot rank/score must be parseable")
                        break
                for sid in ids:
                    if sid not in keys:
                        step = next(s for s in steps if s["unique_reaction_id"] == sid)
                        if step["forward_reaction_smiles"] not in keys:
                            errors["Parrot"].append("no rows for reaction %s" % sid)
        except Exception as exc:
            errors["Parrot"].append("parrot_raw.csv: %s" % str(exc))

    for filename, tool, list_key, required_fields in (
        ("rxn_yield_route_results.json", "RXN Yield", "route_step_results", {"unique_step_id", "raw_model_output", "applicable"}),
        ("drfp_route_results.json", "DRFP", "route_step_results", {"unique_step_id", "raw_model_output_percent", "applicable_as_yield_prediction", "applicability_reason", "tree_prediction_standard_deviation_percentage_points"}),
        ("yieldbert_route_results.json", "Yield-BERT (legacy)", "route_step_results", {"unique_step_id", "raw_model_output_percent", "applicable_as_yield_prediction"}),
    ):
        p = raw / filename
        if not p.exists():
            continue
        error_tool = tool
        data = json_object(filename, error_tool, (list_key,))
        if data:
            if filename == "drfp_route_results.json" and not isinstance(data.get("route_ranking_permitted"), bool):
                errors[error_tool].append("drfp_route_results.json requires boolean route_ranking_permitted")
            if filename == "yieldbert_route_results.json" and not isinstance(data.get("route_ranking_permitted"), bool):
                errors[error_tool].append("yieldbert_route_results.json requires boolean route_ranking_permitted")
            rows = data[list_key]
            if not isinstance(rows, list):
                errors[error_tool].append("%s %s must be a list" % (filename, list_key))
            else:
                for row in rows:
                    if not isinstance(row, dict) or not required_fields.issubset(row):
                        errors[error_tool].append("%s has an entry missing %s" % (filename, sorted(required_fields)))
                        break
                    if filename == "rxn_yield_route_results.json":
                        value = row["raw_model_output"]
                        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isinstance(row["applicable"], bool):
                            errors[error_tool].append("RXN Yield raw_model_output must be numeric and applicable boolean")
                            break
                row_ids = {r.get("unique_step_id") for r in rows if isinstance(r, dict)}
                if ids and row_ids != set(ids):
                    errors[error_tool].append("%s step IDs do not match route_reactions.json" % filename)
        if filename == "rxn_yield_route_results.json" and data and not isinstance(data.get("output_scale"), str):
            errors["RXN Yield"].append("rxn_yield_route_results.json requires string output_scale")

    metrics = raw / "drfp_heldout_metrics.json"
    if metrics.exists():
        json_object("drfp_heldout_metrics.json", "DRFP", (
            "dataset", "train_plus_validation_samples", "test_samples", "fingerprint_dimensions",
            "random_forest_trees", "drfp_random_forest_mae_percentage_points",
            "drfp_random_forest_r2", "mean_baseline_mae_percentage_points"))

    sx = raw / "synthex_raw.json"
    if sx.exists():
        value = json_object("synthex_raw.json", "SynthEx")
        if value is not None and not value:
            errors["SynthEx"].append("synthex_raw.json must not be empty")

    drfp_fp = raw / "drfp_fingerprints.json"
    if drfp_fp.exists():
        value = json_object("drfp_fingerprints.json", "DRFP", ("representation", "n_bits", "reactions"))
        if value is not None:
            if value["representation"] != "DRFP" or not isinstance(value["n_bits"], int) or not isinstance(value["reactions"], list):
                errors["DRFP"].append("drfp_fingerprints.json must describe DRFP bit vectors and reactions")
            else:
                entries = value["reactions"]
                required = {"unique_step_id", "reaction_smiles", "fingerprint"}
                for entry in entries:
                    vector = entry.get("fingerprint") if isinstance(entry, dict) else None
                    if (not isinstance(entry, dict) or not required.issubset(entry)
                            or not isinstance(vector, list) or len(vector) != value["n_bits"]
                            or any(bit not in (0, 1, False, True) for bit in vector)):
                        errors["DRFP"].append("invalid DRFP fingerprint entry/bit vector")
                        break
                if ids and {e.get("unique_step_id") for e in entries if isinstance(e, dict)} != set(ids):
                    errors["DRFP"].append("DRFP fingerprint step IDs do not match route_reactions.json")

    # Only validate a run log when present; never infer that a process ran from output files.
    log_path = raw / "program_run_status.json"
    if log_path.exists():
        try:
            log = load_json(log_path)
            allowed = {"completed", "failed", "not_run", "blocked_auth"}
            if not isinstance(log, dict):
                raise ValueError("must be an object keyed by program name")
            for name, entry in log.items():
                if name not in REQUIRED or not isinstance(entry, dict) or entry.get("status") not in allowed:
                    errors[name if name in errors else "AiZynthFinder"].append("invalid run evidence entry: %s" % name)
        except Exception as exc:
            errors["AiZynthFinder"].append("program_run_status.json: %s" % str(exc))
    return errors


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", required=True, type=Path)
    ap.add_argument("--manifest", type=Path, help="JSON map of canonical output filenames to existing source paths")
    args = ap.parse_args()
    root = args.dir.resolve()
    raw = root / "raw"
    if not (root / "input.json").is_file():
        ap.error("input.json not found: %s" % root)
    missing_project_files = [n for n in ("names.json",) if not (root / n).is_file()]
    if not raw.is_dir():
        raw.mkdir(parents=True, exist_ok=True)

    try:
        staged = stage_manifest(raw, args.manifest.resolve() if args.manifest else None)
    except Exception as exc:
        ap.error("could not stage declared outputs: %s: %s" % (type(exc).__name__, exc))

    run_log_path = raw / "program_run_status.json"
    try:
        run_log = load_json(run_log_path) if run_log_path.exists() else {}
        run_log_error = None
    except Exception as exc:
        run_log, run_log_error = {}, "%s: %s" % (type(exc).__name__, exc)

    schema_errors = validate_outputs(raw, root)
    if run_log_error:
        schema_errors["AiZynthFinder"].append("program_run_status.json: " + run_log_error)
    tools = {}
    for name, files in REQUIRED.items():
        present = [f for f in files if (raw / f).is_file()]
        tools[name] = {
            "status": "output_present" if len(present) == len(files) else "incomplete",
            "schema_status": "valid" if not schema_errors[name] else "invalid",
            "schema_errors": schema_errors[name],
            "execution_status": run_log.get(name, {}).get("status", "not_recorded"),
            "run_evidence": run_log.get(name),
            "required_files": files,
            "present_files": present,
            "missing_files": [f for f in files if f not in present],
            "execution_claim": "not_inferred_from_file_presence",
        }

    optional_yield_present = {f for f in OPTIONAL_YIELD_FILES if (raw / f).is_file()}
    optional_yield_errors = []
    if ("drfp_route_results.json" in optional_yield_present) != ("drfp_heldout_metrics.json" in optional_yield_present):
        optional_yield_errors.append("optional DRFP yield-model results and metrics must be supplied together")
    optional_yield_errors += schema_errors["Yield-BERT (legacy)"]
    legacy_schema_errors = schema_errors["Yield-BERT (legacy)"]
    ready = (all(v["status"] == "output_present" and v["schema_status"] == "valid" for v in tools.values())
             and not optional_yield_errors and not missing_project_files)
    report = {
        "schema_version": 1,
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "target": str(root),
        "tools": tools,
        "collector": {
            "status": "ready" if ready else "blocked_missing_or_invalid_outputs",
            "optional_yield_files_present": sorted(optional_yield_present),
            "optional_yield_schema_errors": optional_yield_errors,
            "missing_project_files": missing_project_files,
            "legacy_schema_errors": legacy_schema_errors,
            "note": "Yield-BERT and DRFP-based yield-model files are optional; they are distinct from the six required tools' outputs.",
        },
        "run_log_file": str(run_log_path) if run_log_path.exists() else None,
        "manifest_staged_files": staged,
    }
    status_path = raw / "program_status.json"
    status_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Program output status written:", status_path)
    for name, state in tools.items():
        print("%s: %s (%d/%d files)" %
              (name, state["status"], len(state["present_files"]), len(state["required_files"])))
    if not ready:
        print("COLLECTION_NOT_RUN: required outputs are missing; existing results were not fabricated")
        return 2

    collector = Path(__file__).with_name("collect_results.py")
    proc = subprocess.run([sys.executable, str(collector), "--dir", str(root)], check=False)
    report["collector"]["status"] = "completed" if proc.returncode == 0 else "failed"
    report["collector"]["exit_code"] = proc.returncode
    status_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary_path = root / "summary.json"
    if summary_path.exists():
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        summary["program_execution"] = report
        summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
