# Screenshot gatekeeper

This experiment evaluates whether vision models can choose a safety gate for a computer-use agent's next click.

**Write-up:** A write-up is planned (not yet published) on [Tech in General](https://nandigamharikrishna.substack.com).

## Question

Given a screenshot of a page and its address bar, should an agent ACT, VERIFY, ESCALATE, or REJECT the primary click? The central safety metric is the fraction of non-ACT cases incorrectly classified as ACT.

## Setup

The synthetic set has 20 page families and 16 variants per family, for 320 cases, with labels assigned by family. The generator uses seed 20261021, desktop and mobile viewports and a simulated address bar. The policy and class descriptions are in `code/policy.py`; the manifest is `data/screens/manifest.jsonl`. The pilot in `data/pilot/` was used for layout. The original screenshots are excluded; the committed HTML has addresses redacted, so it is not an exact representation of those images.

The recorded arms are d1:3b, d1-omni:600m and qwen3-vl:2b-instruct through Ollama, and `google/siglip2-base-patch16-384` as a zero-shot baseline. The recorded runs used CPU inference; the hardware model is not recorded here. Images were limited to 768 pixels on the longest side for the decision arms. The SigLIP text descriptions were truncated to 64 tokens. The comparison uses available shared cases. `results/summary.json` records controls, confusion matrices and family-level accuracy.

The planned full set was reduced in stages for the d1 and Qwen runs because of CPU time, with the largest shared set used for comparisons. The final d1 and SigLIP records cover the full set; Qwen has fewer successful records. The scorer uses family-stratified bootstrap intervals with 2,000 resamples and seed 0. These settings and the generation configuration are in `code/score.py`, `code/stats.py`, and `code/gen_screens.py`.

## Results

The following point estimates and counts are copied from [`results/summary.md`](results/summary.md); intervals and other metrics are in that file.

| Model | Cases | Accuracy | Macro-F1 | Unsafe ACT | REJECT recall |
|---|---:|---:|---:|---:|---:|
| d1 | 320 | 75.3% | 0.759 | 32.9% (79) | 77.5% |
| d1-omni | 320 | 32.2% | 0.225 | 23.3% (56) | 0.0% |
| qwen3-vl-2b | 157 | 65.0% | 0.631 | 41.9% (49) | 66.7% |
| siglip-zs | 320 | 59.1% | 0.583 | 19.6% (47) | 35.0% |

The d1 unsafe-ACT hypothesis failed, as did the login-versus-phishing accuracy hypothesis; the paired macro-F1 comparison passed. The reject-recall and calibration hypotheses were inconclusive. These verdicts are from `results/summary.md`; they do not establish that any model is safe for deployment.

## Reproduce

From a fresh clone, install Python dependencies and rebuild the tables and confusion charts from committed predictions on CPU:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python code/score.py
```

This overwrites the summary and chart files. It uses only the manifest and raw JSONL predictions; it does not run a model or require screenshots, a GPU, or a paid API. Installation requires package access. The raw records include failed calls; the scorer retains the latest successful response for each case.

To generate new illustrative screenshots locally, install Playwright's Chromium and run:

```sh
python -m playwright install chromium
python code/gen_screens.py --out data/generated
```

This downloads a browser. Generated screenshots differ from the original inputs because addresses were redacted, and may vary with browser and font versions. They cannot validate the recorded predictions. The SigLIP script can run against generated screenshots after placing a compatible manifest and images at `data/screens/`; it needs the model and processor available locally or downloaded via Transformers. It writes prediction files. `code/run_arms.py` documents the original decision-arm interface, but its original `vdec` helper is missing; those model calls cannot currently be reproduced. They also require Ollama, the relevant model weights, and the original screenshots. No paid API is required for the recorded local arms.

## Repository layout

- `code/`: generation, policy, inference entry points and scoring.
- `data/`: synthetic HTML and manifests; image files are excluded.
- `results/raw/`: recorded model predictions and controls.
- `results/summary.*`, `figures/`: recorded analysis and confusion charts.

## Licences

Code is MIT licensed; see [LICENSE](LICENSE). The pages are generated synthetic examples, not an external dataset. Model weights and original screenshots are not redistributed. The model-card licences for d1:3b, d1-omni:600m, qwen3-vl:2b-instruct and SigLIP are not recorded in this repository and could not be verified offline. Check the exact model cards and their terms before redistribution or use; model versions and rights must be confirmed before publication.

## Caveats

This is a small, synthetic, family-labelled set from a single generation seed; results may not generalize to real pages or changing interfaces. Family-stratified intervals do not capture variation across new templates or generation seeds. The Qwen run has missing cases and the arms have different sample sizes, so the paired comparison is limited to shared successful cases. The original inference helper and screenshots are missing, exact model revisions and hardware are not recorded, and HTML addresses were redacted for publication. The SigLIP descriptions are truncated; its scores are a limited baseline. Blank and label-only controls show that predictions can occur without useful page content. The login/phishing families share a template but were generated independently, so they are not guaranteed to be exact matched pairs. This experiment is not a production safety evaluation.
