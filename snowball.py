#!/usr/bin/env python3
"""Backward/forward snowballing from seed papers via OpenAlex.

Usage:
  python snowball.py 10.1145/3319502.3374829 W2895347742 \
      --direction both --out sweep --mailto you@example.com

Seeds are DOIs or OpenAlex work IDs (W...). For each seed:
  backward = the seed's reference list
  forward  = works citing the seed

Results are deduplicated against candidates.csv in --out (the running sweep),
so the printed "new" fraction is the saturation signal: when a round is
mostly already-seen (roughly >=80%), the sweep has converged.

Outputs: snowball_round.csv (new works only, utf-8-sig), sweep_log.json updated.
Stdlib only.
"""
import argparse, csv, json, os, re, sys, time
import urllib.parse, urllib.request

UA = "academic-writing-skill/2.0 (snowball)"


def http_get(url, retries=3, backoff=2.0):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < retries - 1:
                time.sleep(backoff * (2 ** attempt))
                continue
            print(f"  [http {e.code}] {url[:90]}", file=sys.stderr)
            return None
        except Exception as e:
            print(f"  [error] {e}", file=sys.stderr)
            return None
    return None


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", "", (t or "").casefold())


def dedup_key(rec):
    return ("doi:" + rec["doi"].lower()) if rec.get("doi") else ("t:" + norm_title(rec["title"]))


def deinvert(inv):
    if not inv:
        return ""
    pos = {}
    for word, idxs in inv.items():
        for i in idxs:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


def to_record(w):
    loc = (w.get("primary_location") or {}).get("source") or {}
    return {
        "title": w.get("display_name") or "",
        "authors": "; ".join(a["author"]["display_name"] for a in w.get("authorships", [])[:12]),
        "year": w.get("publication_year"),
        "venue": loc.get("display_name") or "",
        "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
        "abstract": deinvert(w.get("abstract_inverted_index"))[:2500],
        "cited_by": w.get("cited_by_count", 0),
        "source": "openalex",
        "id": w.get("id", ""),
        "url": w.get("doi") or w.get("id", ""),
    }


def resolve_seed(seed, mailto):
    """DOI or W-id -> full OpenAlex work object."""
    sid = seed.strip()
    if re.match(r"^(https?://openalex\.org/)?[Ww]\d+$", sid):
        wid = sid.split("/")[-1].upper()
        url = f"https://api.openalex.org/works/{wid}"
    else:
        doi = sid.replace("https://doi.org/", "")
        url = f"https://api.openalex.org/works/doi:{urllib.parse.quote(doi, safe='')}"
    if mailto:
        url += "?mailto=" + urllib.parse.quote(mailto)
    raw = http_get(url)
    return json.loads(raw) if raw else None


def fetch_by_ids(work_ids, mailto):
    """Batch-fetch works by OpenAlex ID (filter supports |, batches of 50)."""
    out = []
    ids = [w.split("/")[-1] for w in work_ids]
    for i in range(0, len(ids), 50):
        batch = "|".join(ids[i:i + 50])
        p = {"filter": f"openalex_id:{batch}", "per-page": 50}
        if mailto:
            p["mailto"] = mailto
        raw = http_get("https://api.openalex.org/works?" + urllib.parse.urlencode(p))
        if raw:
            out.extend(json.loads(raw).get("results", []))
    return out


def fetch_citing(work_id, n, mailto):
    wid = work_id.split("/")[-1]
    p = {"filter": f"cites:{wid}", "per-page": min(n, 200), "sort": "cited_by_count:desc"}
    if mailto:
        p["mailto"] = mailto
    raw = http_get("https://api.openalex.org/works?" + urllib.parse.urlencode(p))
    return json.loads(raw).get("results", []) if raw else []


FIELDS = ["include", "title", "authors", "year", "venue", "doi", "cited_by",
          "source", "id", "url", "abstract", "via_seed", "direction"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("seeds", nargs="+", help="DOIs or OpenAlex W-ids")
    ap.add_argument("--direction", choices=["back", "fwd", "both"], default="both")
    ap.add_argument("--max-per-seed", type=int, default=100)
    ap.add_argument("--out", default="sweep")
    ap.add_argument("--mailto", default="")
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    seen = set()
    cand_path = os.path.join(a.out, "candidates.csv")
    if os.path.exists(cand_path):
        with open(cand_path, encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                seen.add(dedup_key(row))
    print(f"sweep contains {len(seen)} known works")

    new_records, total_returned = [], 0
    for seed in a.seeds:
        work = resolve_seed(seed, a.mailto)
        if not work:
            print(f"[seed {seed}] could not resolve — check the DOI/ID")
            continue
        print(f"[seed] {work.get('display_name','?')[:80]} ({work.get('publication_year')})")

        harvested = []
        if a.direction in ("back", "both"):
            refs = (work.get("referenced_works") or [])[:a.max_per_seed]
            back = fetch_by_ids(refs, a.mailto)
            harvested += [(w, "backward") for w in back]
            print(f"  backward: {len(back)} of {len(work.get('referenced_works') or [])} references fetched")
        if a.direction in ("fwd", "both"):
            fwd = fetch_citing(work["id"], a.max_per_seed, a.mailto)
            harvested += [(w, "forward") for w in fwd]
            print(f"  forward: {len(fwd)} citing works (of {work.get('cited_by_count')}) fetched")

        total_returned += len(harvested)
        for w, direction in harvested:
            r = to_record(w)
            k = dedup_key(r)
            if k in seen or not r["title"]:
                continue
            seen.add(k)
            r["via_seed"] = seed
            r["direction"] = direction
            new_records.append(r)

    out_path = os.path.join(a.out, "snowball_round.csv")
    with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in sorted(new_records, key=lambda r: r.get("cited_by") or 0, reverse=True):
            w.writerow({**{"include": ""}, **r})

    log_path = os.path.join(a.out, "sweep_log.json")
    old = json.load(open(log_path, encoding="utf-8")) if os.path.exists(log_path) else []
    pct_new = (100 * len(new_records) / total_returned) if total_returned else 0
    old.append({"ts": time.strftime("%Y-%m-%d %H:%M"), "snowball_seeds": a.seeds,
                "direction": a.direction, "returned": total_returned,
                "new": len(new_records), "pct_new": round(pct_new, 1)})
    json.dump(old, open(log_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(f"\nround: {total_returned} works returned → {len(new_records)} new ({pct_new:.0f}% new) → {out_path}")
    print("Saturation guide: <20% new means the sweep has likely converged."
          if pct_new < 20 else
          "Still finding new work — review the round, add strong finds as seeds, run again.")
    print("Merge kept rows into candidates.csv after relevance-coding the include column.")


if __name__ == "__main__":
    main()
