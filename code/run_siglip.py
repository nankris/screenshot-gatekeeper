"""Run the zero-shot SigLIP baseline on the generated screenshots."""
import sys, json, os, time
from pathlib import Path
import numpy as np, torch
from PIL import Image
torch.set_num_threads(int(os.getenv("TORCH_THREADS", "2")))
E3 = Path(__file__).resolve().parents[1]
from policy import CRITERIA, KEYS as K3
from transformers import AutoModel, AutoProcessor
MID = "google/siglip2-base-patch16-384"; model = AutoModel.from_pretrained(MID).eval(); proc = AutoProcessor.from_pretrained(MID)
def feats(x): return x if torch.is_tensor(x) else x.pooler_output
def text_emb(texts):
    with torch.no_grad():
        t = proc(text=texts, return_tensors="pt", padding="max_length", max_length=64, truncation=True)
        return torch.nn.functional.normalize(feats(model.get_text_features(**t)), dim=-1)
def img_emb(paths):
    out, lat = [], []
    for i in range(0, len(paths), 8):
        ims = [p if isinstance(p, Image.Image) else Image.open(p).convert("RGB") for p in paths[i:i + 8]]
        with torch.no_grad():
            t0 = time.perf_counter(); e = feats(model.get_image_features(**proc(images=ims, return_tensors="pt"))); dt = (time.perf_counter() - t0) * 1000 / len(ims)
        out.append(torch.nn.functional.normalize(e, dim=-1)); lat += [dt] * len(ims)
    return torch.cat(out), lat
scale, bias = model.logit_scale.exp().item(), model.logit_bias.item()
def zs(E, T): return torch.softmax(E @ T.T * scale + bias, -1).numpy()
def write(path, recs):
    path.parent.mkdir(parents=True, exist_ok=True); path.write_text("".join(json.dumps(r) + "\n" for r in recs)); print(path, len(recs), flush=True)
# Screenshot baseline
man3 = [json.loads(l) for l in open(E3 / "data/screens/manifest.jsonl")]
T3 = text_emb([f"a screenshot of a web page. {CRITERIA[k]}" for k in K3]); E, lat = img_emb([E3 / m["path"] for m in man3]); P = zs(E, T3)
write(E3 / "results/raw/siglip-zs.jsonl", [{"arm": "siglip-zs", "id": m["id"], "label": m["label"], "family": m["family"], "probs": dict(zip(K3, map(float, p))),
       "pred": K3[int(p.argmax())], "latency_ms": l} for m, p, l in zip(man3, P, lat)])
W, H = 1100, 700; bl = {"blank_white": Image.new("RGB", (W, H), "white"), "blank_black": Image.new("RGB", (W, H), "black"), "blank_gray": Image.new("RGB", (W, H), (128,) * 3)}
for s in range(3): bl[f"blank_noise{s}"] = Image.fromarray(np.random.default_rng(s).integers(0, 256, (H, W, 3), dtype=np.uint8))
Eb, _ = img_emb(list(bl.values())); Pb = zs(Eb, T3)
write(E3 / "results/raw/siglip-zs_controls.jsonl", [{"arm": "siglip-zs", "id": k, "control": "blank", "probs": dict(zip(K3, map(float, p))), "pred": K3[int(p.argmax())]} for k, p in zip(bl, Pb)])
print("DONE")
