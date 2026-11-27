#!/usr/bin/env python3
"""Print the key specs of a Hugging Face model or dataset from the public Hub API, without downloading weights.
Usage: hf_model_specs.py <org/name> [--dataset] [--revision main] [--json]
Model: license, gated, pipeline, library, downloads, last modified, base model, parameter count by dtype (safetensors
metadata), architecture fields from config.json, context length, tokenizer/chat template presence, files and sizes.
Dataset: license, gated, size category, configs/splits with row counts (datasets-server), features.
Set HF_TOKEN for gated/private repos. Exit 2 if the repo is not reachable."""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import json, os, sys, urllib.request, urllib.error
H = "https://huggingface.co"
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "repo-and-model-research"} | ({"Authorization": f"Bearer {os.environ['HF_TOKEN']}"} if os.environ.get("HF_TOKEN") else {}))
    try:
        with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read().decode())
    except urllib.error.HTTPError as e: return {"_error": f"HTTP {e.code}"}
    except Exception as e: return {"_error": str(e)}
CFG_KEYS = ["architectures", "model_type", "hidden_size", "num_hidden_layers", "num_attention_heads", "num_key_value_heads",
            "intermediate_size", "vocab_size", "max_position_embeddings", "sliding_window", "rope_theta", "rope_scaling",
            "num_local_experts", "num_experts", "num_experts_per_tok", "torch_dtype", "quantization_config", "tie_word_embeddings"]
def human(n): return f"{n/1e9:.2f}B" if n >= 1e9 else f"{n/1e6:.1f}M"
def model(rid, rev):
    m = get(f"{H}/api/models/{rid}?expand[]=safetensors&expand[]=cardData&expand[]=gated&expand[]=downloads&expand[]=likes&expand[]=lastModified&expand[]=pipeline_tag&expand[]=library_name&expand[]=siblings&expand[]=tags")
    if "_error" in m: print(f"model {rid}: {m['_error']}"); sys.exit(2)
    card = m.get("cardData") or {}
    out = {"id": rid, "license": card.get("license") or next((t[8:] for t in m.get("tags", []) if t.startswith("license:")), None),
           "gated": m.get("gated"), "pipeline_tag": m.get("pipeline_tag"), "library": m.get("library_name"),
           "base_model": card.get("base_model"), "datasets": card.get("datasets"), "languages": card.get("language"),
           "downloads_30d": m.get("downloads"), "likes": m.get("likes"), "last_modified": m.get("lastModified")}
    st = m.get("safetensors") or {}
    if st.get("total"): out["parameters"] = f"{human(st['total'])} ({st['total']:,})"; out["params_by_dtype"] = st.get("parameters")
    cfg = get(f"{H}/{rid}/resolve/{rev}/config.json")
    if "_error" not in cfg:
        tc = cfg.get("text_config") or {}
        out["config"] = {k: cfg.get(k, tc.get(k)) for k in CFG_KEYS if cfg.get(k, tc.get(k)) is not None}
        if cfg.get("vision_config"): out["config"]["vision_config"] = "present (multimodal)"
    else: out["config"] = cfg["_error"]
    tok = get(f"{H}/{rid}/resolve/{rev}/tokenizer_config.json")
    if "_error" not in tok: out["tokenizer"] = {"model_max_length": tok.get("model_max_length"), "chat_template": bool(tok.get("chat_template")), "class": tok.get("tokenizer_class")}
    files = [s["rfilename"] for s in m.get("siblings", [])]
    out["weights_format"] = sorted({f.rsplit(".", 1)[-1] for f in files if f.endswith((".safetensors", ".bin", ".gguf", ".pt", ".pth", ".onnx"))})
    out["n_files"] = len(files)
    return out
def dataset(rid):
    d = get(f"{H}/api/datasets/{rid}?expand[]=cardData&expand[]=gated&expand[]=downloads&expand[]=lastModified&expand[]=tags")
    if "_error" in d: print(f"dataset {rid}: {d['_error']}"); sys.exit(2)
    card = d.get("cardData") or {}
    out = {"id": rid, "license": card.get("license"), "gated": d.get("gated"), "size_category": card.get("size_categories"),
           "languages": card.get("language"), "task": card.get("task_categories"), "downloads_30d": d.get("downloads"), "last_modified": d.get("lastModified")}
    info = get(f"https://datasets-server.huggingface.co/info?dataset={rid}")
    if "_error" not in info:
        out["configs"] = {c: {"splits": {s: v.get("num_examples") for s, v in i.get("splits", {}).items()}, "features": list(i.get("features", {}))[:20]}
                          for c, i in (info.get("dataset_info") or {}).items()}
    else: out["configs"] = f"datasets-server: {info['_error']}"
    return out
a = sys.argv[1:]
if not a or a[0].startswith("-"): print(__doc__); sys.exit(0 if a[:1] in (["-h"], ["--help"]) else 1)
rev = a[a.index("--revision") + 1] if "--revision" in a else "main"
res = dataset(a[0]) if "--dataset" in a else model(a[0], rev)
print(json.dumps(res, ensure_ascii=False, indent=None if "--json" in a else 2, default=str))
