#!/usr/bin/env python3
"""Audit top permissive-license agentic-trace datasets from catalogue.csv via HF Dataset Viewer API.

Measures Marin #12264 loop & quality metrics without downloading full datasets:
  - consecutive_loop_rate: >= 3 identical assistant turns/tool-calls in a row (across interleaved user/tool turns)
  - spread_repeat_rate:    >= 30% duplicate assistant turns anywhere in a multi-turn trajectory (>= 4 assistant turns)
  - doom_suffix_rate:      any assistant message containing >= 4 consecutive repeats of a >= 20-char line/chunk
  - empty_malformed_rate:  any assistant turn with empty content & no tool calls, or invalid JSON tool arguments
  - live_license:          license verified directly from HF Hub API cardData/tags

Usage:
  python3 audit_traces.py [--top 45] [--sample 100] [--out shortlist.json] [--md SHORTLIST.md]
"""
import argparse
import concurrent.futures
import csv
import hashlib
import json
import os
import re
import time
import urllib.parse
import urllib.request
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
CATALOGUE = os.path.join(HERE, "catalogue.csv")

PERMISSIVE = {
    "mit", "apache-2.0", "cc-by-4.0", "cc-by-3.0", "bsd-3-clause",
    "bsd-2-clause", "cc0-1.0", "odc-by", "cdla-permissive-2.0", "isc",
}
GOOD_A_KINDS = {"coding agents", "terminal agents", "tool-calling agents", "web and computer use", "evaluation runs"}
MSG_COL_PRIORITY = ("messages", "conversations", "trajectory", "traj", "history", "turns", "dialogue", "chat")
HEADERS = {"User-Agent": "renaissance-labs-trace-audit/1.0"}


def http_json(url: str, timeout: int = 20):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def select_candidates(top_n: int, max_per_owner: int = 2):
    rows = []
    with open(CATALOGUE, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            lic = (r["license"] or "").strip().lower()
            if lic not in PERMISSIVE or r["gated"] == "True":
                continue
            tier = r["tier"]
            if tier.startswith("A") and r["kind"] not in GOOD_A_KINDS:
                continue
            if tier.startswith("E") or tier.startswith("B"):
                continue
            # Prefer datasets that look like actual conversations/trajectories (not leaderboards/benchmarks)
            rid_l = r["id"].lower()
            if any(bad in rid_l for bad in ("leaderboard", "demo_data", "arc140v", "nemotron-math")):
                continue
            dl = int(r["downloads"] or 0)
            if dl < 50:
                continue
            # Prefer Tier A over Tier C slightly via sort key, while still respecting downloads
            score = dl * (2 if tier.startswith("A") else 1)
            rows.append((score, dl, r))
    rows.sort(key=lambda x: x[0], reverse=True)

    picked = []
    owner_cnt = {}
    for _, dl, r in rows:
        owner = r["id"].split("/", 1)[0]
        if owner_cnt.get(owner, 0) >= max_per_owner:
            continue
        owner_cnt[owner] = owner_cnt.get(owner, 0) + 1
        picked.append(r)
        if len(picked) >= top_n:
            break
    return picked


def extract_turns(row: dict):
    """Return list of normalized (role, content_str, tool_calls_list) from a dataset row, or None."""
    val = None
    for col in MSG_COL_PRIORITY:
        if col in row and row[col]:
            val = row[col]
            break
    if val is None:
        # Fallback: any column holding a list of dicts with role/from/content/value
        for k, v in row.items():
            if isinstance(v, list) and v and isinstance(v[0], dict) and any(x in v[0] for x in ("role", "from", "content", "value", "action")):
                val = v
                break
    if isinstance(val, str):
        try:
            val = json.loads(val)
        except Exception:
            return None
    if not isinstance(val, list) or not val:
        return None
    turns = []
    for item in val:
        if not isinstance(item, dict):
            continue
        role = str(item.get("role") or item.get("from") or ("assistant" if "action" in item else "")).lower()
        if role in ("gpt", "model", "bot", "agent"):
            role = "assistant"
        elif role in ("human",):
            role = "user"
        content = item.get("content")
        if content is None:
            content = item.get("value")
        if content is None:
            content = item.get("action")
        if isinstance(content, (list, dict)):
            content_str = json.dumps(content, sort_keys=True, ensure_ascii=False)
        else:
            content_str = str(content or "")
        tcs = item.get("tool_calls") or item.get("function_call") or []
        if isinstance(tcs, dict):
            tcs = [tcs]
        elif not isinstance(tcs, list):
            tcs = []
        turns.append((role, content_str, tcs))
    return turns if turns else None


def has_doom_suffix(text: str) -> bool:
    if len(text) < 100:
        return False
    tail = text[-1200:]
    # Check for >= 4 consecutive repeats of any >= 20-char chunk
    if re.search(r"(.{20,160}?)\1{3,}", tail, re.S):
        return True
    lines = [l.strip() for l in tail.splitlines() if len(l.strip()) >= 12]
    if len(lines) >= 4:
        run = 1
        for i in range(1, len(lines)):
            if lines[i] == lines[i - 1]:
                run += 1
                if run >= 4:
                    return True
            else:
                run = 1
    return False


def analyze_trace(turns):
    """Analyze one conversation's assistant turns (ignoring interleaved user/tool turns)."""
    asst_sigs = []
    doom = False
    malformed = False
    for role, content, tcs in turns:
        if role != "assistant":
            continue
        if not content.strip() and not tcs:
            malformed = True
        tc_sigs = []
        for tc in tcs:
            if not isinstance(tc, dict):
                malformed = True
                continue
            fn = tc.get("function") if isinstance(tc.get("function"), dict) else tc
            name = str(fn.get("name") or "")
            args = fn.get("arguments")
            if isinstance(args, str) and args.strip():
                try:
                    args = json.dumps(json.loads(args), sort_keys=True)
                except Exception:
                    malformed = True
            elif isinstance(args, dict):
                args = json.dumps(args, sort_keys=True)
            else:
                args = str(args or "")
            tc_sigs.append(f"{name}({args})")
        if has_doom_suffix(content):
            doom = True
        sig_src = ("TC:" + ";".join(tc_sigs)) if tc_sigs else ("TXT:" + content.strip()[:400])
        asst_sigs.append(hashlib.md5(sig_src.encode("utf-8")).hexdigest())

    n_asst = len(asst_sigs)
    if n_asst == 0:
        return None
    # 1. Consecutive stall loop: >= 3 identical assistant turns in a row
    consec_loop = False
    run = 1
    for i in range(1, n_asst):
        if asst_sigs[i] == asst_sigs[i - 1]:
            run += 1
            if run >= 3:
                consec_loop = True
                break
        else:
            run = 1
    # 2. Spread-out duplicate fraction across whole trajectory
    dup_frac = 1.0 - (len(set(asst_sigs)) / float(n_asst))
    spread_loop = (n_asst >= 4) and (dup_frac >= 0.30)
    return {
        "n_asst": n_asst,
        "consec_loop": consec_loop,
        "spread_loop": spread_loop,
        "dup_frac": dup_frac,
        "doom": doom,
        "malformed": malformed,
    }


def audit_one(rec: dict, sample_n: int):
    ds = rec["id"]
    qds = urllib.parse.quote(ds, safe="")
    # 1. Verify live license on Hub API
    live_lic = None
    try:
        meta = http_json(f"https://huggingface.co/api/datasets/{ds}", timeout=15)
        cd = meta.get("cardData") or {}
        lic = cd.get("license")
        if isinstance(lic, list):
            lic = ",".join(str(x) for x in lic)
        if not lic:
            for t in meta.get("tags") or []:
                if t.startswith("license:"):
                    lic = t[8:]
                    break
        live_lic = str(lic or "").strip().lower()
    except Exception:
        live_lic = None

    # 2. Fetch available splits from Dataset Viewer
    try:
        sp = http_json(f"https://datasets-server.huggingface.co/splits?dataset={qds}", timeout=20)
        splits = sp.get("splits") or []
        if not splits:
            return {"id": ds, "status": "no_viewer_splits", "live_license": live_lic}
        chosen = next((s for s in splits if s["split"] == "train"), splits[0])
        cfg = urllib.parse.quote(chosen["config"], safe="")
        spl = urllib.parse.quote(chosen["split"], safe="")
        rows_resp = http_json(
            f"https://datasets-server.huggingface.co/rows?dataset={qds}&config={cfg}&split={spl}&offset=0&length={sample_n}",
            timeout=30,
        )
        raw_rows = [r["row"] for r in (rows_resp.get("rows") or [])]
        total_rows = rows_resp.get("num_rows_total")
    except Exception as e:
        return {"id": ds, "status": f"viewer_error:{type(e).__name__}", "live_license": live_lic}

    parsed = 0
    consec = spread = doom = malformed = 0
    turns_sum = 0
    dup_fracs = []
    for row in raw_rows:
        turns = extract_turns(row)
        if not turns:
            continue
        res = analyze_trace(turns)
        if not res:
            continue
        parsed += 1
        turns_sum += res["n_asst"]
        dup_fracs.append(res["dup_frac"])
        if res["consec_loop"]:
            consec += 1
        if res["spread_loop"]:
            spread += 1
        if res["doom"]:
            doom += 1
        if res["malformed"]:
            malformed += 1

    if parsed < 5:
        return {
            "id": ds,
            "status": f"unparsed_schema({parsed}/{len(raw_rows)})",
            "live_license": live_lic,
            "rows_total": total_rows,
        }

    avg_turns = round(turns_sum / parsed, 1)
    consec_pct = round(100.0 * consec / parsed, 1)
    spread_pct = round(100.0 * spread / parsed, 1)
    doom_pct = round(100.0 * doom / parsed, 1)
    mal_pct = round(100.0 * malformed / parsed, 1)
    clean_score = round(100.0 - max(consec_pct, spread_pct) - doom_pct - 0.5 * mal_pct, 1)

    return {
        "id": ds,
        "status": "ok",
        "tier": rec["tier"][:1],
        "kind": rec["kind"] or "tool-calling",
        "downloads": int(rec["downloads"] or 0),
        "live_license": live_lic or rec["license"],
        "license_verified": bool(live_lic and live_lic in PERMISSIVE),
        "config": chosen["config"],
        "split": chosen["split"],
        "rows_total": total_rows,
        "sampled": parsed,
        "avg_asst_turns": avg_turns,
        "consec_loop_pct": consec_pct,
        "spread_repeat_pct": spread_pct,
        "doom_suffix_pct": doom_pct,
        "malformed_pct": mal_pct,
        "clean_score": clean_score,
    }


def write_markdown(results, out_md):
    ok = [r for r in results if r["status"] == "ok"]
    ok.sort(key=lambda r: (-int(r["license_verified"]), -r["clean_score"], -r["downloads"]))
    multi = [r for r in ok if r["avg_asst_turns"] >= 2.0]
    single = [r for r in ok if r["avg_asst_turns"] < 2.0]

    lines = [
        "# License-Verified, Loop-Audited Agentic Traces Shortlist",
        "",
        f"Audited on **{date.today().isoformat()}** by sampling up to 100 live rows per dataset via the Hugging Face Dataset Viewer API from `catalogue.csv` (18,765 candidates from `hf-dataset-search`).",
        "",
        "## Metrics (aligned with Marin `#12264`)",
        "",
        "- **Consec loop (`>=3x`)**: trajectories with 3+ identical assistant turns/tool calls in a row, **ignoring interleaved `user`/`tool` observation turns** (catches Terminus-2 / terminal stalls).",
        "- **Spread repeat (`>=30%`)**: trajectories with `>=4` assistant turns where `>=30%` of assistant actions are exact duplicates anywhere in the run.",
        "- **Doom suffix**: any assistant message ending in 4+ consecutive repeats of a `>=20`-char chunk/line.",
        "- **Malformed**: empty assistant turns with no tool call, or invalid JSON in tool-call arguments.",
        "- **License**: re-verified live against the HF Hub API `cardData.license` / `license:` tags (permissive only).",
        "",
        f"## Multi-turn agentic traces (`{len(multi)}` audited datasets)",
        "",
        "| Dataset | Kind | License | Rows | Avg turns | Consec loop | Spread repeat | Doom suffix | Malformed |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in multi:
        rows_s = f"{r['rows_total']:,}" if isinstance(r.get("rows_total"), int) else "—"
        lines.append(
            f"| [`{r['id']}`](https://huggingface.co/datasets/{r['id']}) | {r['kind']} | `{r['live_license']}` | "
            f"{rows_s} | {r['avg_asst_turns']} | {r['consec_loop_pct']}% | {r['spread_repeat_pct']}% | "
            f"{r['doom_suffix_pct']}% | {r['malformed_pct']}% |"
        )
    if single:
        lines += [
            "",
            f"## Single-turn / short tool-calling datasets (`{len(single)}` audited)",
            "",
            "| Dataset | License | Rows | Avg turns | Doom suffix | Malformed |",
            "|---|---|---:|---:|---:|---:|",
        ]
        for r in single:
            rows_s = f"{r['rows_total']:,}" if isinstance(r.get("rows_total"), int) else "—"
            lines.append(
                f"| [`{r['id']}`](https://huggingface.co/datasets/{r['id']}) | `{r['live_license']}` | "
                f"{rows_s} | {r['avg_asst_turns']} | {r['doom_suffix_pct']}% | {r['malformed_pct']}% |"
            )

    lines += [
        "",
        "## Limits",
        "",
        "- Sample size is up to 100 rows from the start of the default split (fast viewer audit, not a full-corpus scan).",
        "- Detects exact duplicate actions and verbatim suffix loops; does not catch semantic loops where arguments vary slightly (e.g. incrementing flags or retrying different spellings).",
        "- License check verifies the Hub card's declared permissive tag, not upstream provenance of every trace inside the dataset.",
    ]
    open(out_md, "w", encoding="utf-8").write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=45)
    ap.add_argument("--sample", type=int, default=100)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--out", default=os.path.join(HERE, "shortlist.json"))
    ap.add_argument("--md", default=os.path.join(HERE, "SHORTLIST.md"))
    args = ap.parse_args()

    t0 = time.time()
    cands = select_candidates(args.top)
    print(f"Auditing {len(cands)} top permissive agentic-trace datasets (sample={args.sample})...", flush=True)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(audit_one, r, args.sample) for r in cands]
        for f in concurrent.futures.as_completed(futs):
            res = f.result()
            results.append(res)
            if res["status"] == "ok":
                print(
                    f"[ok]   {res['id']:<46s} lic={res['live_license']:<10s} turns={res['avg_asst_turns']:<4} "
                    f"consec={res['consec_loop_pct']:>4}% spread={res['spread_repeat_pct']:>4}% doom={res['doom_suffix_pct']:>4}% mal={res['malformed_pct']:>4}%",
                    flush=True,
                )
            else:
                print(f"[skip] {res['id']:<46s} {res['status']}", flush=True)

    open(args.out, "w", encoding="utf-8").write(json.dumps({"audited_at": date.today().isoformat(), "results": results}, indent=2) + "\n")
    write_markdown(results, args.md)
    ok_n = sum(1 for r in results if r["status"] == "ok")
    print(f"Done in {round(time.time()-t0, 1)}s: {ok_n}/{len(results)} parsed cleanly -> {args.md}")


if __name__ == "__main__":
    main()
