"""Audit a cut list BEFORE rendering: did we drop real content, and does every kept span end on a full sentence?

usage: cut_audit.py WORDS.json KEEP.json [--min-words 4] [--out report.json]

  WORDS.json  whisper words of the raw recording: [{"w": "so", "s": 653.16, "e": 653.42}, ...]
  KEEP.json   {"keep": [[i0, i1], ...]} inclusive word-index spans that stay in the edit

Every dropped stretch is classed as
  RETAKE     a near-copy of it is kept elsewhere (fine to drop)
  FILLER     only fillers / false starts (fine to drop)
  CONTENT?   says something the kept text never says -> listen; keep it unless it is truly redundant
Every kept span edge is checked for an abrupt start or end (a sentence cut in half).
Exit code 1 when anything needs a listen.
"""
import argparse, difflib, json, re, sys

FILLER = {"um", "uh", "erm", "hmm", "ah", "eh", "okay", "ok", "so", "yeah", "like", "and", "the", "a", "i", "mean",
          "you", "know", "sorry", "again", "wait", "let", "me", "start", "once", "more", "no", "bluh"}
# a sentence rarely ends on these; a span ending on one is probably cut mid-thought
DANGLING_END = {"and", "or", "but", "so", "because", "the", "a", "an", "of", "to", "for", "with", "in", "on", "at",
                "is", "are", "was", "were", "be", "that", "which", "who", "where", "when", "if", "then", "than",
                "we", "you", "i", "it's", "this", "these", "those", "your", "our", "my", "can", "will", "should",
                "would", "could", "need", "very", "more", "most", "into", "from", "by", "as", "about", "like"}
# a sentence rarely starts on these; a span starting on one probably lost its first half
DANGLING_START = {"of", "to", "for", "with", "than", "which", "whom", "whose", "is", "are", "was", "were", "been",
                  "s", "nt", "and", "or"}


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def best_match(drop, kept_tokens):
    """Highest similarity of `drop` against any kept window of similar length, and where."""
    n = len(drop)
    best, at = -1.0, None
    sm = difflib.SequenceMatcher(autojunk=False)
    sm.set_seq2(drop)
    for L in {max(1, n - 2), n, n + 2}:
        for i in range(0, max(1, len(kept_tokens) - L + 1)):
            sm.set_seq1([t for t, _ in kept_tokens[i:i + L]])
            r = sm.ratio()
            if r > best:
                best, at = r, kept_tokens[i][1]
    return best, at


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("words")
    ap.add_argument("keep")
    ap.add_argument("--min-words", type=int, default=4)
    ap.add_argument("--out")
    o = ap.parse_args()
    W = json.load(open(o.words))
    keep = sorted(json.load(open(o.keep))["keep"])
    kept = set(i for a, b in keep for i in range(a, b + 1))
    kept_tokens = [(norm(W[i]["w"]), W[i]["s"]) for i in sorted(kept) if norm(W[i]["w"])]
    has_punct = any(re.search(r"[.?!]$", w["w"]) for w in W)

    # dropped stretches
    drops, i = [], 0
    while i < len(W):
        if i in kept:
            i += 1
            continue
        j = i
        while j + 1 < len(W) and j + 1 not in kept:
            j += 1
        drops.append((i, j))
        i = j + 1
    report = {"dropped": [], "edges": []}
    need = 0
    for a, b in drops:
        # judge each sentence of a dropped stretch on its own: one retake must not hide a lost sentence
        chunks, c0 = [], a
        for k in range(a, b + 1):
            if re.search(r"[.?!]$", W[k]["w"]) or k == b:
                chunks.append((c0, k))
                c0 = k + 1
        for x, y in chunks:
            toks = [norm(W[k]["w"]) for k in range(x, y + 1) if norm(W[k]["w"])]
            text = " ".join(W[k]["w"] for k in range(x, y + 1))
            if not toks or all(t in FILLER for t in toks) or len(toks) < o.min_words:
                kind, ratio, at = "FILLER", None, None
            else:
                ratio, at = best_match(toks, kept_tokens)
                kind = "RETAKE" if ratio >= 0.68 else "CONTENT?"
            if kind == "CONTENT?":
                need += 1
            report["dropped"].append({"i0": x, "i1": y, "t0": W[x]["s"], "t1": W[y]["e"], "kind": kind,
                                      "match": None if ratio is None else round(ratio, 2), "kept_at": at,
                                      "text": text})

    # abrupt edges
    for a, b in keep:
        last, first = norm(W[b]["w"]), norm(W[a]["w"])
        issues = []
        if has_punct and not re.search(r"[.?!,]$", W[b]["w"]):
            issues.append("ends without punctuation")
        elif last in DANGLING_END:
            issues.append(f"ends on '{last}'")
        if a > 0 and first in DANGLING_START:
            issues.append(f"starts on '{first}'")
        if issues:
            need += 1
            ctx_end = " ".join(W[k]["w"] for k in range(max(a, b - 6), b + 1))
            ctx_start = " ".join(W[k]["w"] for k in range(a, min(b, a + 6) + 1))
            report["edges"].append({"span": [a, b], "t0": W[a]["s"], "t1": W[b]["e"], "issues": issues,
                                    "start": ctx_start, "end": ctx_end})

    for d in report["dropped"]:
        tag = {"RETAKE": "retake  ", "FILLER": "filler  ", "CONTENT?": "CONTENT?"}[d["kind"]]
        extra = f" (best kept match {d['match']} at {d['kept_at']:.1f}s)" if d["match"] is not None else ""
        print(f"{tag} {d['t0']:8.2f}-{d['t1']:8.2f}  {d['text'][:140]}{extra}")
    print()
    for e in report["edges"]:
        print(f"EDGE     {e['t0']:8.2f}-{e['t1']:8.2f}  {'; '.join(e['issues'])}:  «{e['start']} … {e['end']}»")
    c = sum(d["kind"] == "CONTENT?" for d in report["dropped"])
    print(f"\n{len(drops)} dropped stretches ({len(report['dropped'])} sentences): {c} may hold real content; {len(report['edges'])} abrupt edges."
          + ("  Listen to each before rendering." if need else "  Clean."))
    if o.out:
        json.dump(report, open(o.out, "w"), indent=1, ensure_ascii=False)
    sys.exit(1 if need else 0)


if __name__ == "__main__":
    main()
