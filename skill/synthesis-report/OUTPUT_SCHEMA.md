# Model output collection contract

All files below belong under `results/<target>/raw/`. Keep each program's untouched
stdout/stderr or native result alongside its normalized file. The collector must not
convert a missing result into a prediction.

## Run evidence and output presence

## Staging and schema validation

Each tool can keep its native files wherever it already writes them. To stage selected
files without changing those sources, provide a JSON manifest mapping canonical
destination names to source paths:

```json
{
  "files": {
    "parrot_raw.csv": "C:/path/to/native/parrot_output.csv",
    "synthex_raw.json": "C:/path/to/native/synthex_result.json"
  }
}
```

Run `python collect_model_outputs.py --dir results/<target> --manifest path/to/manifest.json`.
The staging step only accepts documented canonical names and refuses to overwrite an
existing `raw/` file. It copies the declared files byte-for-byte; it does not transform
native formats. The source must already meet the canonical schema. It then validates
formats and step IDs and writes `raw/program_status.json`. It does not recursively scan
unrelated folders or invoke a predictor. Without a manifest, it validates the already
staged `raw/` files.

Validation follows the current `collect_results.py` reads, including ASKCOS as a list
of entries with `unique_reaction_id` (not a dictionary), exact reaction-key matching
for Parrot, per-step ID matching for yield files, and the required fields read later by
the collector. A present but malformed file is reported as `schema_status: "invalid"`.

`program_run_status.json` records execution independently from file presence:

```json
{
  "DRFP": {
    "status": "completed",
    "exit_code": 0,
    "input_file": "raw/drfp_input.json",
    "output_files": ["raw/drfp_route_results.json"],
    "scope": "safe_smoke"
  }
}
```

Use `completed`, `failed`, `not_run`, or `blocked_auth`; record a real exit code only
when a process was actually run. `collect_model_outputs.py` reports this evidence
separately from whether its expected files exist. It invokes `collect_results.py`
only when all expected files are present.

## Inputs consumed by the existing collector

* AiZynthFinder: `aizynth_summary.json`, `aizynth_plain_summary.json`,
  `aizynth_route.json`, `aizynth_catalog_stock.json`, `route_reactions.json`.
  `route_reactions.json` is an ordered list with `forward_step`,
  `unique_reaction_id`, `forward_reaction_smiles`, `supported_reaction_class`,
  and `retrosynthetic_depth`. `names.json` and target `input.json` stay at
  `results/<target>/`.
* ASKCOS: `askcos_raw.json`, keyed per `unique_reaction_id`; each entry has
  `status: "real_inference"` and `response` candidates containing `agents`,
  `temperature`, and `score`.
* Parrot: `parrot_raw.csv`, first column is the exact forward reaction SMILES;
  remaining columns include `top-k`, `catalyst1`, `solvent1`, `solvent2`,
  `reagent1`, `reagent2`, and `scores`. Native `rxn_smiles` output must be
  placed as the first/key column without changing its value.
* Optional legacy yield additions: `yieldbert_route_results.json`,
  `drfp_route_results.json`, and `drfp_heldout_metrics.json`. Yield-BERT and a
  DRFP-feature-based yield model are not the same as the six specified tools;
  neither is required to collect outputs from those six programs. If an
  optional DRFP yield model is supplied, both DRFP yield files are required.

## Six-program extensions

* RXN Yield normalized output: `rxn_yield_route_results.json`, with
  `route_step_results` list entries keyed by `unique_step_id`, and fields
  `raw_model_output` (numeric, model-native scale), `applicable` (boolean),
  and optional `applicability_reason`. `output_scale` must describe the native
  model output; do not call it a percentage unless the official model output
  and calibration support that interpretation. The current collector writes
  these values as separate columns in `tables/yields.csv`.
* SynthEx: `synthex_raw.json` keeps a JSON copy of its native route result.
  The consolidated `summary.json` retains it under `program_outputs.SynthEx`;
  route data is not merged into AiZynthFinder's route ranking.
* DRFP fingerprint output: `drfp_fingerprints.json` is an object with
  `representation: "DRFP"`, integer `n_bits`, and `reactions` entries holding
  `unique_step_id`, exact `reaction_smiles`, and a bit vector `fingerprint` of
  length `n_bits`. The consolidated `summary.json` retains this under
  `program_outputs.DRFP`. A fingerprint alone is not a yield estimate.
  `drfp_route_results.json` is only appropriate when a separately documented
  yield model using DRFP features produced those predictions.

`make_figures.py` consumes the route and condition sections. Its yield figure
still requires Yield-BERT in-domain controls; stage 4 does not create those or
run figure generation. `check_numbers.py` scans JSON/CSV under the target
results directory, including normalized RXN Yield table columns.

`test_collector_fixture.py` runs a temporary, explicitly synthetic schema fixture
through the collector. It represents all six outputs structurally but does not
include optional Yield-BERT or DRFP yield-model results. The fixture is deleted
automatically and no model is run.
