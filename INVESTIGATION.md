# OpenPlanter Investigation Guide

OpenPlanter is purpose-built for investigation research: financial crimes, OSINT, entity resolution, cross-dataset analysis, and evidence tracking.

## Quick Start

```bash
# Investigation mode (default preset - recommended)
openplanter-agent --workspace ~/investigations/case-name --preset investigation

# Interactive mode
openplanter-agent --workspace ~/investigations/case-name --preset investigation

# Single-task mode
openplanter-agent --workspace ~/investigations/case-name \
  --task "Analyze Epstein network emails from jmail.world for crypto connections" \
  --preset investigation
```

## Configuration Presets

### Investigation Mode (Default)
**Use for:** Financial crimes, OSINT, entity research
- Max depth: 2 (controlled recursion)
- Audit logging: ✅ Enabled
- Secrets detection: ✅ Enabled
- Network tracking: ✅ Enabled

```bash
--preset investigation
```

### Quick Mode
**Use for:** Fast, shallow investigations
- Max depth: 1 (no sub-agents)
- Max steps: 25
- Audit logging: ❌ Disabled

```bash
--preset quick
```

### Deep Mode
**Use for:** Thorough, expensive investigations
- Max depth: 4 (deep recursion)
- Max steps: 100
- Reasoning effort: high
- ⚠️ **Warning:** Can be expensive!

```bash
--preset deep
```

### Offline Mode
**Use for:** Analyzing local data without network access
- Blocks curl/wget commands
- Audit logging: ✅ Enabled

```bash
--preset offline
```

## Security Features

### 🔒 Audit Logging
All actions are logged to `.openplanter/audit.log` (JSONL format):
- Shell commands executed (timestamp, command, exit code, output size)
- File operations (read/write/edit with paths)
- Web requests (URLs, response codes)
- Sub-agent spawns (task description, depth, outcome)

View audit log:
```bash
cat .openplanter/audit.log | jq .
```

### 🔍 Secrets Detection
Scans shell commands for potential secrets before execution:
- API keys (sk-, key-, token- patterns)
- AWS credentials (AKIA...)
- SSH key paths (~/.ssh/id_rsa)
- Email exfiltration patterns

Commands with high-confidence secrets are **blocked** unless `--allow-secrets` is set.

### 🌐 Network Activity Tracking
Monitors and logs network operations:
- curl/wget requests
- HTTP POST operations
- Large data uploads

Offline mode (`--preset offline`) blocks all network commands.

## Investigation Tools

### Evidence Tracking
Log evidence during investigation:

```python
log_evidence(
    entity="Brock Pierce",
    relationship="co-founder",
    target="Tether",
    source="jmail.world email 2014-03-15",
    confidence="high",
    notes="Email references Pierce as 'one of the original founders'"
)
```

Outputs to `evidence.jsonl` in workspace.

### Session Summaries
Auto-generated at session end:
- Key findings discovered
- Entities identified
- Files created
- Evidence logged
- Suggested next steps

Saved to `findings/session-YYYY-MM-DD-HHmm-summary.md`

## Investigation Workflows

### Entity Profile Generation
Build comprehensive entity profiles:

```bash
--task "Build entity profile for Giancarlo Devasini: roles, connections, timeline, evidence"
```

Template: `agent/templates/investigation/entity-profile.md`

### Relationship Mapping
Map connections between entities:

```bash
--task "Map relationships between Brock Pierce, Tether, Bitfinex, and Epstein network"
```

Template: `agent/templates/investigation/relationship-map.md`

### Timeline Construction
Build chronological event timelines:

```bash
--task "Build timeline of Tether formation and early history (2012-2015)"
```

Template: `agent/templates/investigation/timeline.md`

### Document Cross-Reference
Cross-reference information across sources:

```bash
--task "Cross-reference Epstein flight logs with email archive dates"
```

Template: `agent/templates/investigation/cross-reference.md`

## Workspace Structure

Recommended investigation workspace:

```
~/investigations/case-name/
├── .openplanter/
│   └── audit.log              # Audit trail
├── data/
│   ├── source-docs/           # Original documents
│   └── entities/              # Entity data
├── findings/
│   ├── session-*-summary.md   # Session summaries
│   ├── entity-profile-*.md    # Entity profiles
│   ├── relationship-map-*.md  # Relationship maps
│   └── timeline-*.md          # Timelines
├── reports/                   # Final reports
├── evidence.jsonl            # Evidence tracker log
└── sources.md                # Citation manager
```

## Data Sources for Investigation

### Financial Crimes / Crypto
- Blockchain explorers (Etherscan, Blockchair)
- SEC filings (EDGAR)
- Court records (PACER)
- News archives
- Corporate registries

### OSINT / Entity Research
- Public records databases
- Corporate registries (Companies House, etc.)
- Campaign finance (FEC)
- Property records
- Domain registrations (WHOIS)
- Social media (public profiles)

### Epstein Investigation (Example)
- Jmail.world (email archive)
- Epstein-docs.github.io (searchable docs)
- DOJ releases (justice.gov/epstein/files/)
- Court documents

## Cost Controls

### Token Tracking
Monitor token usage during investigation:
- Warnings at 50k, 100k, 200k tokens
- Set budget: `--max-tokens 100000`

### Agent Limits
Control sub-agent spawning:
- `--max-depth 2` (max recursion depth)
- Future: `--max-parallel-agents`, `--max-total-agents`

### Cost Estimation
Before spawning expensive sub-agents, estimate token cost (coming soon).

## Best Practices

### 1. Dedicated Workspace
```bash
mkdir -p ~/investigations/case-name
cd ~/investigations/case-name
# Never run in home directory or system paths
```

### 2. No Sensitive Files in Workspace
- ❌ Don't put SSH keys, API keys, credentials
- ❌ Don't run in directories with ~/.ssh, ~/.aws access
- ✅ Use clean, isolated directory

### 3. Start Conservative
```bash
# Start with low depth, increase as needed
--preset investigation  # depth=2, safe defaults
--preset quick         # depth=1, faster
```

### 4. Review Audit Logs
```bash
# After each session, review what ran
cat .openplanter/audit.log | jq 'select(.action == "shell_exec")'
```

### 5. Track Evidence as You Go
Use `log_evidence()` during investigation, don't wait until the end.

### 6. Verify High-Value Findings
Cross-reference important claims across multiple sources before finalizing.

## Example Investigations

### Example 1: Entity Profile
```bash
openplanter-agent --workspace ~/investigations/tether \
  --task "Build comprehensive profile for Giancarlo Devasini:
    1. Corporate roles and positions
    2. Timeline of involvement with Tether/Bitfinex
    3. Connections to other entities
    4. Public records and court documents
    5. Evidence tracking for all findings" \
  --preset investigation
```

### Example 2: Network Analysis
```bash
openplanter-agent --workspace ~/investigations/epstein-crypto \
  --task "Analyze Epstein email archive (jmail.world) for cryptocurrency connections:
    1. Search for mentions of: Bitcoin, Tether, Bitfinex, crypto, blockchain
    2. Identify individuals with crypto ties
    3. Map relationships between Epstein network and crypto industry
    4. Build timeline of crypto discussions
    5. Cross-reference with public records" \
  --preset deep
```

### Example 3: Document Cross-Reference
```bash
openplanter-agent --workspace ~/investigations/verification \
  --task "Cross-reference claim: 'Howard Lutnick's Cantor Fitzgerald manages Tether reserves'
    1. Search SEC filings
    2. Search news archives
    3. Check Tether transparency reports
    4. Verify with corporate records
    5. Assess confidence and contradictions" \
  --preset investigation
```

## Troubleshooting

### Secrets Detection Blocking Commands
If secrets detection blocks a legitimate command:
```bash
# Add --allow-secrets flag (will be logged)
# NOT IMPLEMENTED YET - escalate to main agent
```

### Network Commands in Offline Mode
Offline mode blocks curl/wget. To allow network access:
```bash
--preset investigation  # (not offline)
```

### Audit Log Too Large
Audit logs grow with session activity. Archive periodically:
```bash
mv .openplanter/audit.log .openplanter/audit-$(date +%s).log
```

## Security Considerations

**Trust Model:** You must trust the LLM provider (Claude/OpenAI) not to go rogue. OpenPlanter has workspace isolation and security controls, but LLM has shell execution within workspace.

**Risk Level:** MEDIUM-HIGH for investigation use. Acceptable with proper workspace setup.

**Safe to use IF:**
1. ✅ Used in dedicated, isolated workspace
2. ✅ No sensitive credentials in workspace
3. ✅ Start with low recursion depth
4. ✅ Review audit logs after each run
5. ✅ Trust the LLM provider

**DO NOT use if:**
1. ❌ Investigation data is classified/top-secret
2. ❌ You don't trust the LLM provider
3. ❌ Strong audit requirements (e.g., forensic chain of custody)

---

**Built for investigators, by investigators.** 🔍
