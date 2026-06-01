from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import List


TOKEN_RE = re.compile(r"[a-zA-Z0-9_]+")


@dataclass
class RagHit:
    path: str
    title: str
    score: float
    snippet: str

    def to_dict(self):
        return {"path": self.path, "title": self.title, "score": self.score, "snippet": self.snippet}


def _tokens(text: str) -> List[str]:
    return [token.lower() for token in TOKEN_RE.findall(text)]


def load_documents(root: str | Path | None = None) -> List[tuple[str, str]]:
    if root is None:
        root = Path(__file__).parent / "knowledge"
    root_path = Path(root)
    documents: List[tuple[str, str]] = []
    for path in sorted(root_path.glob("*.md")):
        documents.append((str(path), path.read_text(encoding="utf-8")))
    return documents


def search(query: str, limit: int = 3, root: str | Path | None = None) -> List[RagHit]:
    query_tokens = set(_tokens(query))
    hits: List[RagHit] = []
    for path, text in load_documents(root):
        doc_tokens = _tokens(text)
        if not doc_tokens:
            continue
        doc_set = set(doc_tokens)
        overlap = query_tokens & doc_set
        phrase_bonus = 1.0 if query.lower() in text.lower() else 0.0
        score = len(overlap) / max(1, len(query_tokens)) + phrase_bonus
        if score <= 0:
            continue
        title = Path(path).stem.replace("_", " ").title()
        snippet = _best_snippet(text, query_tokens)
        hits.append(RagHit(path=path, title=title, score=round(score, 3), snippet=snippet))
    hits.sort(key=lambda hit: hit.score, reverse=True)
    return hits[:limit]


def _best_snippet(text: str, query_tokens: set[str]) -> str:
    paragraphs = [para.strip() for para in text.split("\n\n") if para.strip()]
    if not paragraphs:
        return text[:260]
    ranked = []
    for para in paragraphs:
        tokens = set(_tokens(para))
        ranked.append((len(tokens & query_tokens), para))
    ranked.sort(key=lambda item: item[0], reverse=True)
    snippet = ranked[0][1]
    snippet = re.sub(r"\s+", " ", snippet)
    return snippet[:420]
