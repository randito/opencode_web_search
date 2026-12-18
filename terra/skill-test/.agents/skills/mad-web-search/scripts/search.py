#!/usr/bin/env python3
"""One-shot, bounded DDGS text search with JSON output."""
import argparse
import json
import re
import subprocess
import sys
from urllib.parse import urlsplit

TIMEOUT = 30
BACKENDS = ("auto", "bing", "brave", "duckduckgo", "google", "grokipedia", "mojeek", "startpage", "yandex", "yahoo", "wikipedia")


def fail(code, message, status):
    print(json.dumps({"error": {"code": code, "message": message}}, ensure_ascii=True, separators=(",", ":")), file=sys.stderr)
    return status


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)


def parse_args(argv):
    p = Parser(description="Search the public web using DDGS")
    p.add_argument("query", help="search query (preserved verbatim)")
    p.add_argument("--limit", type=int, default=5, help="maximum results, 1-20 (default 5)")
    p.add_argument("--region", help="DDGS region, e.g. us-en")
    p.add_argument("--time", choices=("d", "w", "m", "y"), help="past day, week, month, or year")
    p.add_argument("--backend", choices=BACKENDS, default="auto")
    args = p.parse_args(argv)
    if not args.query.strip() or len(args.query) > 2000:
        raise ValueError("query must contain non-whitespace and be at most 2000 characters")
    if not 1 <= args.limit <= 20:
        raise ValueError("limit must be between 1 and 20")
    if args.region is not None and not re.fullmatch(r"[a-z]{2}-[a-z]{2}", args.region):
        raise ValueError("region must have the form us-en")
    return args


def normalize(items, limit):
    results, seen = [], set()
    for item in items:
        if not isinstance(item, dict):
            continue
        url = item.get("href") or item.get("url")
        if not isinstance(url, str) or len(url) > 2048 or any(c.isspace() or ord(c) < 32 for c in url):
            continue
        try:
            parsed = urlsplit(url)
            if parsed.scheme.lower() not in ("http", "https") or not parsed.hostname or parsed.username is not None or parsed.password is not None:
                continue
            _ = parsed.port
        except ValueError:
            continue
        if url in seen:
            continue
        seen.add(url)
        title, snippet = item.get("title"), item.get("body", item.get("snippet"))
        results.append({"title": title[:300] if isinstance(title, str) else None,
                        "url": url, "snippet": snippet[:800] if isinstance(snippet, str) else None})
        if len(results) >= limit:
            break
    return results


def search(args):
    try:
        from ddgs import DDGS
        from ddgs.exceptions import DDGSException, TimeoutException, RatelimitException
    except ImportError:
        return fail("dependency_missing", "DDGS is unavailable; see INSTALL.md for setup.", 3)
    kwargs = {"max_results": args.limit, "backend": args.backend}
    if args.region is not None:
        kwargs["region"] = args.region
    if args.time is not None:
        kwargs["timelimit"] = args.time
    try:
        raw = DDGS(timeout=8).text(args.query, **kwargs)
        results = normalize(raw, args.limit)
    except RatelimitException:
        return fail("rate_limited", "Search service rate limited the request; try again later.", 4)
    except TimeoutException:
        return fail("timeout", "Search service timed out; try again later.", 5)
    except (DDGSException, OSError) as exc:
        if isinstance(exc, DDGSException) and str(exc) == "No results found.":
            print(json.dumps({"query": args.query, "count": 0, "results": []}, ensure_ascii=True, separators=(",", ":")))
            return 0
        text = str(exc).lower()
        if "429" in text or "ratelimit" in text or "rate limit" in text:
            return fail("rate_limited", "Search service rate limited the request; try again later.", 4)
        return fail("search_failed", "Search failed; check network access and upstream availability.", 4)
    except Exception:
        return fail("search_failed", "Search failed unexpectedly; check upstream availability.", 4)
    print(json.dumps({"query": args.query, "count": len(results), "results": results}, ensure_ascii=True, separators=(",", ":")))
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    worker = bool(argv and argv[0] == "--worker")
    if worker:
        argv = argv[1:]
    try:
        args = parse_args(argv)
    except ValueError as exc:
        return fail("invalid_arguments", str(exc), 2)
    if worker:
        return search(args)
    try:
        proc = subprocess.run([sys.executable, __file__, "--worker", *argv], capture_output=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return fail("timeout", "Search exceeded 30 seconds; try again later.", 5)
    except OSError:
        return fail("execution_failed", "Could not start search process.", 3)
    if proc.returncode == 0:
        sys.stdout.buffer.write(proc.stdout)
    else:
        sys.stderr.buffer.write(proc.stderr or b'{"error":{"code":"execution_failed","message":"Search process failed."}}\n')
    return proc.returncode if proc.returncode >= 0 else 3


if __name__ == "__main__":
    sys.exit(main())
