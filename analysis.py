# analysis.py
import re
from dataclasses import dataclass

SKILLS = {"ruby", "rails", "python", "docker", "postgresql"}

@dataclass(frozen=True)
class Result:
    matched: set[str]
    missing: set[str]

    @property
    def score(self) -> int:
        total = len(self.matched) + len(self.missing)
        return round(100 * len(self.matched) / total) if total else 0

def find_skills(text: str) -> set[str]:
    return SKILLS & set(re.findall(r"[a-z]+", text.lower()))

def analyse(cv: str, job: str) -> Result:
    have, need = find_skills(cv), find_skills(job)
    return Result(matched=have & need, missing=need - have)