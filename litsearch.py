#!/usr/bin/env python3
"""Multi-source literature search with dedup and an auditable sweep log.

Sources: OpenAlex (primary), Semantic Scholar (secondary, skipped gracefully
on rate limit), arXiv (only with --preprints, for the currency sweep).

Usage:
  python litsearch.py "active learning annotation" "annotation cost reduction" \
      --per-source 25 --out sweep --mailto you@example.com
  python litsearch.py "active learning annotation" --since 2024 --preprints --out sweep

Outputs in --out dir:
  candidates.csv  (utf-8-sig; one row per deduplicated work; include column blank for manual coding)
  candidates.bib  (best-effort BibTeX for the same rows)
  sweep_log.json  (append-only: every query, source, hit count, new-after-dedup)

Stdlib only. Prints stage counts so each step can be sanity-checked.
"""
import argparse, csv, json, os, re, sys, time
import urllib.parse, urllib.request
import xml.etree.ElementTree as ET

UA = "academic-writing-skill/2.0 (litsearch)"


def http_get(url, retries=3, backoff=2.0):
    """GET with retry/backoff. Returns bytes or None (caller degrades gracefully)."""
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < retries - 1:
                wait = backoff * (2 ** attempt)
                print(f"  [rate-limited] waiting {wait:.0f}s ...", file=sys.stderr)
                time.sleep(wait)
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
    """OpenAlex stores abstracts as {word: [positions]}; rebuild the text."""
    if not inv:
        return ""
    pos = {}
    for word, idxs in inv.items():
        for i in idxs:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


# ---------------- sources ----------------

def search_openalex(query, n, since, mailto):
    # title_and_abstract.search is much tighter than full-text search for lit reviews
    filters = [f"title_and_abstract.search:{query}"]
    if since:
        filters.append(f"from_publication_date:{since}-01-01")
    p = {"filter": ",".join(filters), "per-page": min(n, 200)}
    if mailto:
        p["mailto"] = mailto
    raw = http_get("https://api.openalex.org/works?" + urllib.parse.urlencode(p))
    if not raw:
        return []
    out = []
    for w in json.loads(raw).get("results", []):
        loc = (w.get("primary_location") or {}).get("source") or {}
        out.append({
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
        })
    return out


def search_s2(query, n, since):
    p = {"query": query, "limit": min(n, 100),
         "fields": "title,authors,year,venue,abstract,externalIds,citationCount"}
    if since:
        p["year"] = f"{since}-"
    raw = http_get("https://api.semanticscholar.org/graph/v1/paper/search?" + urllib.parse.urlencode(p))
    if not raw:
        print("  [s2] unavailable this run (rate limit?) — continuing with other sources", file=sys.stderr)
        return []
    out = []
    for w in json.loads(raw).get("data", []) or []:
        ext = w.get("externalIds") or {}
        out.append({
            "title": w.get("title") or "",
            "authors": "; ".join(a.get("name", "") for a in (w.get("authors") or [])[:12]),
            "year": w.get("year"),
            "venue": w.get("venue") or "",
            "doi": ext.get("DOI", "") or "",
            "abstract": (w.get("abstract") or "")[:2500],
            "cited_by": w.get("citationCount", 0),
            "source": "semanticscholar",
            "id": w.get("paperId", ""),
            "url": ("https://doi.org/" + ext["DOI"]) if ext.get("DOI") else "",
        })
    return out


def search_arxiv(query, n):
    # AND-join terms; a quoted exact phrase is usually too strict on arXiv
    terms = " AND ".join(f"all:{t}" for t in query.split())
    p = {"search_query": terms, "max_results": min(n, 100),
         "sortBy": "submittedDate", "sortOrder": "descending"}
    raw = http_get("https://export.arxiv.org/api/query?" + urllib.parse.urlencode(p))
    if not raw:
        return []
    ns = {"a": "http://www.w3.org/2005/Atom"}
    out = []
    for e in ET.fromstring(raw).findall("a:entry", ns):
        def get(tag):
            return (e.findtext(f"a:{tag}", "", ns) or "").strip()
        out.append({
            "title": re.sub(r"\s+", " ", get("title")),
            "authors": "; ".join((a.findtext("a:name", "", ns) or "") for a in e.findall("a:author", ns)[:12]),
            "year": int(get("published")[:4]) if get("published") else None,
            "venue": "arXiv (preprint)",
            "doi": "",
            "abstract": re.sub(r"\s+", " ", get("summary"))[:2500],
            "cited_by": "",
            "source": "arxiv",
            "id": get("id"),
            "url": get("id"),
        })
    return out


# ---------------- outputs ----------------

FIELDS = ["include", "title", "authors", "year", "venue", "doi", "cited_by",
          "source", "id", "url", "abstract"]


def write_csv(path, records):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in records:
            row = {k: r.get(k, "") for k in FIELDS}
            w.writerow(row)


def bib_entry(r, i):
    surname = (r["authors"].split(";")[0].split()[-1] if r.get("authors") else "anon")
    key = re.sub(r"[^A-Za-z0-9]", "", f"{surname}{r.get('year') or ''}") or f"ref{i}"
    lines = [f"@article{{{key}_{i},",
             f"  title = {{{r.get('title','')}}},",
             f"  author = {{{(r.get('authors') or '').replace('; ', ' and ')}}},"]
    if r.get("year"):
        lines.append(f"  year = {{{r['year']}}},")
    if r.get("venue"):
        lines.append(f"  journal = {{{r['venue']}}},")
    if r.get("doi"):
        lines.append(f"  doi = {{{r['doi']}}},")
    lines.append("}")
    return "\n".join(lines)


def load_existing(outdir):
    path = os.path.join(outdir, "candidates.csv")
    rows, keys = [], set()
    if os.path.exists(path):
        with open(path, encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        keys = {dedup_key(r) for r in rows}
    return rows, keys, path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("queries", nargs="+")
    ap.add_argument("--per-source", type=int, default=25)
    ap.add_argument("--since", type=int, help="only works from this year on (currency sweep)")
    ap.add_argument("--preprints", action="store_true", help="also query arXiv")
    ap.add_argument("--no-s2", action="store_true", help="skip Semantic Scholar")
    ap.add_argument("--out", default="sweep")
    ap.add_argument("--mailto", default="", help="email for OpenAlex polite pool")
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    existing_rows, seen, csv_path = load_existing(a.out)
    log, fresh, raw_total = [], [], 0

    for q in a.queries:
        sources = [("openalex", lambda q=q: search_openalex(q, a.per_source, a.since, a.mailto))]
        if not a.no_s2:
            sources.append(("semanticscholar", lambda q=q: search_s2(q, a.per_source, a.since)))
        if a.preprints:
            sources.append(("arxiv", lambda q=q: search_arxiv(q, a.per_source)))
        for name, fn in sources:
            recs = fn()
            raw_total += len(recs)
            new = 0
            for r in recs:
                k = dedup_key(r)
                if k in seen or not r["title"]:
                    continue
                seen.add(k)
                fresh.append(r)
                new += 1
            log.append({"ts": time.strftime("%Y-%m-%d %H:%M"), "query": q, "source": name,
                        "hits": len(recs), "new_after_dedup": new,
                        "since": a.since, "preprints": a.preprints})
            print(f"[{name}] '{q}': {len(recs)} hits, {new} new")

    # keep the APIs' relevance order — re-sorting by citations buries relevant
    # recent work under generic high-citation surveys
    all_rows = existing_rows + fresh
    write_csv(csv_path, all_rows)

    with open(os.path.join(a.out, "candidates.bib"), "w", encoding="utf-8") as f:
        f.write("\n\n".join(bib_entry(r, i) for i, r in enumerate(all_rows)))

    log_path = os.path.join(a.out, "sweep_log.json")
    old = json.load(open(log_path, encoding="utf-8")) if os.path.exists(log_path) else []
    json.dump(old + log, open(log_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(f"\n{len(a.queries)} queries → {raw_total} records → {len(fresh)} new after dedup "
          f"({len(existing_rows)} already in sweep) → {len(all_rows)} total in {csv_path}")
    print("Next: read abstracts, mark the include column (y/n + reason), pick seeds for snowball.py")


if __name__ == "__main__":
    main()
