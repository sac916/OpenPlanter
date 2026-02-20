"""Evidence tracking for investigation workflows."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal


@dataclass
class Evidence:
    """Single evidence entry for investigation tracking."""
    
    entity: str  # Main entity being documented
    relationship: str  # Type of relationship or finding
    target: str | None  # Related entity (if applicable)
    source: str  # Where this evidence came from
    confidence: Literal["low", "medium", "high"]  # Confidence level
    timestamp: str  # When this was logged
    notes: str | None = None  # Optional additional context
    
    def to_json(self) -> str:
        """Serialize to JSON line for evidence.jsonl"""
        data = asdict(self)
        return json.dumps(data, separators=(',', ':'))


class EvidenceTracker:
    """Manages evidence.jsonl file for investigation tracking."""
    
    def __init__(self, workspace_root: Path):
        self.workspace_root = workspace_root
        self.evidence_file = workspace_root / "evidence.jsonl"
    
    def _timestamp(self) -> str:
        """Generate ISO 8601 timestamp with timezone."""
        return datetime.now(timezone.utc).isoformat()
    
    def log_evidence(
        self,
        entity: str,
        relationship: str,
        source: str,
        confidence: Literal["low", "medium", "high"] = "medium",
        target: str | None = None,
        notes: str | None = None,
    ) -> None:
        """
        Log a piece of evidence to evidence.jsonl
        
        Args:
            entity: Main entity being documented (e.g., "Brock Pierce")
            relationship: Type of relationship/finding (e.g., "co-founder")
            source: Source of evidence (e.g., "jmail.world email 2014-03-15")
            confidence: Confidence level (low/medium/high)
            target: Related entity if applicable (e.g., "Tether")
            notes: Optional additional context
        """
        evidence = Evidence(
            entity=entity,
            relationship=relationship,
            target=target,
            source=source,
            confidence=confidence,
            timestamp=self._timestamp(),
            notes=notes,
        )
        
        try:
            with open(self.evidence_file, 'a', encoding='utf-8') as f:
                f.write(evidence.to_json() + '\n')
        except Exception as e:
            print(f"Warning: Failed to write evidence: {e}")
    
    def get_evidence_count(self) -> int:
        """Count total evidence entries."""
        if not self.evidence_file.exists():
            return 0
        
        try:
            with open(self.evidence_file, 'r', encoding='utf-8') as f:
                return sum(1 for _ in f)
        except Exception:
            return 0
    
    def get_entities(self) -> set[str]:
        """Get unique entities mentioned in evidence."""
        if not self.evidence_file.exists():
            return set()
        
        entities = set()
        try:
            with open(self.evidence_file, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        entry = json.loads(line)
                        entities.add(entry.get("entity", ""))
                        if target := entry.get("target"):
                            entities.add(target)
                    except json.JSONDecodeError:
                        continue
        except Exception:
            pass
        
        return {e for e in entities if e}  # Remove empty strings
    
    def get_evidence_by_entity(self, entity: str) -> list[dict]:
        """Get all evidence entries mentioning an entity."""
        if not self.evidence_file.exists():
            return []
        
        results = []
        try:
            with open(self.evidence_file, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        entry = json.loads(line)
                        if entry.get("entity") == entity or entry.get("target") == entity:
                            results.append(entry)
                    except json.JSONDecodeError:
                        continue
        except Exception:
            pass
        
        return results
