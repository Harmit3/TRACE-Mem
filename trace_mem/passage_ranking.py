"""Shared lexical and semantic ranking for authorized fact collections."""
from collections import Counter
from math import log
import re
from trace_mem.semantic import _cosine, _unit_embeddings


def bm25(query, facts):
    keys = Counter(re.findall(r"\w+", query.casefold()))
    counts = [Counter(re.findall(r"\w+", f.value.casefold())) for f in facts]
    sizes = [sum(row.values()) for row in counts]
    avg = sum(sizes) / max(1, len(sizes)) or 1
    idf = {key: log(1 + (len(counts) - n + 0.5) / (n + 0.5))
           for key in keys for n in [sum(key in row for row in counts)]}
    def score(index):
        row, size = counts[index], sizes[index]
        return sum(idf[k] * row[k] * 2.2 / (row[k] + 1.2 * (0.25 + 0.75 * size / avg))
                   for k in keys if row[k])
    return [facts[i] for i in sorted(range(len(facts)), key=lambda i: (-score(i), i))]


def semantic(query, facts, embed):
    if not facts:
        return []
    q, *vectors = _unit_embeddings(embed, (query, *(f.value for f in facts)))
    return [facts[i] for i in sorted(range(len(facts)), key=lambda i: (-_cosine(q, vectors[i]), i))]
