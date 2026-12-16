#!/usr/bin/env python3
"""Plan or run bounded AnyCap domain queries, or compare saved Alexandria JSON."""

import argparse
import csv
import json
import math
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote, urlsplit, urlunsplit

TOOL = "domains/ranked-keywords"


def domain(value):
    name = value.strip().lower().rstrip(".").encode("idna").decode()
    if (len(name) > 253 or "." not in name or name.split(".")[-1].isdigit()
            or not all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", part)
                       for part in name.split("."))):
        raise ValueError("Use bare public domains without paths, ports or credentials")
    return name


def number(value):
    if type(value) in (float, int) and math.isfinite(value) and value >= 0:
        return value
    return None


def options(args, target):
    top = 100 if target in args.site else args.top
    filters = [["ranked_serp_element.serp_item.rank_group", "<=", top], "and",
               ["ranked_serp_element.is_lost", "=", False]]
    if args.topic:
        pattern = "|".join(re.escape(t).replace(r"\ ", " ") for t in args.topic)
        filters.extend(["and", ["keyword_data.keyword", "regex", pattern]])
    return dict(target=target, location_code=args.location, language_code=args.language,
                item_types=["organic"], limit=args.limit,
                order_by=["keyword_data.keyword_info.search_volume,desc",
                          "ranked_serp_element.serp_item.rank_group,asc"],
                filters=json.dumps(filters, separators=(",", ":")))


def cli(args, *cmd):
    return subprocess.run([args.cli, *cmd], capture_output=True, text=True,
                          env=dict(os.environ, ANYCAP_NO_UPDATE="1"))


def preflight(args):
    help_text = cli(args, "alexandria", "--help")
    if help_text.returncode or "--capability" not in help_text.stdout:
        raise ValueError("This AnyCap CLI lacks alexandria. Use a compatible --cli or saved --input.")
    status = cli(args, "status")
    if status.returncode:
        raise ValueError("Check AnyCap authentication and service with 'anycap status'.")
    data = json.loads(status.stdout).get("data") or {}
    svc = data.get("service") or {}
    if not data.get("user") or not (svc.get("features") or {}).get("web.alexandria"):
        raise ValueError("Authenticated AnyCap status must include web.alexandria.")
    if args.expect_env and svc.get("env") != args.expect_env:
        raise ValueError("Unexpected AnyCap environment. No domain lookup was sent.")


def fetch(args, query, raw):
    path = raw / (query["target"] + ".json")
    # A durable marker prevents an interrupted call being mistaken for a missing lookup.
    path.with_suffix(".params").write_text(json.dumps(query), encoding="utf-8")
    proc = cli(args, "alexandria", "--provider", "dataforseo", "--capability", TOOL,
               "--options", json.dumps(query))
    path.write_text(proc.stdout, encoding="utf-8")
    if proc.returncode:
        try:
            result = json.loads(proc.stdout)
        except ValueError:
            result = {}
        diagnostic = {k: result[k] for k in ("error", "stage", "request_id", "trace_id", "task_id")
                      if isinstance(result, dict) and isinstance(result.get(k), str)}
        raise ValueError(f"Lookup failed. Check {path} before resubmitting. {diagnostic}")
    return path


def market(obj, args):
    if obj.get("location_code") != args.location or obj.get("language_code") != args.language:
        raise ValueError("Missing or mixed market. Separate inputs by location and language.")


def project(item, target, args):
    kw = item["keyword_data"]
    market(kw, args)
    elem = item["ranked_serp_element"]
    hit = elem["serp_item"]
    if elem.get("is_lost") or hit.get("type") != "organic":
        return None
    rank = hit["rank_group"]
    if type(rank) is not int or rank < 1:
        raise ValueError("Invalid organic rank")
    if rank > (100 if target in args.site else args.top):
        return None
    word = kw["keyword"].strip()
    if any(t.casefold() in word.casefold() for t in args.exclude):
        return None
    if not word or (args.topic and not any(t.casefold() in word.casefold() for t in args.topic)):
        return None
    url = urlsplit(hit["url"])
    host = (url.hostname or "").lower().encode("idna").decode()
    if (url.scheme not in ("http", "https") or url.username is not None
            or (host != target and not host.endswith("." + target))):
        raise ValueError("Landing page does not belong to the reported target")
    info = kw.get("keyword_info") or {}
    return dict(domain=target, keyword=word, organic_rank=rank, absolute_rank=number(hit.get("rank_absolute")),
                monthly_searches=number(info.get("search_volume")),
                kd=number((kw.get("keyword_properties") or {}).get("keyword_difficulty")),
                keyword_etv=number(hit.get("etv")),
                intent=(kw.get("search_intent_info") or {}).get("main_intent"),
                url=urlunsplit((url.scheme, url.netloc, url.path, "", "")),
                rank_updated=(elem.get("last_updated_time") or "")[:10],
                volume_updated=(info.get("last_updated_time") or "")[:10])


def read_input(path, args, expected=None):
    doc = json.loads(path.read_text(encoding="utf-8-sig"))
    data = doc.get("data") or {}
    if (doc.get("status") != "success" or data.get("provider") != "dataforseo"
            or data.get("capability") != TOOL):
        raise ValueError(f"Expected a successful AnyCap {TOOL} response")
    blocks = data["result"]
    if not isinstance(blocks, list) or len(blocks) != 1:
        raise ValueError("Expected exactly one domain result per file")
    block = blocks[0]
    market(block, args)
    target = domain(block["target"])
    if expected and target != expected:
        raise ValueError("Returned domain differs from the requested domain")
    items = block["items"]
    if items is None and not block.get("items_count") and not block.get("total_count"):
        items = []
    if not isinstance(items, list) or (block.get("items_count") is not None and block["items_count"] != len(items)):
        raise ValueError("Incomplete or invalid items array")
    rows = [project(item, target, args) for item in items]
    organic = (block.get("metrics") or {}).get("organic") or {}
    source = dict(source=path.name, domain=target, role="own" if target in args.site else "competitor",
                  returned_rows=len(items), retained_rows=sum(r is not None for r in rows),
                  matched_by_provider=number(block.get("total_count")),
                  filtered_organic_etv=number(organic.get("etv")), reported_credits=number(data.get("credit_cost")))
    return source, [row for row in rows if row]


def compare(rows, sites):
    # Merge pagination and overlapping samples, preferring fresher evidence.
    best = {}
    for row in rows:
        key = row["domain"], row["keyword"]
        prev = best.get(key)
        if not prev or (row["rank_updated"], -row["organic_rank"]) > (prev["rank_updated"], -prev["organic_rank"]):
            best[key] = row
    competitors, own = defaultdict(list), defaultdict(list)
    for (site, word), row in best.items():
        (own if site in sites else competitors)[word].append(row)
    opportunities = []
    for word, hits in competitors.items():
        hits.sort(key=lambda h: (h["organic_rank"], h["domain"]))
        leader = hits[0]
        current = min(own[word], key=lambda h: h["organic_rank"], default={})
        rank = current.get("organic_rank")
        if not sites:
            signal = "research"
        elif not current:
            signal = "not_observed"
        elif rank <= leader["organic_rank"]:
            signal = "defend"
        elif 11 <= rank <= 20:
            signal = "near_top_10"
        else:
            signal = "behind"
        opportunities.append(dict(keyword=word, signal=signal, competitors=len(hits),
                                  monthly_searches=leader["monthly_searches"], kd=leader["kd"],
                                  best_keyword_etv=leader["keyword_etv"],
                                  best_domain=leader["domain"], best_rank=leader["organic_rank"],
                                  best_url=leader["url"], best_rank_updated=leader["rank_updated"],
                                  own_rank=rank, own_url=current.get("url"), own_rank_updated=current.get("rank_updated"),
                                  evidence=" | ".join(f"{h['domain']} #{h['organic_rank']}" for h in hits)))
    opportunities.sort(key=lambda r: (-r["competitors"], -(r["monthly_searches"] or 0), r["keyword"]))
    return sorted(best.values(), key=lambda r: (r["domain"], r["organic_rank"], r["keyword"])), opportunities


def safe_cell(v):
    if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + v
    return v


def save_csv(path, rows, args):
    if not rows:
        return
    with path.open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["location_code", "language_code", *rows[0]])
        for row in rows:
            writer.writerow([args.location, args.language, *(safe_cell(v) for v in row.values())])


def page_link(url, label):
    return f"[{label}]({quote(url, safe=':/%-._~')})"


def query_text(word):
    # Keep punctuation in queries like C++ and C# without breaking Markdown tables.
    return re.sub(r"[&<>|\\*_`~\[\]]", lambda m: f"&#{ord(m[0])};", " ".join(word.split()))


def report(args, sources, rows):
    rankings, candidates = compare(rows, args.site)
    save_csv(args.out / "sources.csv", sources, args)
    save_csv(args.out / "rankings.csv", rankings, args)
    save_csv(args.out / "opportunities.csv", candidates, args)
    costs = [s["reported_credits"] for s in sources]
    summary = dict(mode="live" if args.run else "offline", location_code=args.location,
                   language_code=args.language, sources=len(sources), ranking_rows=len(rankings),
                   competitor_queries=len(candidates), reported_credits=sum(x for x in costs if x is not None),
                   missing_costs=costs.count(None), output=str(args.out))
    usage = "Live collection" if args.run else "Offline replay · no new API calls"
    lines = ["# Organic keyword comparison", "",
             f"Google · {args.location} / {args.language} · competitor top {args.top}",
             f"{len(sources)} source files · {len(rankings)} ranking rows · {len(candidates)} competitor queries", "",
             f"{usage} · {summary['reported_credits']} credits reported by source files "
             f"· {costs.count(None)} sources with missing cost", "",
             "## Coverage", "", "| Domain | Role | Unique queries | Top 10 | Latest rank update |",
             "|---|---|---:|---:|---|"]
    for target in sorted({s["domain"] for s in sources}):
        subset = [r for r in rankings if r["domain"] == target]
        last = max((r["rank_updated"] for r in subset), default="") or "—"
        role = "own" if target in args.site else "competitor"
        top = sum(r["organic_rank"] <= 10 for r in subset)
        lines.append(f"| {target} | {role} | {len(subset)} | {top} | {last} |")
    lines += ["", "## Provider traffic estimates", "",
              "Each ETV applies to its original filter, before local selection. These sources can overlap.", "",
              "| Source | Provider matches | Returned | Monthly organic ETV |",
              "|---|---:|---:|---:|"]
    for src in sources:
        etv, total = src["filtered_organic_etv"], src["matched_by_provider"]
        name = re.sub(r"[^\w.-]", "_", src["source"])
        lines.append(f"| {name} | {total if total is not None else '—'} | {src['returned_rows']} "
                     f"| {round(etv, 2) if etv is not None else '—'} |")
    if args.site:
        overlap = [c for c in candidates if c["own_rank"]]
        behind = [c for c in overlap if c["own_rank"] > c["best_rank"]]
        lines += ["", "## Existing pages to review", "",
                  f"{len(overlap)} exact queries overlap. A competitor leads on {len(behind)}. "
                  f"{len(candidates) - len(overlap)} queries have no owned match in the sample."]
        if behind:
            lines += ["", "Check the competing page format and the current owner URL before adding pages.", "",
                      "| Query | Own rank | Competitor | Own update | Competitor update |",
                      "|---|---:|---|---|---|"]
            for c in sorted(behind, key=lambda r: r["signal"] != "near_top_10")[:10]:
                own = page_link(c["own_url"], c["own_rank"])
                other = page_link(c["best_url"], f"{c['best_domain']} #{c['best_rank']}")
                lines.append(f"| {query_text(c['keyword'])} | {own} | {other} | "
                             f"{c['own_rank_updated']} | {c['best_rank_updated']} |")
    if candidates:
        lines.extend(["", "## Queries to review", "", "Ordered by competitor count, then search volume. "
                      "Check product fit, brand intent and existing pages before prioritizing.", "",
                      "| Query | Monthly searches | KD | Peers | Best result | Own rank | Signal |",
                      "|---|---:|---:|---:|---|---:|---|"])
        for c in candidates[:20]:
            word = query_text(c["keyword"])
            vol, kd = (c[key] if c[key] is not None else "—" for key in ("monthly_searches", "kd"))
            other = page_link(c["best_url"], f"{c['best_domain']} #{c['best_rank']}")
            lines.append(f"| {word} | {vol} | {kd} | {c['competitors']} | {other} "
                         f"{c['best_rank_updated']} | {c['own_rank'] or '—'} | {c['signal']} |")
    else:
        lines += ["", "The sample contained no matching competitor queries."]
    lines += ["", "## Reading the files", "",
              "Rankings are historical organic positions. Missing matches mean the query was unobserved in this sample. "
              "See sources.csv for the traffic estimate for each provider query and reported cost. "
              "ETV is modeled monthly organic traffic. Never add overlapping samples or use search volume as visits.",
              "Credit values belong to the source calls. Offline replay incurs no new API usage."]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))


def check_output(out, queries):
    parent = next(p for p in out.parents if p.exists())
    if not any((p / ".git").exists() for p in (parent, *parent.parents)):
        return
    files = ["report.md", "sources.csv", "rankings.csv", "opportunities.csv"]
    files.extend(f"raw/{q['target']}.{ext}" for q in queries for ext in ("json", "params"))
    paths = "".join(str(out / name) + "\0" for name in files)
    ignored = subprocess.run(["git", "check-ignore", "-z", "--stdin"], cwd=parent,
                             input=paths, capture_output=True, text=True)
    if ignored.returncode or ignored.stdout != paths:
        raise ValueError("Keep all research files outside Git or in an ignored directory.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=domain, action="append", default=[], help="Own host. Repeat for aliases.")
    parser.add_argument("--competitor", type=domain, action="append", default=[], help="Repeat for each competitor.")
    parser.add_argument("--location", type=int, default=2840, help="DataForSEO location code (default US)")
    parser.add_argument("--language", default="en", help="Language code (default en)")
    parser.add_argument("--topic", action="append", default=[], help="Match any literal substring. Repeatable.")
    parser.add_argument("--exclude", action="append", default=[], help="Drop words containing this text locally.")
    parser.add_argument("--limit", type=int, default=100, help="Live rows per domain, 1–700")
    parser.add_argument("--top", type=int, default=20, help="Maximum competitor organic position (1–100)")
    parser.add_argument("--out", type=Path, help="New private output directory")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--input", type=Path, nargs="+", help="Saved AnyCap ranked-keywords JSON files")
    mode.add_argument("--run", action="store_true", help="Send one billable request per domain")
    parser.add_argument("--cli", default="anycap", help="AnyCap executable for live queries")
    parser.add_argument("--expect-env", help="Abort if AnyCap status reports a different environment")
    args = parser.parse_args()
    if not 1 <= args.limit <= 700 or not 1 <= args.top <= 100 or args.location < 1:
        parser.error("Check --limit, --top and --location")
    if not re.fullmatch("[a-zA-Z][a-zA-Z0-9-]{0,14}", args.language) or any(not t.strip() for t in args.topic + args.exclude):
        parser.error("Invalid language or empty topic")
    if set(args.site) & set(args.competitor):
        parser.error("Site and competitor domains must be distinct")
    if args.input and args.competitor:
        parser.error("Offline mode infers competitors from inputs other than --site")
    if not args.input and not args.competitor:
        parser.error("Specify --competitor or --input")
    queries = [options(args, d) for d in dict.fromkeys(args.site + args.competitor)]
    if not (args.input or args.run):
        print(json.dumps(dict(mode="plan", calls=len(queries), queries=queries), ensure_ascii=False))
        return
    if not args.out or args.out.exists():
        parser.error("Specify a new --out directory. Reuse saved responses with --input.")
    args.out = args.out.resolve()
    check_output(args.out, queries if args.run else [])
    if args.run:
        preflight(args)
    args.out.mkdir(parents=True, mode=0o700)
    sources, rows = [], []

    def consume(path, target=None):
        try:
            source, batch = read_input(path, args, target)
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            raise ValueError(f"Check {path} before retrying. {exc}") from exc
        sources.append(source)
        rows.extend(batch)

    if args.input:
        for path in dict.fromkeys(p.resolve() for p in args.input):
            consume(path)
        missing = set(args.site) - {s["domain"] for s in sources}
        if missing:
            raise ValueError(f"Missing baseline for {sorted(missing)}")
    else:
        raw = args.out / "raw"
        raw.mkdir()
        for query in queries:
            consume(fetch(args, query, raw), query["target"])
    report(args, sources, rows)


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
