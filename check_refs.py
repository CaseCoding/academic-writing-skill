#!/usr/bin/env python3
"""Verify a reference list against Crossref and OpenAlex.

Usage:
  python check_refs.py refs.bib --out refcheck.csv
  python check_refs.py refs.txt            # one reference per line (plain text)

For each entry, queries Crossref (query.bibliographic) and, if needed,
OpenAlex, then fuzzy-matches title + first-author surname + year (±1).

Verdicts:
  VERIFIED   strong title match, author and year consistent
  MISMATCH   a close record exists but a field disagrees (details shown)
  NOT-FOUND  nothing close in either database

NOT-FOUND does not mean fabricated: workshop papers, national-society venues,
theses, and very new preprints are thin in Crossref.
Those must be verified by hand (publisher page, arXiv, proceedings PDF)
before the manuscript ships — the point is that *someone* verified them.

Stdlib only. Output CSV is utf-8-sig.
"""
import argparse, csv, difflib, json, re, sys, time
import urllib.parse, urllib.request

UA = "academic-writing-skill/2.0 (check_refs)"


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
            return None
        except Exception:
            return None
    return None


def norm(t):
    return re.sub(r"[^a-z0-9 ]+", "", (t or "").casefold()).strip()


def title_sim(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()


# ---------------- input parsing ----------------

def parse_bib(text):
    """Minimal .bib parser: pulls title/author/year per entry."""
    entries = []
    for m in re.finditer(r"@\w+\s*\{([^,]+),(.*?)\n\}", text, re.S):
        body = m.group(2)

        def field(name):
            fm = re.search(name + r"\s*=\s*[{\"](.+?)[}\"]\s*,?\s*(?:\n|$)", body, re.S | re.I)
            return re.sub(r"\s+", " ", fm.group(1)).strip("{} ") if fm else ""
        entries.append({"key": m.group(1).strip(), "title": field("title"),
                        "author": field("author"), "year": field("year"),
                        "raw": ""})
    return entries


def parse_plain(text):
    """One reference per non-empty line; extract a year and guess the title."""
    entries = []
    for i, line in enumerate(t for t in text.splitlines() if t.strip()):
        ym = re.search(r"\((\d{4})\)|(?<!\d)(19|20)\d{2}(?!\d)", line)
        year = ym.group(1) if (ym and ym.group(1)) else (ym.group(0) if ym else "")
        entries.append({"key": f"line{i+1}", "title": "", "author": "",
                        "year": year, "raw": line.strip()})
    return entries


# ---------------- lookups ----------------

def crossref_best(query_text):
    p = {"query.bibliographic": query_text, "rows": 3}
    raw = http_get("https://api.crossref.org/works?" + urllib.parse.urlencode(p))
    if not raw:
        return None
    items = json.loads(raw).get("message", {}).get("items", [])
    return items or None


def openalex_best(query_text, mailto=""):
    p = {"search": query_text, "per-page": 3}
    if mailto:
        p["mailto"] = mailto
    raw = http_get("https://api.openalex.org/works?" + urllib.parse.urlencode(p))
    if not raw:
        return None
    return json.loads(raw).get("results", []) or None


def first_surname(author_field):
    if not author_field:
        return ""
    first = re.split(r"\s+and\s+|;", author_field)[0]
    if "," in first:
        return norm(first.split(",")[0])
    parts = first.split()
    return norm(parts[-1]) if parts else ""


def check_entry(e, mailto=""):
    query = e["title"] or e["raw"]
    if e["author"]:
        query += " " + e["author"].split(" and ")[0]
    ref_title = e["title"] or e["raw"]
    ref_year = int(e["year"]) if str(e["year"]).isdigit() else None
    surname = first_surname(e["author"]) or None

    best = {"verdict": "NOT-FOUND", "matched_title": "", "matched_year": "",
            "matched_doi": "", "similarity": 0.0, "notes": ""}

    candidates = []
    cr = crossref_best(query)
    if cr:
        for it in cr:
            candidates.append({
                "title": (it.get("title") or [""])[0],
                "year": (it.get("issued", {}).get("date-parts", [[None]])[0][0]),
                "doi": it.get("DOI", ""),
                "authors": " ".join(norm(a.get("family", "")) for a in it.get("author", []) or []),
                "db": "crossref"})
    oa = openalex_best(query, mailto)
    if oa:
        for w in oa:
            candidates.append({
                "title": w.get("display_name") or "",
                "year": w.get("publication_year"),
                "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
                "authors": " ".join(norm(a["author"]["display_name"].split()[-1])
                                    for a in w.get("authorships", [])),
                "db": "openalex"})

    def rank(entry):
        # a clean VERIFIED beats a higher-similarity record with problems
        # (e.g. an anthology reprint of the same title with the wrong year)
        return (entry["verdict"] == "VERIFIED", entry["similarity"])

    for c in candidates:
        sim = title_sim(ref_title, c["title"])
        problems = []
        if ref_year and c["year"] and abs(int(c["year"]) - ref_year) > 1:
            problems.append(f"year {c['year']} vs {ref_year}")
        if surname and c["authors"] and surname not in c["authors"]:
            problems.append(f"first author '{surname}' not in record")
        if sim >= 0.85 and not problems:
            verdict = "VERIFIED"
        elif sim >= 0.60:
            verdict = "MISMATCH"
            if sim < 0.85:
                problems.append(f"title similarity only {sim:.2f}")
        else:
            continue
        cand = {"verdict": verdict, "matched_title": c["title"],
                "matched_year": c["year"] or "", "matched_doi": c["doi"],
                "similarity": round(sim, 2),
                "notes": "; ".join(problems) + (f" [{c['db']}]" if problems else f"[{c['db']}]")}
        if rank(cand) > rank(best):
            best = cand
    return best


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("infile", help=".bib file or plain-text list (one ref per line)")
    ap.add_argument("--out", default="refcheck.csv")
    ap.add_argument("--mailto", default="")
    a = ap.parse_args()

    text = open(a.infile, encoding="utf-8-sig").read()
    entries = parse_bib(text) if "@" in text[:2000] and "{" in text else parse_plain(text)
    if not entries:
        sys.exit("no references parsed — is the file a .bib or one-ref-per-line text?")
    print(f"{len(entries)} references parsed from {a.infile}\n")

    rows, counts = [], {"VERIFIED": 0, "MISMATCH": 0, "NOT-FOUND": 0}
    for e in entries:
        r = check_entry(e, a.mailto)
        counts[r["verdict"]] += 1
        label = e["title"][:60] or e["raw"][:60]
        print(f"  {r['verdict']:<9} {e['key']:<14} {label}"
              + (f"  -> {r['notes']}" if r["verdict"] != "VERIFIED" and r["notes"] else ""))
        rows.append({"key": e["key"], "reference": e["title"] or e["raw"],
                     "ref_year": e["year"], **r})
        time.sleep(0.4)  # be polite

    with open(a.out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print(f"\n{counts['VERIFIED']} verified, {counts['MISMATCH']} mismatched, "
          f"{counts['NOT-FOUND']} not found → {a.out}")
    if counts["MISMATCH"] or counts["NOT-FOUND"]:
        print("Resolve every MISMATCH and hand-verify every NOT-FOUND before the text ships.")


if __name__ == "__main__":
    main()
