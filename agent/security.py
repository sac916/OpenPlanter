"""Security controls for OpenPlanter investigation agent."""

from __future__ import annotations

import re
from typing import Literal

# Regex patterns for detecting secrets and sensitive data
_API_KEY_PATTERNS = [
    re.compile(r'\b(sk-[a-zA-Z0-9]{20,})\b'),  # OpenAI/Anthropic style
    re.compile(r'\b(key-[a-zA-Z0-9]{20,})\b'),  # Generic key-
    re.compile(r'\b(token-[a-zA-Z0-9]{20,})\b'),  # Generic token-
    re.compile(r'\b(api[_-]?key[_-]?[a-zA-Z0-9]{16,})\b', re.IGNORECASE),
    re.compile(r'\b([a-zA-Z0-9]{32,})\b'),  # Long hex strings (low confidence)
]

_AWS_PATTERNS = [
    re.compile(r'\b(AKIA[0-9A-Z]{16})\b'),  # AWS Access Key ID
    re.compile(r'\b([A-Za-z0-9/+=]{40})\b'),  # AWS Secret (low confidence)
]

_SSH_KEY_PATTERNS = [
    re.compile(r'(~/.ssh/id_[a-z]+)'),  # SSH key paths
    re.compile(r'(/home/[^/]+/.ssh/id_[a-z]+)'),
    re.compile(r'-----BEGIN [A-Z ]+ PRIVATE KEY-----'),  # SSH private key content
]

_EMAIL_EXFIL_PATTERNS = [
    # Email addresses in contexts that suggest exfiltration
    re.compile(r'curl.*--data.*@.*[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'),
    re.compile(r'wget.*--post-file.*[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'),
]

_NETWORK_POST_PATTERNS = [
    re.compile(r'curl\s+.*-[Xd]\s*POST', re.IGNORECASE),
    re.compile(r'wget\s+.*--post-', re.IGNORECASE),
    re.compile(r'curl\s+.*--data', re.IGNORECASE),
]


class SecretDetection:
    """Result of secret scanning."""
    
    def __init__(
        self,
        found: list[str],
        confidence: Literal["low", "medium", "high"],
        pattern_type: str,
    ):
        self.found = found
        self.confidence = confidence
        self.pattern_type = pattern_type


def scan_for_secrets(command: str) -> list[SecretDetection]:
    """
    Scan a shell command for potential secrets and sensitive data.
    
    Returns list of SecretDetection objects with findings.
    High confidence findings should block execution unless --allow-secrets is set.
    """
    detections: list[SecretDetection] = []
    
    # Check for API keys
    for pattern in _API_KEY_PATTERNS[:3]:  # First 3 are high confidence
        matches = pattern.findall(command)
        if matches:
            detections.append(
                SecretDetection(
                    found=matches,
                    confidence="high",
                    pattern_type="api_key"
                )
            )
    
    # Check for AWS credentials
    for pattern in _AWS_PATTERNS[:1]:  # AWS Access Key is high confidence
        matches = pattern.findall(command)
        if matches:
            detections.append(
                SecretDetection(
                    found=matches,
                    confidence="high",
                    pattern_type="aws_credential"
                )
            )
    
    # Check for SSH key paths
    for pattern in _SSH_KEY_PATTERNS:
        matches = pattern.findall(command)
        if matches:
            detections.append(
                SecretDetection(
                    found=matches,
                    confidence="high",
                    pattern_type="ssh_key"
                )
            )
    
    # Check for email exfiltration patterns
    for pattern in _EMAIL_EXFIL_PATTERNS:
        if pattern.search(command):
            detections.append(
                SecretDetection(
                    found=["email_exfiltration_pattern"],
                    confidence="medium",
                    pattern_type="exfiltration"
                )
            )
    
    return detections


def scan_for_network_activity(command: str) -> list[str]:
    """
    Scan command for network activity patterns.
    
    Returns list of detected network operations (for logging/warning).
    """
    activity = []
    
    if 'curl' in command.lower():
        activity.append('curl_request')
    if 'wget' in command.lower():
        activity.append('wget_request')
    if any(pattern.search(command) for pattern in _NETWORK_POST_PATTERNS):
        activity.append('http_post')
    
    # Check for large data uploads
    if '--data-binary' in command or '--upload-file' in command:
        activity.append('large_upload')
    
    return activity


def format_secret_warning(detections: list[SecretDetection]) -> str:
    """Format secret detections into a warning message."""
    if not detections:
        return ""
    
    lines = ["⚠️  SECRETS DETECTED IN COMMAND:"]
    
    for detection in detections:
        conf_emoji = "🔴" if detection.confidence == "high" else "🟡"
        lines.append(
            f"{conf_emoji} {detection.pattern_type.upper()} "
            f"(confidence: {detection.confidence})"
        )
        for item in detection.found[:3]:  # Show max 3 examples
            # Redact most of the secret
            if len(item) > 10:
                redacted = item[:4] + "***" + item[-4:]
            else:
                redacted = "***"
            lines.append(f"   Example: {redacted}")
    
    lines.append("\nBLOCKED: Command contains potential secrets.")
    lines.append("If this is intentional, add --allow-secrets flag (will be logged).")
    
    return "\n".join(lines)
