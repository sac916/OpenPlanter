"""Session summary generation for investigation workflows."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from .audit import AuditLogger
from .evidence import EvidenceTracker


class SessionSummarizer:
    """Generate session summaries at the end of investigations."""
    
    def __init__(self, workspace_root: Path):
        self.workspace_root = workspace_root
        self.findings_dir = workspace_root / "findings"
        self.audit_logger = AuditLogger(workspace_root)
        self.evidence_tracker = EvidenceTracker(workspace_root)
    
    def _ensure_findings_dir(self) -> None:
        """Create findings directory if it doesn't exist."""
        self.findings_dir.mkdir(exist_ok=True)
    
    def generate_summary(self, task_description: str | None = None) -> str:
        """
        Generate a session summary markdown file.
        
        Returns the path to the generated summary file.
        """
        self._ensure_findings_dir()
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d-%H%M")
        summary_file = self.findings_dir / f"session-{timestamp}-summary.md"
        
        # Gather data
        audit_stats = self.audit_logger.get_session_stats()
        entities = self.evidence_tracker.get_entities()
        evidence_count = self.evidence_tracker.get_evidence_count()
        
        # Find files created in findings/
        findings_files = []
        if self.findings_dir.exists():
            findings_files = [
                f.name for f in self.findings_dir.iterdir()
                if f.is_file() and f.name != summary_file.name
            ]
        
        # Generate summary markdown
        content = self._build_summary_content(
            task_description=task_description,
            audit_stats=audit_stats,
            entities=entities,
            evidence_count=evidence_count,
            findings_files=findings_files,
        )
        
        # Write summary
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return str(summary_file.relative_to(self.workspace_root))
    
    def _build_summary_content(
        self,
        task_description: str | None,
        audit_stats: dict[str, Any],
        entities: set[str],
        evidence_count: int,
        findings_files: list[str],
    ) -> str:
        """Build the markdown content for the summary."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        lines = [
            f"# Investigation Session Summary",
            f"",
            f"**Date:** {timestamp}",
        ]
        
        if task_description:
            lines.extend([
                f"**Task:** {task_description}",
                f"",
            ])
        
        lines.extend([
            f"---",
            f"",
            f"## Session Activity",
            f"",
        ])
        
        # Audit statistics
        if audit_stats:
            lines.extend([
                f"**Commands Executed:** {audit_stats.get('shell_commands', 0)}",
                f"**Files Read:** {audit_stats.get('files_read', 0)}",
                f"**Files Written:** {audit_stats.get('files_written', 0)}",
                f"**Web Requests:** {audit_stats.get('web_requests', 0)}",
                f"**Sub-agents Spawned:** {audit_stats.get('agents_spawned', 0)}",
                f"",
            ])
            
            if audit_stats.get('secrets_detected', 0) > 0:
                lines.extend([
                    f"⚠️ **Secrets Detected & Blocked:** {audit_stats['secrets_detected']}",
                    f"",
                ])
        
        # Evidence tracking
        lines.extend([
            f"## Evidence Collected",
            f"",
            f"**Total Evidence Entries:** {evidence_count}",
            f"**Unique Entities Identified:** {len(entities)}",
            f"",
        ])
        
        if entities:
            lines.append(f"**Entities:**")
            for entity in sorted(entities)[:20]:  # Show max 20
                lines.append(f"- {entity}")
            if len(entities) > 20:
                lines.append(f"- ... and {len(entities) - 20} more")
            lines.append(f"")
        
        # Files created
        if findings_files:
            lines.extend([
                f"## Files Created",
                f"",
            ])
            for filename in sorted(findings_files)[:20]:
                lines.append(f"- `findings/{filename}`")
            if len(findings_files) > 20:
                lines.append(f"- ... and {len(findings_files) - 20} more")
            lines.append(f"")
        
        # Relationships mapped
        if evidence_count > 0:
            lines.extend([
                f"## Relationships Mapped",
                f"",
                f"See `evidence.jsonl` for detailed relationship graph.",
                f"",
                f"**High-confidence findings:** {self._count_high_confidence_evidence()}",
                f"**Medium-confidence findings:** {self._count_medium_confidence_evidence()}",
                f"**Low-confidence findings:** {self._count_low_confidence_evidence()}",
                f"",
            ])
        
        # Next steps suggestions
        lines.extend([
            f"## Suggested Next Steps",
            f"",
            f"1. Review evidence entries in `evidence.jsonl`",
            f"2. Cross-reference entities in `entities/deduplicated.json` (if generated)",
            f"3. Build timeline from dated evidence",
            f"4. Export network graph for visualization",
            f"5. Verify sources and strengthen low-confidence findings",
            f"",
        ])
        
        # Footer
        lines.extend([
            f"---",
            f"",
            f"*Generated by OpenPlanter Session Summarizer*",
        ])
        
        return "\n".join(lines)
    
    def _count_high_confidence_evidence(self) -> int:
        """Count high-confidence evidence entries."""
        return self._count_evidence_by_confidence("high")
    
    def _count_medium_confidence_evidence(self) -> int:
        """Count medium-confidence evidence entries."""
        return self._count_evidence_by_confidence("medium")
    
    def _count_low_confidence_evidence(self) -> int:
        """Count low-confidence evidence entries."""
        return self._count_evidence_by_confidence("low")
    
    def _count_evidence_by_confidence(self, confidence: str) -> int:
        """Count evidence entries by confidence level."""
        evidence_file = self.workspace_root / "evidence.jsonl"
        if not evidence_file.exists():
            return 0
        
        count = 0
        try:
            import json
            with open(evidence_file, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        entry = json.loads(line)
                        if entry.get("confidence") == confidence:
                            count += 1
                    except json.JSONDecodeError:
                        continue
        except Exception:
            pass
        
        return count
