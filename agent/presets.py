"""Configuration presets for different investigation workflows."""

from __future__ import annotations

from typing import Any


# Preset configurations for different use cases
PRESETS: dict[str, dict[str, Any]] = {
    "investigation": {
        "description": "Default preset for investigation research (financial crimes, OSINT, entity resolution)",
        "max_depth": 2,
        "max_steps_per_call": 50,
        "reasoning_effort": "medium",
        "enable_audit_logging": True,
        "enable_secrets_detection": True,
        "enable_network_tracking": True,
        "allow_secrets": False,
        "offline_mode": False,
    },
    "quick": {
        "description": "Fast, shallow investigation (single-depth, limited steps)",
        "max_depth": 1,
        "max_steps_per_call": 25,
        "reasoning_effort": "low",
        "enable_audit_logging": False,
        "enable_secrets_detection": True,
        "enable_network_tracking": False,
        "allow_secrets": False,
        "offline_mode": False,
    },
    "deep": {
        "description": "Thorough, expensive investigation (deep recursion, high reasoning)",
        "max_depth": 4,
        "max_steps_per_call": 100,
        "reasoning_effort": "high",
        "enable_audit_logging": True,
        "enable_secrets_detection": True,
        "enable_network_tracking": True,
        "allow_secrets": False,
        "offline_mode": False,
    },
    "offline": {
        "description": "No network access mode (blocks curl/wget, only local analysis)",
        "max_depth": 2,
        "max_steps_per_call": 50,
        "reasoning_effort": "medium",
        "enable_audit_logging": True,
        "enable_secrets_detection": True,
        "enable_network_tracking": True,
        "allow_secrets": False,
        "offline_mode": True,
    },
}


def apply_preset(config: Any, preset_name: str) -> None:
    """
    Apply a preset configuration to an AgentConfig object.
    
    Args:
        config: AgentConfig instance to modify
        preset_name: Name of preset to apply (investigation/quick/deep/offline)
    
    Raises:
        ValueError: If preset_name is not found
    """
    if preset_name not in PRESETS:
        available = ", ".join(PRESETS.keys())
        raise ValueError(
            f"Unknown preset: {preset_name}. Available presets: {available}"
        )
    
    preset = PRESETS[preset_name]
    
    # Apply preset settings to config
    for key, value in preset.items():
        if key == "description":
            continue  # Skip description metadata
        if hasattr(config, key):
            setattr(config, key, value)


def get_preset_description(preset_name: str) -> str:
    """Get the description for a preset."""
    preset = PRESETS.get(preset_name)
    if not preset:
        return ""
    return preset.get("description", "")


def list_presets() -> str:
    """Return formatted list of available presets with descriptions."""
    lines = ["Available presets:"]
    for name, preset in PRESETS.items():
        desc = preset.get("description", "")
        lines.append(f"  {name}: {desc}")
    return "\n".join(lines)
