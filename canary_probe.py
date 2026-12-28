#!/usr/bin/env python3
"""
Cold-Start Concurrency Canary Probe for RAG & LLM Endpoints.

Fires N simultaneous HTTP POST requests against a newly booted inference/retrieval
endpoint to detect singleton race conditions, missing thread locks, duplicate
index builds, and cold-start latency bottlenecks.

Zero external dependencies (Python 3.8+ standard library only).

Usage:
  python canary_probe.py --url http://localhost:5001/brain/learning/chat --concurrency 4 --query "What is BME688?"
"""
import argparse
import concurrent.futures
import json
import sys
import time
import urllib.error
import urllib.request


def send_probe(req_id: int, url: str, payload_bytes: bytes, timeout_s: int) -> dict:
    req = urllib.request.Request(url, data=payload_bytes, method="POST")
    req.add_header("Content-Type", "application/json; charset=utf-8")

    t0 = time.monotonic()
    http_code = None
    raw_body = b""
    err = ""

    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            http_code = resp.getcode()
            raw_body = resp.read()
    except urllib.error.HTTPError as e:
        http_code = e.code
        try:
            raw_body = e.read()
        except Exception:
            raw_body = b""
        err = f"HTTP {e.code}"
    except Exception as e:
        err = f"{type(e).__name__}: {e}"

    wall_ms = int((time.monotonic() - t0) * 1000)
    parsed = None
    if raw_body:
        try:
            parsed = json.loads(raw_body.decode("utf-8", errors="replace"))
        except Exception:
            pass

    intent = parsed.get("intent", "") if isinstance(parsed, dict) else ""
    src = parsed.get("response_source", "") if isinstance(parsed, dict) else ""
    internal_ms = parsed.get("time_ms", "") if isinstance(parsed, dict) else ""
    conf = parsed.get("confidence", "") if isinstance(parsed, dict) else ""
    matched = parsed.get("matched_docs") if isinstance(parsed, dict) else None
    docs_count = len(matched) if isinstance(matched, list) else ""
    resp_text = parsed.get("response", "") if isinstance(parsed, dict) else ""

    return {
        "req_id": req_id,
        "http": http_code,
        "wall_ms": wall_ms,
        "time_ms": internal_ms,
        "intent": intent,
        "src": src,
        "conf": conf,
        "docs": docs_count,
        "preview": str(resp_text)[:110].replace("\r", " ").replace("\n", " "),
        "error": err,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Cold-Start Concurrency Canary Probe")
    ap.add_argument("--url", default="http://127.0.0", help="Target endpoint URL")
    ap.add_argument("--concurrency", "-n", type=int, default=4, help="Number of simultaneous requests")
    ap.add_argument("--query", "-q", default="What is the BME688 sensor and what does it measure?", help="Query string")
    ap.add_argument("--field", default="query", help="JSON payload key name (e.g., 'query' or 'message')")
    ap.add_argument("--timeout", type=int, default=600, help="Request timeout in seconds")
    args = ap.parse_args()

    payload_bytes = json.dumps({args.field: args.query}, ensure_ascii=False).encode("utf-8")
    print(f"Canary Probe | url={args.url} | concurrency={args.concurrency} | timeout={args.timeout}s", flush=True)

    t_total_start = time.monotonic()
    results = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        futures = [
            pool.submit(send_probe, i, args.url, payload_bytes, args.timeout)
            for i in range(1, args.concurrency + 1)
        ]
        for fut in concurrent.futures.as_completed(futures):
            results.append(fut.result())

    wall_total_ms = int((time.monotonic() - t_total_start) * 1000)
    results.sort(key=lambda x: x["req_id"])

    print(f"wall_total_ms={wall_total_ms}", flush=True)
    failures = 0
    doc_counts = set()

    for r in results:
        if r["http"] != 200 or r["error"]:
            failures += 1
        if r["docs"] != "":
            doc_counts.add(r["docs"])

        print(
            f"req{r['req_id']}: http={r['http']} wall={r['wall_ms']}ms "
            f"time_ms={r['time_ms']} intent={r['intent']} src={r['src']} "
            f"conf={r['conf']} docs={r['docs']}"
            + (f" err={r['error']}" if r["error"] else ""),
            flush=True,
        )
        if r["preview"]:
            print(f"   resp: {r['preview']}", flush=True)

    # Race condition check: inconsistent document counts across identical concurrent queries
    drift_detected = len(doc_counts) > 1
    if drift_detected:
        print(f"WARNING: Inconsistent matched_docs across concurrent threads: {doc_counts}", file=sys.stderr)

    return 1 if (failures > 0 or drift_detected) else 0


if __name__ == "__main__":
    sys.exit(main())
