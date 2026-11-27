import re
from collections import Counter
from .base import BaseService, register

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "is", "are", "was", "were", "to",
    "of", "in", "on", "for", "with", "as", "at", "by", "it", "this", "that",
    "from", "be", "has", "have", "had", "i", "you", "we", "they", "he", "she",
}


@register
class Summarizer(BaseService):
    name = "summarize"

    def run(self, text, num_sentences=3, **_):
        sentences = re.split(r"(?<=[.!?])\s+", text.strip())
        if len(sentences) <= num_sentences:
            return text.strip()

        words = re.findall(r"[a-z']+", text.lower())
        freq = Counter(w for w in words if w not in STOPWORDS)

        scored = []
        for i, s in enumerate(sentences):
            tokens = re.findall(r"[a-z']+", s.lower())
            score = sum(freq[t] for t in tokens) / (len(tokens) or 1)
            scored.append((score, i))

        best = sorted(sorted(scored, reverse=True)[:num_sentences], key=lambda x: x[1])
        return " ".join(sentences[i] for _, i in best)