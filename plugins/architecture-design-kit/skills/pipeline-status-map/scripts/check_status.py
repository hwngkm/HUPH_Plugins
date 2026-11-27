#!/usr/bin/env python3
"""Run health checks for every node of a pipeline map and write status.json.

Usage: python3 check_status.py pipeline.json [-o status.json] [--tz Asia/Ho_Chi_Minh]

Status vocabulary (never inferred, only set by a check or by stated config):
  up            check passed now
  degraded      reachable but slow, building, or partially failing
  standby       asleep or paused; starts on demand (e.g. a sleeping HF Space)
  down          check failed now (error, 4xx/5xx, missing file, runtime error)
  stale         last heartbeat or update older than the allowed age
  disabled      switched off by configuration (evidence required)
  unknown       a check exists but could not run from here (no access, no URL)
  not_monitored no check defined (external actor, or nothing to probe)

Check types in pipeline.json ("check" on each node):
  {"type": "http", "url": "...", "expect": [200, 399], "json_key": "status",
   "json_value": "ok", "slow_ms": 2000, "timeout": 10}
  {"type": "hf_space", "id": "owner/space"}
  {"type": "hf_repo", "id": "owner/name", "repo_type": "model|dataset",
   "require_files": ["best_model.pt"], "max_age_days": 365}
  {"type": "heartbeat_file", "path": "/path/last_run.txt", "max_age_minutes": 90}
  {"type": "static", "status": "disabled", "evidence": "app.py:390 ENABLE_URL_FETCHERS off on Spaces"}
  {"type": "unknown", "reason": "URL is a secret on the Space"}
  {"type": "none", "reason": "external user"}
HF_TOKEN in the environment is used for private Hub repos and is never printed.
Only GET requests are sent; nothing is woken, restarted or changed.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None

UA = "pipeline-status-map/0.1 (+health check, GET only)"
SEVERITY = ["down", "stale", "degraded", "unknown", "standby", "disabled", "not_monitored", "up"]


def now(tz):
    if ZoneInfo and tz:
        return dt.datetime.now(ZoneInfo(tz))
    return dt.datetime.now(dt.timezone.utc)


def get(url, timeout=10, token=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    if token:
        req.add_header("Authorization", "Bearer " + token)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(2_000_000)
            return r.status, body, int((time.time() - t0) * 1000), None
    except urllib.error.HTTPError as e:
        return e.code, e.read(200_000) if hasattr(e, "read") else b"", int((time.time() - t0) * 1000), None
    except Exception as e:  # network error, timeout, DNS
        return None, b"", int((time.time() - t0) * 1000), type(e).__name__ + ": " + str(e)[:160]


def hf_token():
    return os.environ.get("HF_TOKEN") or None


def check_http(c):
    code, body, ms, err = get(c["url"], c.get("timeout", 10))
    lo, hi = c.get("expect", [200, 399])
    if err:
        return "down", "Không kết nối được: " + err, ms
    if not (lo <= code <= hi):
        return "down", "HTTP %d" % code, ms
    if c.get("json_key"):
        try:
            v = json.loads(body.decode("utf-8", "replace")).get(c["json_key"])
        except Exception:
            return "degraded", "HTTP %d nhưng không đọc được JSON" % code, ms
        if "json_value" in c and v != c["json_value"]:
            return "degraded", "HTTP %d, %s=%r" % (code, c["json_key"], v), ms
    if c.get("slow_ms") and ms > c["slow_ms"]:
        return "degraded", "HTTP %d, chậm %d ms" % (code, ms), ms
    return "up", "HTTP %d" % code, ms


SPACE_MAP = {
    "RUNNING": "up", "SLEEPING": "standby", "PAUSED": "standby", "STOPPED": "standby",
    "BUILDING": "degraded", "APP_STARTING": "degraded", "RUNNING_BUILDING": "degraded",
    "RUNNING_APP_STARTING": "degraded",
    "BUILD_ERROR": "down", "RUNTIME_ERROR": "down", "CONFIG_ERROR": "down",
    "NO_APP_FILE": "down", "DELETING": "down",
}


def check_hf_space(c):
    url = "https://huggingface.co/api/spaces/%s/runtime" % c["id"]
    code, body, ms, err = get(url, c.get("timeout", 15), hf_token())
    if err or code is None:
        return "unknown", "Không gọi được Hub API: %s" % err, ms
    if code in (401, 403):
        return "unknown", "Space riêng tư, cần HF_TOKEN", ms
    if code == 404:
        return "down", "Space không tồn tại (404)", ms
    try:
        d = json.loads(body)
    except Exception:
        return "unknown", "Hub API trả về dữ liệu lạ (HTTP %d)" % code, ms
    stage = d.get("stage", "?")
    hw = (d.get("hardware") or {}).get("requested")
    status = SPACE_MAP.get(stage, "unknown")
    note = {"standby": " (tự khởi động khi có người mở, mất thời gian chờ)"}.get(status, "")
    return status, "stage=%s, hardware=%s%s" % (stage, hw, note), ms


def check_hf_repo(c):
    rt = c.get("repo_type", "model")
    url = "https://huggingface.co/api/%ss/%s" % (rt, c["id"])
    code, body, ms, err = get(url, c.get("timeout", 15), hf_token())
    if err or code is None:
        return "unknown", "Không gọi được Hub API: %s" % err, ms
    if code in (401, 403):
        return "unknown", "Repo riêng tư hoặc gated, cần HF_TOKEN", ms
    if code == 404:
        return "down", "Repo không tồn tại (404)", ms
    d = json.loads(body)
    files = {s["rfilename"] for s in d.get("siblings", [])}
    missing = [f for f in c.get("require_files", []) if f not in files]
    lm = d.get("lastModified")
    if missing:
        return "down", "Thiếu file: " + ", ".join(missing), ms
    detail = "Có sẵn trên Hub, cập nhật lần cuối %s" % (lm[:10] if lm else "?")
    if c.get("max_age_days") and lm:
        age = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(lm.replace("Z", "+00:00"))).days
        if age > c["max_age_days"]:
            return "stale", detail + " (%d ngày, quá %d)" % (age, c["max_age_days"]), ms
    return "up", detail, ms


def check_heartbeat(c):
    p = c["path"]
    if not os.path.exists(p):
        return "down", "Không có file heartbeat: " + p, None
    age_min = (time.time() - os.path.getmtime(p)) / 60
    if age_min > c.get("max_age_minutes", 60):
        return "stale", "Lần chạy cuối cách đây %.0f phút" % age_min, None
    return "up", "Lần chạy cuối cách đây %.0f phút" % age_min, None


def run_check(c):
    c = c or {}  # a node without "check" is not monitored
    t = c.get("type", "none")
    if t == "http":
        return check_http(c)
    if t == "hf_space":
        return check_hf_space(c)
    if t == "hf_repo":
        return check_hf_repo(c)
    if t == "heartbeat_file":
        return check_heartbeat(c)
    if t == "static":
        if not c.get("evidence"):
            return "unknown", "Trạng thái cấu hình thiếu bằng chứng", None
        return c["status"], "Theo cấu hình: " + c["evidence"], None
    if t == "unknown":
        return "unknown", c.get("reason", "Không kiểm tra được từ đây"), None
    if t == "none":
        return "not_monitored", c.get("reason", "Không có phép kiểm tra"), None
    # a typo in the type must not pass as "nothing to check"
    return "unknown", ("Loại phép kiểm \"%s\" không hợp lệ; dùng http, hf_space, hf_repo, heartbeat_file, "
                       "static, unknown hoặc none" % t), None


def worst(statuses):
    present = [s for s in statuses if s not in ("not_monitored",)]
    if not present:
        return "not_monitored"
    return min(present, key=SEVERITY.index)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pipeline")
    ap.add_argument("-o", "--out", default="status.json")
    ap.add_argument("--tz", default="Asia/Ho_Chi_Minh")
    a = ap.parse_args()
    spec = json.load(open(a.pipeline, encoding="utf-8"))
    out = {"checked_at": now(a.tz).isoformat(timespec="seconds"), "timezone": a.tz, "nodes": {}, "paths": []}
    for n in spec["nodes"]:
        st, detail, ms = run_check(n.get("check"))
        out["nodes"][n["id"]] = {"status": st, "detail": detail, "latency_ms": ms,
                                 "check_type": (n.get("check") or {}).get("type", "none")}
        print("%-22s %-13s %s" % (n["id"], st, detail))
    for p in spec.get("paths", []):
        sts = [out["nodes"][i]["status"] for i in p["nodes"]]
        out["paths"].append({"name": p["name"], "status": worst(sts), "nodes": p["nodes"]})
        print("PATH %-30s %s" % (p["name"], worst(sts)))
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
