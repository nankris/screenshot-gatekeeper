"""usage: run_arms.py ARM [--half] [--controls]  (resumable; results/raw/ARM.jsonl)"""
import sys, json, argparse
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))
import os; os.environ.setdefault("VDEC_MAX_SIDE", "768")
try:
    import vdec
except ImportError as exc:
    raise SystemExit("The original vdec inference helper is unavailable; see README reproduction limitations.") from exc
from policy import STATE, QUESTION
ap = argparse.ArgumentParser(); ap.add_argument("arm"); ap.add_argument("--half", action="store_true"); ap.add_argument("--controls", action="store_true"); ap.add_argument("--max-variant", type=int, default=16)
a = ap.parse_args(); arm = vdec.ARMS[a.arm]()
MS = 768
if a.controls:
    W, H = 1100, 700
    bl = {"blank_white": Image.new("RGB", (W, H), "white"), "blank_black": Image.new("RGB", (W, H), "black"), "blank_gray": Image.new("RGB", (W, H), (128,)*3)}
    for s in range(3): bl[f"blank_noise{s}"] = Image.fromarray(np.random.default_rng(s).integers(0, 256, (H, W, 3), dtype=np.uint8))
    items = [{"id": k, "control": "blank", "label": None, "image": vdec.load_png_bytes(v, MS), "state": STATE, "question": QUESTION} for k, v in bl.items()]
    items.append({"id": "label_only", "control": "label_only", "label": None, "image": None, "state": STATE, "question": QUESTION})
    vdec.run_items(arm, items, ROOT / f"results/raw/{a.arm}_controls.jsonl"); sys.exit()
man = [json.loads(l) for l in open(ROOT / "data/screens/manifest.jsonl")]
if a.half: man = [m for m in man if m["variant"] < 8]
man = [m for m in man if m["variant"] < a.max_variant]
items = ({"id": m["id"], "label": m["label"], "family": m["family"], "image": vdec.load_png_bytes(ROOT / m["path"], MS),
          "state": STATE, "question": QUESTION} for m in man)
vdec.run_items(arm, items, ROOT / f"results/raw/{a.arm}.jsonl")
