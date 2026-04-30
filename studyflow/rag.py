from __future__ import annotations

import math
import re
from collections import Counter

from .utils import chunk_text


_TOKEN_PATTERN = re.compile(r"[\u4e00-\u9fff]|[A-Za-z0-9_]+")


def tokenize(text: str) -> list[str]:
    return [t.lower() for t in _TOKEN_PATTERN.findall(text)]


class SimpleRAGIndex:
    def __init__(self, text: str, chunk_size: int = 1200, overlap: int = 160) -> None:
        self.chunks = chunk_text(text, chunk_size=chunk_size, overlap=overlap)
        self.chunk_tokens = [Counter(tokenize(chunk)) for chunk in self.chunks]
        self.idf = self._build_idf()

    def _build_idf(self) -> dict[str, float]:
        df: Counter[str] = Counter()
        for tokens in self.chunk_tokens:
            for token in tokens.keys():
                df[token] += 1
        total = max(1, len(self.chunk_tokens))
        return {token: math.log((1 + total) / (1 + freq)) + 1 for token, freq in df.items()}

    def _score(self, query_tokens: Counter[str], chunk_tokens: Counter[str]) -> float:
        score = 0.0
        for token, q_count in query_tokens.items():
            if token in chunk_tokens:
                score += q_count * chunk_tokens[token] * self.idf.get(token, 1.0)
        norm = math.sqrt(sum(v * v for v in chunk_tokens.values())) or 1.0
        return score / norm

    def search(self, query: str, top_k: int = 5) -> list[str]:
        if not self.chunks:
            return []
        q_tokens = Counter(tokenize(query))
        scored = [(self._score(q_tokens, tokens), idx) for idx, tokens in enumerate(self.chunk_tokens)]
        scored.sort(reverse=True)
        results = []
        for score, idx in scored[:top_k]:
            if score <= 0 and results:
                continue
            results.append(self.chunks[idx])
        return results
