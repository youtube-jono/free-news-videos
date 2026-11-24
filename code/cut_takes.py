"""Pick the words to keep from a raw talking-head take.

Pure logic, no audio. Input: words [{"text", "start", "end"}] in time order.
Output: one decision per word: None to keep it, or a reason it goes.

The rules, in order:
  1. Stutter: a word or word pair said twice in a row keeps the second.
  2. False start: a phrase restarted within a few seconds keeps the restart.
  3. Retake: a run of 3+ words said again later (within RETAKE_WINDOW_S) keeps
     the LAST time it was said. A sentence that is mostly retake goes whole.
  4. Fumble: a sentence with a filler (oh, um, uh) and any repeat goes whole.
  5. Edges: a few stray words after a long pause at the very start or end are
     the take before or after this one starting, and go.
"""
import re

RETAKE_WINDOW_S = 60.0     # how far ahead a later take of the same words can be
RETAKE_MIN_WORDS = 3       # shortest run that counts as the same words said again
FALSE_START_WORDS = 10     # a restart within this many words is a false start
FALSE_START_S = 6.0
SENTENCE_GAP_S = 0.45      # a pause this long ends a sentence even without a full stop
DROP_SHARE = 0.5           # a sentence this much retake goes whole
EDGE_FRAGMENT_WORDS = 8
ORPHAN_WORDS = 5
CUTOFF_WORDS = 25        # an attempt this short that ends mid-word was abandoned
EDGE_GAP_S = 1.0

FILLERS = {"um", "uh", "oh", "er", "ah", "hmm", "uhm", "erm"}
STOP = set("""a an the and or but so to of in on at for with by from as is are was
were be been it its it's this that these those i i'm i'll you you're your we our they
he she them his her my me can could will would just now then there here what which
who how where when why like also have has had do does did not no yes if into up out about over get
got one all very really""".split())


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower().replace("’", "'"))


def ends_sentence(text: str) -> bool:
    return text.rstrip().endswith((".", "?", "!"))


def has_content(tokens: list) -> bool:
    return any(t and t not in STOP for t in tokens)


def sentences(words: list) -> list:
    """[(first, last_exclusive), ...] split at full stops and real pauses."""
    out, start = [], 0
    for i, w in enumerate(words):
        last = i == len(words) - 1
        gap = 0.0 if last else words[i + 1]["start"] - w["end"]
        if last or ends_sentence(w["text"]) or gap > SENTENCE_GAP_S:
            out.append((start, i + 1))
            start = i + 1
    return out


def _same(a: str, b: str) -> bool:
    """'replace' and 'replaces' (or a cut-off 'repla-') are the same word here."""
    return a == b or (min(len(a), len(b)) >= 4 and (a.startswith(b) or b.startswith(a)))


def _distinct(run: list) -> bool:
    """Enough to be the same line said again, not a shared pattern like
    'tier, we have a' that every item in a list repeats."""
    content = sum(1 for t in run if t and t not in STOP)
    return content >= 2 or (content >= 1 and len(run) >= 5)


def mark_stutters(tok: list, words: list, why: list) -> None:
    for j in range(1, len(tok)):
        close = words[j]["start"] - words[j - 1]["end"] < 1.0
        if close and tok[j] and tok[j] == tok[j - 1]:
            why[j - 1] = why[j - 1] or "stutter"
        if j >= 2 and close and tok[j - 2:j] == tok[j:j + 2] and has_content(tok[j:j + 2]):
            for k in (j - 2, j - 1):
                why[k] = why[k] or "stutter"


def mark_false_starts(tok: list, words: list, why: list) -> None:
    """'at A tier we have a pit, at A tier this is...' keeps the second."""
    for j in range(2, len(tok)):
        for i in range(j - 2, max(-1, j - FALSE_START_WORDS - 1), -1):
            if words[j]["start"] - words[i]["start"] > FALSE_START_S:
                break
            two = (tok[i] == tok[j] and j + 1 < len(tok) and _same(tok[i + 1], tok[j + 1])
                   and has_content(tok[j:j + 2]))
            three = tok[i:i + 3] == tok[j:j + 3] and has_content(tok[j:j + 3])
            if two or three:
                while i > 0 and j - 1 > i and tok[i - 1] and tok[i - 1] == tok[j - 1]:
                    i, j = i - 1, j - 1  # 'at A tier' matched from 'A tier'
                for k in range(i, j):
                    why[k] = why[k] or "false start"
                break


def mark_retakes(tok: list, words: list, why: list, later: dict) -> None:
    """Every run of words said again later is an earlier take: mark it."""
    n = len(tok)
    for i in range(n):
        if not tok[i]:
            continue
        best, best_j = 0, None
        for j in range(i + 1, n):
            if words[j]["start"] - words[i]["start"] > RETAKE_WINDOW_S:
                break
            k = 0
            while j + k < n and i + k < j and tok[i + k] == tok[j + k] and tok[i + k]:
                k += 1
            if k > best:
                best, best_j = k, j
        if best >= RETAKE_MIN_WORDS and _distinct(tok[i:i + best]):
            for k in range(i, i + best):
                if not why[k]:
                    why[k] = "retake"
                    later[k] = best_j + (k - i)


def attempts(words: list, why: list) -> list:
    """Sentences, also split where an earlier take gives way to 4+ fresh words:
    a run-on 'at A tier we have a pi- at A tier this is where...' is two tries."""
    out = []
    for a, b in sentences(words):
        start = a
        for k in range(a + 1, b):
            fresh = all(not why[x] for x in range(k, min(b, k + 4))) and b - k >= 4
            if why[k - 1] and fresh:
                out.append((start, k))
                start = k
        out.append((start, b))
    return out


def decide_sentences(words: list, tok: list, why: list, later: dict, units: list) -> list:
    """Whole-attempt calls, then head/tail cleanup inside the attempts kept."""
    out = list(why)
    for a, b in units:
        marked = sum(1 for k in range(a, b) if why[k])
        filler = any(tok[k] in FILLERS for k in range(a, b))
        if marked / (b - a) >= DROP_SHARE or (filler and marked):
            kind = "fumble" if filler and marked / (b - a) < DROP_SHARE else None
            for k in range(a, b):
                out[k] = out[k] or kind or _sentence_reason(why[a:b])
            continue
        head, tail = _stale_head(words, why, a, b), _stale_tail(words, why, a, b)
        for k in range(a, b):
            if k < head or k >= tail:
                out[k] = out[k] or "retake"
            else:  # interior repeats are natural speech: they stay
                out[k] = None
                later.pop(k, None)
    return out


def _stale_tail(words: list, why: list, a: int, b: int) -> int:
    """Index where a mostly-earlier-take ending starts, snapped back to the
    nearest comma ('starry night, and also, you can create an X-wing...')."""
    for m in range(a + 1, b):
        if why[m] and sum(1 for k in range(m, b) if why[k]) / (b - m) >= DROP_SHARE:
            return _clause_start(words, a, m)
    return b


def _stale_head(words: list, why: list, a: int, b: int) -> int:
    for m in range(b - 1, a, -1):
        if why[m - 1] and sum(1 for k in range(a, m) if why[k]) / (m - a) >= DROP_SHARE:
            return _clause_end(words, m, b)
    return a


def _clause_start(words: list, a: int, m: int) -> int:
    """Walk back to just after a comma, through clauses of 2 words or less."""
    k = m
    while k > a and m - k <= 4 and not words[k - 1]["text"].endswith(","):
        k -= 1
    if k == a or not words[k - 1]["text"].endswith(","):
        return m
    while k > a:
        j = k - 1
        while j > a and not words[j - 1]["text"].endswith(","):
            j -= 1
        if k - j > 2 or j == a:
            break
        k = j
    return k


def _clause_end(words: list, m: int, b: int) -> int:
    k = m
    while k < b and k - m <= 4:
        if words[k - 1]["text"].endswith(","):
            return k
        k += 1
    return m


def _sentence_reason(reasons: list) -> str:
    found = [r for r in reasons if r]
    return max(set(found), key=found.count) if found else "retake"


def drop_orphans(words: list, out: list, units: list) -> list:
    """Kept scraps stranded between dropped attempts ('You can take-', 'And
    lastly,'), or any attempt cut off mid-word, are leftovers of a redone take."""
    for a, b in units:
        last = words[b - 1]["text"].rstrip()
        if b - a <= CUTOFF_WORDS and last.endswith(("-", "...")) and any(
                out[k] is None for k in range(a, b)):
            for k in range(a, b):
                out[k] = out[k] or "false start"
    n = 0
    while n < len(units):
        if any(out[k] for k in range(*units[n])):
            n += 1
            continue
        m = n  # a run of fully kept attempts units[n:m]
        while m < len(units) and not any(out[k] for k in range(*units[m])):
            m += 1
        size = units[m - 1][1] - units[n][0] if m > n else 0
        dropped = lambda u: all(out[k] for k in range(*u))
        if 0 < size <= ORPHAN_WORDS and n > 0 and m < len(units) \
                and dropped(units[n - 1]) and dropped(units[m]):
            for k in range(units[n][0], units[m - 1][1]):
                out[k] = "false start"
        n = max(m, n + 1)
    return out


def trim_interjections(words: list, out: list) -> list:
    """A one- or two-word sentence at the very start or end ('Whew.') goes,
    unless it finishes the sentence before it ('...to get started | for free.')."""
    sents = [(a, b) for a, b in sentences(words) if any(out[k] is None for k in range(a, b))]
    for order, reason in ((sents, "start trim"), (sents[::-1], "end trim")):
        for n, (a, b) in enumerate(order[:-1]):
            if sum(1 for k in range(a, b) if out[k] is None) > 2:
                break
            nxt = order[n + 1]
            prev_text = words[nxt[1] - 1]["text"] if reason == "end trim" else words[b - 1]["text"]
            if not ends_sentence(prev_text):
                break
            for k in range(a, b):
                out[k] = out[k] or reason
    return out


def trim_edges(words: list, out: list) -> list:
    """Short bursts split off by a long pause at the very start or end are the
    take before or after this one: they go, until a full-length stretch."""
    kept = [i for i, r in enumerate(out) if r is None]
    clusters = []
    for i in kept:
        if clusters and words[i]["start"] - words[clusters[-1][-1]]["end"] < EDGE_GAP_S:
            clusters[-1].append(i)
        else:
            clusters.append([i])
    for order, reason in ((clusters, "start trim"), (clusters[::-1], "end trim")):
        for c in order[:-1]:
            if len(c) > EDGE_FRAGMENT_WORDS or all(out[k] for k in c):
                break
            for k in c:
                out[k] = reason
    return out


def choose(words: list) -> tuple:
    """Returns (reasons, later): reasons[i] is None to keep word i; later[i] is
    the index of the later take that replaced a retake word."""
    tok = [norm(w["text"]) for w in words]
    why = [None] * len(words)
    later = {}
    mark_stutters(tok, words, why)
    mark_false_starts(tok, words, why)
    mark_retakes(tok, words, why, later)
    units = attempts(words, why)
    out = decide_sentences(words, tok, why, later, units)
    out = drop_orphans(words, out, units)
    out = trim_edges(words, out)
    out = trim_interjections(words, out)
    return out, later
