"""One bilingual display scale for recorded attribution grades, independent of query strategy."""

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from core.agent import AgentRun


class Grade(NamedTuple):
    zh: str
    en: str
    tone: str
    terminal: str
    chart: str

    def label(self, language: str) -> str:
        return self.en if language == "en" else self.zh


GRADES = {
    "precision": Grade("高", "High", "high", "#87cbb8", "#51dfc5"),
    "balanced": Grade("中", "Medium", "mid", "#8fc6d4", "#83d1f0"),
    "hypothesis": Grade("待验证", "Unverified", "watch", "#d8b77a", "#f8c572"),
    "recall": Grade("候选", "Candidate", "low", "#a4b3c5", "#b2c3da"),
}
UNGRADED = Grade("未分级", "Ungraded", "neutral", "default", "#c4cbd0")


def grade_counts(run: "AgentRun") -> dict[str, int]:
    """Prefer the recorded run totals. Older reports sometimes only store row grades."""
    counts = run.evidence_counts or Counter(run.asset_confidence[:len(run.assets)])
    return {key: counts[key] for key in GRADES if counts.get(key, 0) > 0}
