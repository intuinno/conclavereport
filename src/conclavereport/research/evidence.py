from __future__ import annotations

from conclavereport.models.report import EvidenceItem, EvidenceQuality, SearchHit


def hits_to_evidence(claim: str, hits: list[SearchHit]) -> list[EvidenceItem]:
    evidence: list[EvidenceItem] = []
    for hit in hits:
        quality = EvidenceQuality.MEDIUM
        if hit.url.startswith("https://"):
            quality = EvidenceQuality.HIGH
        if "example.com" in hit.url:
            quality = EvidenceQuality.LOW
        evidence.append(
            EvidenceItem(
                claim=claim,
                source_url=hit.url,
                source_title=hit.title,
                support=hit.snippet,
                quality=quality,
            )
        )
    return evidence
