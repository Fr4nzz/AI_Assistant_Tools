#!/usr/bin/env python3
"""Deterministic prose linter and readability summary for manuscripts and chat replies."""

import argparse
import json
import re
import sys
from pathlib import Path

BRITISH_WORDS = {
    "colour": "color",
    "colours": "colors",
    "coloured": "colored",
    "colouring": "coloring",
    "behaviour": "behavior",
    "behaviours": "behaviors",
    "behavioural": "behavioral",
    "modelling": "modeling",
    "modelled": "modeled",
    "analyse": "analyze",
    "analysed": "analyzed",
    "analysing": "analyzing",
    "optimise": "optimize",
    "optimised": "optimized",
    "optimising": "optimizing",
    "catalogue": "catalog",
    "neighbour": "neighbor",
    "neighbours": "neighbors",
    "neighbouring": "neighboring",
    "centre": "center",
    "centres": "centers",
    "favour": "favor",
    "favours": "favors",
    "favoured": "favored",
    "generalise": "generalize",
    "generalised": "generalized",
    "summarised": "summarized",
    "summarise": "summarize",
}

# Match explicit ledger/experiment codes without flagging biology/stats terms like C3, C4, R2.
INTERNAL_CODE_RE = re.compile(
    r"\b(?:p_Holm|DRAFT_v\d+|exp\d{2,}|wave_?\d+[a-z]?|run_\d+|claim_[A-Z0-9]+|[CR][1-9][a-c])\b"
    r"|\b(?:C1|C2|C5|C6|R1|R3|R4|R5|R6)\b(?=\s*(?:[:=]|vs\.?|\(|\b(?:test|claim|wave|result|model|slope|effect)\b))"
)
HYPHEN_SLOGAN_RE = re.compile(r"\b[a-z]{2,}(?:-[a-z]{2,}){2,}\b")
HYPHEN_ALLOWLIST = {
    "up-to-date",
    "day-to-day",
    "one-to-one",
    "step-by-step",
    "before-and-after",
    "out-of-vocabulary",
    "out-of-distribution",
    "leave-one-out",
    "end-to-end",
    "state-of-the-art",
    "keep-or-discard",
    "run-to-run",
    "word-for-word",
    "fine-scale-only",
}
HISTORY_RE = re.compile(r"\b(?:now included|previously implemented|upgraded from|earlier prototype)\b", re.I)
RATHER_THAN_RE = re.compile(r"\brather\s+than\b", re.I)
CHAT_COUNT_CHAIN_RE = re.compile(r"(?:\b\d+/\d+\b[^.\n]{0,40}){3,}")
BACKTICK_NUM_RE = re.compile(r"`[-+]?\d[\d.,%]*`")
ACRONYMS = ("AUC", "VIF", "PGLS", "TRI", "REML", "LOGO", "GLMM", "PERMANOVA")
PAREN_RE = re.compile(r"\([^()]*;[^()]*\)")
AUTHOR_YEAR_PART_RE = re.compile(
    r"^(?:(?:see|e\.g\.|cf\.)\s+)?[A-ZÀ-ÖØ-Þ][A-Za-zÀ-ÖØ-öø-ÿ'-]+"
    r"(?:\s+(?:et\s+al\.|(?:&|and)\s+[A-ZÀ-ÖØ-Þ][A-Za-zÀ-ÖØ-öø-ÿ'-]+))*"
    r",?\s+(?:19|20)\d{2}[a-z]?(?:\s*,\s*p+\.\s*\d+[-–\d]*)?$"
)

ADVISORY_RULES = {"long-sentence", "dense-paragraph", "hyphen-slogan", "undefined-acronym"}


def exempt_author_year_semicolons(match):
    inner = match.group(0)[1:-1]
    parts = [p.strip() for p in inner.split(";")]
    if len(parts) >= 2 and all(AUTHOR_YEAR_PART_RE.match(p) for p in parts):
        return "(" + ", ".join(parts) + ")"
    return match.group(0)


def strip_code_and_citations(line):
    cleaned = re.sub(r"`[^`]*`", "", line)
    cleaned = re.sub(r"\[@[^\]]+\]", "", cleaned)
    cleaned = PAREN_RE.sub(exempt_author_year_semicolons, cleaned)
    cleaned = re.sub(r"\[[^\]]+\]\([^)]*\)", "", cleaned)
    cleaned = re.sub(r"https?://\S+", "", cleaned)
    return cleaned


def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑÜ0-9(\[¿¡])", text.strip())
    return [p.strip() for p in parts if len(p.split()) >= 3]


def strip_frontmatter(lines):
    """Return (start_offset, body_lines) skipping leading YAML frontmatter if present."""
    if lines and lines[0].strip() == "---":
        for i in range(1, min(len(lines), 40)):
            if lines[i].strip() == "---":
                return i + 1, lines[i + 1 :]
    return 0, lines


def extract_prose_blocks(lines):
    """Yield (start_line_no, paragraph_text) skipping frontmatter, code blocks, headings, tables, and blockquotes."""
    offset, body = strip_frontmatter(lines)
    in_code = False
    buf = []
    start = offset + 1
    for rel_idx, raw in enumerate(body, 1):
        idx = offset + rel_idx
        s = raw.strip()
        if s.startswith("```"):
            if buf:
                yield start, " ".join(buf)
                buf = []
            in_code = not in_code
            continue
        if in_code:
            continue
        if not s or s.startswith("#") or s.startswith("|") or s.startswith(">"):
            if buf:
                yield start, " ".join(buf)
                buf = []
            continue
        if re.match(r"^(?:[-*+]|\d+\.)\s+", s):
            if buf:
                yield start, " ".join(buf)
                buf = []
            yield idx, re.sub(r"^(?:[-*+]|\d+\.)\s+", "", s)
            continue
        if not buf:
            start = idx
        buf.append(s)
    if buf:
        yield start, " ".join(buf)


def acronym_is_defined(acr, prose):
    """True when prose expands the acronym in words, not digits like 'AUC (95% CI 0.7-0.9)'."""
    before = re.search(rf"\b[A-Za-z]{{3,}}(?:[\s-]+[A-Za-z]{{2,}}){{1,6}}\s*\({acr}\)", prose)
    after = re.search(rf"\b{acr}\s*\([A-Za-z]{{3,}}(?:[\s-]+[A-Za-z]{{2,}}){{1,6}}\)", prose)
    return bool(before or after)


def lint_text(text, mode="manuscript"):
    lines = text.splitlines()
    offset, body = strip_frontmatter(lines)
    hits = []
    in_code = False
    seen_acronyms = set()

    for rel_idx, raw in enumerate(body, 1):
        idx = offset + rel_idx
        s = raw.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code or s.startswith("|"):
            continue
        prose = strip_code_and_citations(raw)

        if "\u2014" in prose:
            hits.append((idx, "error", "em-dash", "Em dash found; replace with a period, comma, or parentheses."))
        if ";" in prose:
            hits.append((idx, "error", "prose-semicolon", "Semicolon in prose outside citations; split into two sentences."))
        if RATHER_THAN_RE.search(prose):
            hits.append((idx, "error", "rather-than", "Habitual contrast filler; replace with 'instead of', 'not', or two sentences."))
        if HISTORY_RE.search(prose):
            hits.append((idx, "error", "draft-history", "Drafting-history phrasing in finished text; present only the final system."))
        if mode == "manuscript":
            for m in INTERNAL_CODE_RE.finditer(prose):
                hits.append((idx, "error", "internal-code", f"Internal code '{m.group(0)}' in manuscript prose; describe in plain words."))
            if "`" in raw and not s.startswith("#"):
                hits.append((idx, "error", "manuscript-backtick", "Backticks in manuscript prose; format as plain text."))
            for m in HYPHEN_SLOGAN_RE.finditer(prose):
                if m.group(0) not in HYPHEN_ALLOWLIST:
                    hits.append((idx, "advisory", "hyphen-slogan", f"Multi-hyphen phrase '{m.group(0)}'; unpack into plain words if it reads like a slogan."))
        if mode == "chat":
            for m in INTERNAL_CODE_RE.finditer(prose):
                hits.append((idx, "error", "chat-internal-code", f"Internal code '{m.group(0)}' in chat reply; use a plain self-explanatory name."))
            if BACKTICK_NUM_RE.search(raw):
                hits.append((idx, "error", "chat-backtick-num", "Backticked number in chat reply; write plain numbers."))
            if CHAT_COUNT_CHAIN_RE.search(prose):
                hits.append((idx, "error", "chat-count-chain", "Long chain of verification counts in chat; put receipts in a file."))

        for word_match in re.finditer(r"\b[A-Za-z]+\b", prose):
            lw = word_match.group(0).lower()
            if lw in BRITISH_WORDS:
                hits.append((idx, "error", "british-spelling", f"British spelling '{word_match.group(0)}'; use American '{BRITISH_WORDS[lw]}'."))

        if mode == "manuscript":
            for acr in ACRONYMS:
                if acr in seen_acronyms:
                    continue
                if re.search(rf"\b{acr}\b", prose):
                    seen_acronyms.add(acr)
                    if not acronym_is_defined(acr, prose):
                        hits.append((idx, "advisory", "undefined-acronym", f"Acronym '{acr}' appears before a plain-word expansion."))

    sent_lengths = []
    openers = []
    word_total = 0
    digit_tokens = 0
    for start_line, para in extract_prose_blocks(lines):
        cleaned = strip_code_and_citations(para)
        words = cleaned.split()
        word_total += len(words)
        digit_tokens += sum(1 for w in words if re.search(r"\d", w))
        sents = split_sentences(cleaned)
        if sents:
            openers.append((start_line, sents[0][:140]))
            lens = [len(s.split()) for s in sents]
            sent_lengths.extend(lens)
            for s_len in lens:
                if s_len > 35:
                    hits.append((start_line, "advisory", "long-sentence", f"Sentence has {s_len} words (>35); consider splitting."))
            mean_p = sum(lens) / len(lens)
            if len(sents) >= 3 and mean_p > 25:
                hits.append((start_line, "advisory", "dense-paragraph", f"Paragraph mean sentence length is {mean_p:.1f} words (>25)."))

    sent_lengths_sorted = sorted(sent_lengths)
    mean_sent = sum(sent_lengths) / len(sent_lengths) if sent_lengths else 0.0
    p90_sent = sent_lengths_sorted[int(0.9 * (len(sent_lengths_sorted) - 1))] if sent_lengths_sorted else 0
    over_35_pct = (100.0 * sum(1 for n in sent_lengths if n > 35) / len(sent_lengths)) if sent_lengths else 0.0
    error_hits = sum(1 for h in hits if h[1] == "error")
    summary = {
        "words": word_total,
        "sentences": len(sent_lengths),
        "mean_sentence_words": round(mean_sent, 1),
        "p90_sentence_words": p90_sent,
        "pct_over_35_words": round(over_35_pct, 1),
        "digits_per_100_words": round(100.0 * digit_tokens / max(1, word_total), 1),
        "error_hits": error_hits,
        "advisory_hits": len(hits) - error_hits,
        "total_hits": len(hits),
        "openers": openers,
    }
    return hits, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="Markdown or text file to check")
    parser.add_argument("--mode", choices=["manuscript", "chat"], default="manuscript")
    parser.add_argument("--report", action="store_true", help="Print readability summary and paragraph openers")
    parser.add_argument("--baseline", type=Path, help="Ratchet JSON baseline file; fail only if total hits rise")
    parser.add_argument("--write-baseline", type=Path, help="Write current hit counts as a ratchet baseline JSON")
    args = parser.parse_args()

    text = args.file.read_text(encoding="utf-8")
    hits, summary = lint_text(text, mode=args.mode)

    by_rule = {}
    for _, _, rule, _ in hits:
        by_rule[rule] = by_rule.get(rule, 0) + 1

    for line_no, level, rule, msg in hits[:120]:
        print(f"{args.file}:{line_no}: [{level}:{rule}] {msg}")
    if len(hits) > 120:
        print(f"... {len(hits) - 120} more hits omitted")

    if args.report:
        print("\n--- Readability Summary ---")
        print(
            f"words={summary['words']} sentences={summary['sentences']} "
            f"mean={summary['mean_sentence_words']}w p90={summary['p90_sentence_words']}w "
            f">35w={summary['pct_over_35_words']}% digits/100w={summary['digits_per_100_words']} "
            f"errors={summary['error_hits']} advisory={summary['advisory_hits']}"
        )
        if by_rule:
            print("by_rule:", ", ".join(f"{k}={v}" for k, v in sorted(by_rule.items(), key=lambda kv: -kv[1])))
        print("\nParagraph opening sentences (flow check):")
        for line_no, opener in summary["openers"][:40]:
            print(f"  L{line_no}: {opener}")

    if args.write_baseline:
        payload = {
            "file": str(args.file),
            "error_hits": summary["error_hits"],
            "total_hits": summary["total_hits"],
            "by_rule": by_rule,
        }
        args.write_baseline.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"Wrote baseline to {args.write_baseline} (errors={summary['error_hits']}, total={summary['total_hits']})")
        if not args.baseline:
            return 0

    if args.baseline:
        base = json.loads(args.baseline.read_text(encoding="utf-8"))
        prev = int(base.get("total_hits", 0))
        if len(hits) > prev:
            print(f"RATCHET FAILED: {len(hits)} hits > baseline {prev}", file=sys.stderr)
            return 1
        print(f"RATCHET OK: {len(hits)} hits <= baseline {prev}")
        return 0

    return 1 if summary["error_hits"] else 0


if __name__ == "__main__":
    sys.exit(main())
