"""Place each cut in the quiet between two words, and move it if it fails.

Whisper's word times can be half a second off, enough to clip a word or keep
the start of a retake. So every edge gets a list of candidate cut points (each
real silence, then each short dip in loudness, near the word) and starts on the
one closest to whisper's guess. After the render is re-transcribed, an edge
that clipped a word moves one candidate outward, and an edge that let in a
leftover word moves one candidate inward, then the cut is rendered again.
"""
REACH_S = 2.5        # how far from whisper's word edge a candidate may sit
DIP_PENALTY_S = 0.25  # a real silence beats a dip this much closer


class Edge:
    def __init__(self, kind: str, cands: list, pos: int):
        self.kind, self.cands, self.pos = kind, cands, pos
        self.way, self.locked = 0, False

    @property
    def time(self) -> float:
        return self.cands[self.pos]

    def move(self, later: bool) -> bool:
        """One candidate later or earlier. Asked to go back the way it came,
        it steps back once and stays there (the check is flip-flopping)."""
        step = 1 if later else -1
        if self.locked:
            return False
        if self.way and step != self.way:
            self.pos -= self.way
            self.locked = True
            return True
        nxt = self.pos + step
        if 0 <= nxt < len(self.cands):
            self.pos, self.way = nxt, step
            return True
        return False


def _edge(kind, gaps, dips, word_t, lo, hi, air, fallback) -> Edge:
    side = 1 if kind == "start" else 0
    found = {}
    for pool, penalty in ((gaps, 0.0), (dips, DIP_PENALTY_S)):
        for g in pool:
            near = g[side]
            if abs(near - word_t) > REACH_S or near < lo or near > hi:
                continue
            t = max(g[0], g[1] - air / 2) if kind == "start" else min(g[1], g[0] + air / 2)
            score = abs(near - word_t) + penalty
            key = round(t, 3)
            found[key] = min(found.get(key, 99.0), score)
    if not found:
        return Edge(kind, [fallback], 0)
    cands = sorted(found)
    best = min(range(len(cands)), key=lambda i: found[cands[i]])
    return Edge(kind, cands, best)


def edges_for(words, gaps, dips, keep_runs, air, total) -> list:
    """[(start Edge, end Edge), ...] for each run of kept words."""
    out = []
    for first, last in keep_runs:
        w0, w1 = words[first], words[last]
        lo = words[first - 1]["start"] if first > 0 else 0.0
        hi = words[last + 1]["end"] if last + 1 < len(words) else total
        start = _edge("start", gaps, dips, w0["start"], lo, w1["start"], air,
                      max(0.0, w0["start"] - 0.03))
        end = _edge("end", gaps, dips, w1["end"], w0["end"], hi, air,
                    min(total, w1["end"] + 0.03))
        out.append((start, end))
    return out


def repair(edges: list, problems: list) -> int:
    """problems: [(run index, 'start'|'end', 'clipped'|'leftover')]. Moves each
    named edge one candidate; returns how many moved."""
    moved = 0
    for run, kind, what in sorted(set(problems)):
        start, end = edges[run]
        edge = start if kind == "start" else end
        # clipped: open the range up; leftover: close it in
        later = (kind == "end") == (what == "clipped")
        moved += edge.move(later)
    return moved
