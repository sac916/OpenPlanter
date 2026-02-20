"""Audit logging for OpenPlanter investigation agent."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal


@dataclass
class AuditEvent:
    """Single audit log entry."""
    
    timestamp: str
    action: Literal[
        "shell_exec",
        "file_read",
        "file_write",
        "file_edit",
        "web_request",
        "agent_spawn",
        "secrets_detected",
        "network_warning"
    ]
    
    # Common fields
    details: dict[str, Any] = field(default_factory=dict)
    
    # Action-specific fields
    command: str | None = None
    file_path: str | None = None
    url: str | None = None
    exit_code: int | None = None
    output_size: int | None = None
    task_description: str | None = None
    depth: int | None = None
    outcome: str | None = None
    warning_type: str | None = None
    
    def to_json(self) -> str:
        """Serialize to JSON line for audit log."""
        data = asdict(self)
        # Remove None values for cleaner logs
        data = {k: v for k, v in data.items() if v is not None}
        return json.dumps(data, separators=(',', ':'))


class AuditLogger:
    """Manages audit logging to .openplanter/audit.log"""
    
    def __init__(self, workspace_root: Path):
        self.workspace_root = workspace_root
        self.audit_dir = workspace_root / ".openplanter"
        self.audit_file = self.audit_dir / "audit.log"
        self._ensure_audit_dir()
    
    def _ensure_audit_dir(self) -> None:
        """Create .openplanter directory if it doesn't exist."""
        self.audit_dir.mkdir(exist_ok=True)
    
    def _timestamp(self) -> str:
        """Generate ISO 8601 timestamp with timezone."""
        return datetime.now(timezone.utc).isoformat()
    
    def log(self, event: AuditEvent) -> None:
        """Write audit event to log file."""
        try:
            with open(self.audit_file, 'a', encoding='utf-8') as f:
                f.write(event.to_json() + '\n')
        except Exception as e:
            # Don't fail the operation if audit logging fails
            print(f"Warning: Failed to write audit log: {e}")
    
    def log_shell_exec(
        self,
        command: str,
        exit_code: int,
        output_size: int,
        details: dict[str, Any] | None = None
    ) -> None:
        """Log shell command execution."""
        event = AuditEvent(
            timestamp=self._timestamp(),
            action="shell_exec",
            command=command,
            exit_code=exit_code,
            output_size=output_size,
            details=details or {}
        )
        self.log(event)
    
    def log_file_read(self, file_path: str, size: int) -> None:
        """Log file read operation."""
        event = AuditEvent(
            timestamp=self._timestamp(),
            action="file_read",
            file_path=file_path,
            details={"size_bytes": size}
        )
        self.log(event)
    
    def log_file_write(self, file_path: str, size: int, created: bool = False) -> None:
        """Log file write operation."""
        event = AuditEvent(
            timestamp=self._timestamp(),
            action="file_write",
            file_path=file_path,
            details={"size_bytes": size, "created": created}
        )
        self.log(event)
    
    def log_file_edit(self, file_path: str, operation: str) -> None:
        """Log file edit/patch operation."""
        event = AuditEvent(
            timestamp=self._timestamp(),
            action="file_edit",
            file_path=file_path,
            details={"operation": operation}
        )
        self.log(event)
    
    def log_web_request(self, url: str, response_code: int | None = None) -> None:
        """Log web/HTTP request."""
        event = AuditEvent(
            timestamp=self._timestamp(),
            action="web_request",
            url=url,
            details={"response_code": response_code} if response_code else {}
        )
        self.log(event)
    
    def log_agent_spawn(
        self,
        task_description: str,
        depth: int,
        outcome: str | None = None
    ) -> None:
        """Log sub-agent spawn."""
        event = AuditEvent(
            timestamp=self._timestamp(),
            action="agent_spawn",
            task_description=task_description,
            depth=depth,
            outcome=outcome
        )
        self.log(event)
    
    def log_secrets_detected(self, command: str, patterns: list[str]) -> None:
        """Log when secrets are detected in a command."""
        event = AuditEvent(
            timestamp=self._timestamp(),
            action="secrets_detected",
            command=command[:100] + "..." if len(command) > 100 else command,
            details={"patterns": patterns, "blocked": True}
        )
        self.log(event)
    
    def log_network_warning(
        self,
        warning_type: str,
        command: str,
        details: dict[str, Any] | None = None
    ) -> None:
        """Log network activity warning."""
        event = AuditEvent(
            timestamp=self._timestamp(),
            action="network_warning",
            warning_type=warning_type,
            command=command[:100] + "..." if len(command) > 100 else command,
            details=details or {}
        )
        self.log(event)
    
    def get_session_stats(self) -> dict[str, Any]:
        """
        Read audit log and generate session statistics.
        Returns dict with counts of different actions.
        """
        if not self.audit_file.exists():
            return {}
        
        stats = {
            "total_events": 0,
            "shell_commands": 0,
            "files_read": 0,
            "files_written": 0,
            "web_requests": 0,
            "agents_spawned": 0,
            "secrets_detected": 0,
            "network_warnings": 0,
        }
        
        try:
            with open(self.audit_file, 'r', encoding='utf-8') as f:
                for line in f:
                    stats["total_events"] += 1
                    try:
                        event = json.loads(line)
                        action = event.get("action")
                        if action == "shell_exec":
                            stats["shell_commands"] += 1
                        elif action == "file_read":
                            stats["files_read"] += 1
                        elif action == "file_write":
                            stats["files_written"] += 1
                        elif action == "web_request":
                            stats["web_requests"] += 1
                        elif action == "agent_spawn":
                            stats["agents_spawned"] += 1
                        elif action == "secrets_detected":
                            stats["secrets_detected"] += 1
                        elif action == "network_warning":
                            stats["network_warnings"] += 1
                    except json.JSONDecodeError:
                        continue
        except Exception as e:
            print(f"Warning: Failed to read audit log for stats: {e}")
        
        return stats
