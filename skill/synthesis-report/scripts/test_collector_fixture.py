#!/usr/bin/env python
"""Exercise collection using disposable, explicitly synthetic schema fixtures only.

No model or chemistry predictor is imported or run. All fixture files live in a
temporary directory and are removed automatically when this script exits.
"""
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def main():
    script_dir = Path(__file__).resolve().parent
    collector = script_dir / "collect_model_outputs.py"
    with tempfile.TemporaryDirectory(prefix="synthetic-collector-fixture-") as temp:
        root = Path(temp) / "fixture"
        raw = root / "raw"
        raw.mkdir(parents=True)
        write_json(root / "fixture_notice.json", {
            "scope": "synthetic_schema_test_only",
            "warning": "No chemistry prediction was run; all numeric values are mock placeholders.",
        })
        write_json(root / "input.json", {"name": "synthetic fixture", "smiles": "CC=O"})
        write_json(root / "names.json", {
            "compounds": {
                "CCO": {"ko": "테스트 물질 A"}, "CC=O": {"ko": "테스트 물질 B"},
                "O": {"ko": "테스트 용매"},
            },
            "reaction_classes": {"test-class": "테스트 분류"},
        })
        write_json(raw / "route_reactions.json", [{
            "forward_step": 1, "unique_reaction_id": "fixture-step-1",
            "forward_reaction_smiles": "CCO>>CC=O", "supported_reaction_class": "test-class",
            "retrosynthetic_depth": 1,
        }])
        write_json(raw / "aizynth_summary.json", {
            "target_smiles": "CC=O", "target_in_original_stock": False,
            "aizynthfinder_version": "fixture", "policy": "fixture",
            "search_limits": {"iterations": 1, "seconds": 1, "max_transforms": 1, "seed": 1},
            "route_count": 1, "stock_solved_multistep_route_count": 1,
            "selected_stock_sources": ["fixture"], "catalog_entry_count": 0,
            "statistics": {"number_of_routes": 1, "number_of_solved_routes": 1},
        })
        write_json(raw / "aizynth_plain_summary.json", {
            "selected_expansion_policy": "fixture", "selected_stock": "fixture",
            "limits": {"iteration_limit": 1, "time_limit_seconds": 1},
            "statistics": {"top_score": 0.5, "number_of_steps": 1, "precursors_in_stock": "CCO"},
            "multistep_solved_route_indices": [0],
        })
        write_json(raw / "aizynth_route.json", {"children": [{
            "type": "reaction", "metadata": {"policy_name": "fixture-policy",
                "policy_probability": 0.5, "classification": "fixture-template"}, "children": [],
        }]})
        write_json(raw / "aizynth_catalog_stock.json", {"entries": []})
        write_json(raw / "askcos_raw.json", [{
            "unique_reaction_id": "fixture-step-1", "status": "real_inference",
            "response": [{"agents": [{"role": "SOLVENT", "smi_or_name": "O"}],
                          "temperature": 298.15, "score": 0.5}],
        }])
        with (raw / "parrot_raw.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["rxn_smiles", "top-k", "catalyst1", "solvent1", "solvent2", "reagent1", "reagent2", "scores"])
            writer.writerow(["CCO>>CC=O", "top-1", "", "O", "", "", "", "0.4"])
        write_json(raw / "rxn_yield_route_results.json", {
            "model": "fixture", "output_scale": "synthetic_placeholder",
            "route_step_results": [{"unique_step_id": "fixture-step-1", "raw_model_output": 0.1,
                                     "applicable": True, "applicability_reason": "fixture only"}],
        })
        write_json(raw / "drfp_fingerprints.json", {
            "representation": "DRFP", "n_bits": 4,
            "reactions": [{"unique_step_id": "fixture-step-1", "reaction_smiles": "CCO>>CC=O",
                           "fingerprint": [1, 0, 1, 0]}],
        })
        write_json(raw / "synthex_raw.json", {"fixture_only": True, "route_candidates": []})
        write_json(raw / "program_run_status.json", {
            name: {"status": "not_run", "scope": "synthetic_fixture_only"}
            for name in ("AiZynthFinder", "SynthEx", "ASKCOS", "Parrot", "RXN Yield", "DRFP")
        })

        result = subprocess.run([sys.executable, str(collector), "--dir", str(root)],
                                capture_output=True, text=True)
        if result.returncode != 0:
            raise SystemExit("fixture collection failed\n" + result.stdout + result.stderr)
        summary = json.loads((root / "summary.json").read_text(encoding="utf-8"))
        assert summary["route"]["steps"][0]["reaction_smiles"] == "CCO>>CC=O"
        assert "fixture-step-1" in summary["conditions"]
        assert summary["program_outputs"]["SynthEx"]["fixture_only"] is True
        assert summary["program_outputs"]["DRFP"]["reactions"][0]["fingerprint"] == [1, 0, 1, 0]
        assert summary["yields"]["per_step"]["fixture-step-1"]["rxn_yield"]["raw_model_output"] == 0.1
        assert summary["program_execution"]["collector"]["status"] == "completed"
        with (root / "tables" / "route_steps.csv").open(encoding="utf-8-sig", newline="") as f:
            assert next(csv.DictReader(f))["forward_step"] == "1"
        with (root / "tables" / "conditions_top3.csv").open(encoding="utf-8-sig", newline="") as f:
            condition_models = {row["model"] for row in csv.DictReader(f)}
            assert condition_models == {"ASKCOS", "Parrot"}
        with (root / "tables" / "yields.csv").open(encoding="utf-8-sig", newline="") as f:
            row = next(csv.DictReader(f))
            assert row["rxn_yield_output_scale"] == "synthetic_placeholder"
            assert row["drfp_raw_percent"] == ""
        status = json.loads((root / "raw" / "program_status.json").read_text(encoding="utf-8"))
        assert all(t["execution_status"] == "not_run" for t in status["tools"].values())
        assert all(t["status"] == "output_present" for t in status["tools"].values())
        stage_root = Path(temp) / "staging_case"
        (stage_root / "raw").mkdir(parents=True)
        write_json(stage_root / "input.json", {"name": "synthetic staging case", "smiles": "CC=O"})
        source = Path(temp) / "synthex_native_fixture.json"
        write_json(source, {"fixture_only": True})
        manifest = Path(temp) / "manifest.json"
        write_json(manifest, {"files": {"synthex_raw.json": str(source)}})
        staged = subprocess.run([sys.executable, str(collector), "--dir", str(stage_root),
                                 "--manifest", str(manifest)], capture_output=True, text=True)
        assert staged.returncode == 2, "incomplete staging case should be blocked"
        assert (stage_root / "raw" / "synthex_raw.json").read_bytes() == source.read_bytes()
        assert not (stage_root / "summary.json").exists(), "incomplete outputs must not be consolidated"
        print("PASS: synthetic schema fixture collected route, conditions, yields and provenance")
        print("PASS: run status remained not_run; no model was invoked")
        print("PASS: manifest staging copied a declared output; incomplete toolset stayed blocked")
        print("PASS: temporary fixture is removed on exit")


if __name__ == "__main__":
    main()
