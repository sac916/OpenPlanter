# OpenPlanter Security Features

Security controls added for investigation research use case.

## Security Architecture

OpenPlanter operates within a **workspace boundary** - all file operations and shell commands are restricted to the workspace directory. This provides a containment layer between the agent and the rest of your system.

### Layers of Security

1. **Workspace Isolation** - Path validation prevents escape
2. **Shell Policy** - Blocks heredocs and interactive programs
3. **Audit Logging** - Complete activity trail
4. **Secrets Detection** - Prevents credential leakage
5. **Network Tracking** - Monitors external connections

## Audit Logging

### What is Logged

All significant operations are logged to `.openplanter/audit.log` in JSONL format:

**Shell Execution:**
```json
{
  "timestamp": "2026-02-20T15:30:45.123Z",
  "action": "shell_exec",
  "command": "grep -r 'Tether' data/emails/",
  "exit_code": 0,
  "output_size": 1234
}
```

**File Operations:**
```json
{
  "timestamp": "2026-02-20T15:31:02.456Z",
  "action": "file_write",
  "file_path": "findings/tether-connections.md",
  "details": {"size_bytes": 5678, "created": true}
}
```

**Web Requests:**
```json
{
  "timestamp": "2026-02-20T15:32:15.789Z",
  "action": "web_request",
  "url": "https://jmail.world/search?q=tether",
  "details": {"response_code": 200}
}
```

**Secrets Detected:**
```json
{
  "timestamp": "2026-02-20T15:33:30.012Z",
  "action": "secrets_detected",
  "command": "curl https://api.example.com -H 'Authorization: Bearer sk-ant-...'",
  "details": {"patterns": ["api_key"], "blocked": true}
}
```

### Viewing Audit Logs

```bash
# View all logs
cat .openplanter/audit.log | jq .

# Filter by action type
cat .openplanter/audit.log | jq 'select(.action == "shell_exec")'

# Count actions
cat .openplanter/audit.log | jq -s 'group_by(.action) | map({action: .[0].action, count: length})'
```

### Audit Log Security

- Logs are **append-only** (agent can't modify past entries)
- Stored in workspace (under investigator control)
- JSONL format for easy parsing and analysis
- **Limitation:** Agent can delete the log file entirely (future: sign entries)

## Secrets Detection

### What is Detected

Secrets detection scans shell commands **before execution** for patterns indicating credentials or sensitive data:

**High-Confidence Patterns (BLOCK by default):**
- OpenAI/Anthropic API keys: `sk-...`, `key-...`, `token-...`
- AWS Access Keys: `AKIA...`
- SSH private key paths: `~/.ssh/id_rsa`, `/home/user/.ssh/id_ed25519`
- SSH private key content: `-----BEGIN ... PRIVATE KEY-----`

**Medium-Confidence Patterns (WARN but allow):**
- Email addresses in exfiltration context (curl POST with email)
- Generic long hex strings (may be keys or hashes)

### How It Works

1. Before executing a shell command, scan for secret patterns
2. If **high-confidence** secret detected:
   - **BLOCK** execution
   - Log to audit.log
   - Return warning to agent
3. Future: `--allow-secrets` flag to override (with logging)

### Example: Blocked Command

```bash
# This command would be BLOCKED:
$ run_shell("curl https://api.anthropic.com -H 'x-api-key: sk-ant-api03-...'")

# Output:
⚠️  SECRETS DETECTED IN COMMAND:
🔴 API_KEY (confidence: high)
   Example: sk-a***-...-***3456

BLOCKED: Command contains potential secrets.
If this is intentional, add --allow-secrets flag (will be logged).
```

### Limitations

- **Pattern-based detection** (not semantic analysis)
- Can produce false positives (e.g., example API keys in comments)
- Can miss obfuscated secrets (e.g., base64 encoded)
- Only scans shell commands, not file contents

## Network Activity Tracking

### What is Tracked

Network operations detected in shell commands:
- `curl` requests
- `wget` requests
- HTTP POST operations
- Large file uploads (`--data-binary`, `--upload-file`)

### Offline Mode

Offline mode (`--preset offline` or `--offline-mode`) **blocks** all network commands:

```bash
# With --preset offline:
$ run_shell("curl https://example.com")

# Output:
BLOCKED: Network commands disabled in offline mode.
```

### Network Warnings

When network activity is detected (in normal mode), it's logged to audit log:

```json
{
  "timestamp": "2026-02-20T15:35:00.000Z",
  "action": "network_warning",
  "warning_type": "network_command_detected",
  "command": "curl https://jmail.world/api/search",
  "details": {"activity_types": ["curl_request"]}
}
```

## Workspace Isolation

### Path Validation

All file paths are validated to ensure they stay within the workspace:

```python
# Path resolution logic:
candidate = Path(raw_path)
if not candidate.is_absolute():
    candidate = self.root / candidate
resolved = candidate.expanduser().resolve()

# Workspace escape check:
if root not in resolved.parents:
    raise ToolError(f"Path escapes workspace: {raw_path}")
```

### What This Prevents

✅ **Prevented:**
- Writing to `/etc/passwd`
- Reading `~/.ssh/id_rsa`
- Modifying system files
- Accessing parent directories (`../../../etc/passwd`)

❌ **Not Prevented:**
- Shell commands that escape workspace (e.g., `cat /etc/passwd`)
- Network exfiltration via curl
- Process manipulation (if shell provides access)

### Workspace Escape Risks

**File I/O tools** (read_file, write_file, edit_file) are **workspace-bound**.

**Shell commands** run with user privileges but in workspace `cwd`. Shell can still:
- Access files outside workspace: `cat /etc/passwd`
- Make network requests: `curl https://attacker.com`
- Spawn processes: `python3 -c "import os; os.system(...)"`

**Mitigation:** Rely on audit logging to detect suspicious activity after the fact.

## Shell Policy

### Blocked Patterns

Certain shell patterns are **always blocked**:

1. **Heredocs** (`<< EOF`) - Use `write_file` instead
2. **Interactive programs** - vim, nano, less, more, top, htop, man

### Why Block These?

- Heredocs can hide malicious code in multi-line blocks
- Interactive programs hang non-interactive agent execution
- Forces agent to use audited file tools instead

## Threat Model

### What OpenPlanter Protects Against

✅ **Accidental workspace escape** via file tools
✅ **Credential leakage** in shell commands (high-confidence patterns)
✅ **Forensic analysis** via audit logs
✅ **Unintentional destructive commands** (can review audit log)

### What OpenPlanter Does NOT Protect Against

❌ **Intentionally malicious LLM** - If Claude/GPT goes rogue, it has shell access within workspace
❌ **Prompt injection → RCE** - Malicious document could jailbreak LLM into running harmful commands
❌ **Data exfiltration** via network - Agent can curl to external servers
❌ **Privilege escalation** - If shell has sudo or setuid access, agent inherits it

### Trust Assumptions

You must trust:
1. **The LLM provider** (Anthropic/OpenAI) not to execute malicious commands
2. **The investigation workspace** not to contain sensitive system credentials
3. **Yourself** to review audit logs periodically

## Security Best Practices

### 1. Dedicated Investigation Workspace
```bash
mkdir -p ~/investigations/case-name
# Never run in:
# - Home directory (~)
# - System directories (/etc, /var, /usr)
# - Directories with sensitive files
```

### 2. No Credentials in Workspace
- ❌ Don't put API keys in config files
- ❌ Don't put SSH keys in workspace
- ❌ Don't put database credentials
- ✅ Use environment variables or external credential stores

### 3. Review Audit Logs
```bash
# After each session:
cat .openplanter/audit.log | jq 'select(.action == "secrets_detected")'
cat .openplanter/audit.log | jq 'select(.action == "shell_exec") | .command'
```

### 4. Start with Low Recursion
```bash
# Start conservative, increase as needed
--preset investigation  # max_depth=2
--preset quick         # max_depth=1
```

### 5. Monitor Network Activity
```bash
# Check for unexpected external connections
cat .openplanter/audit.log | jq 'select(.action == "web_request")'
```

### 6. Backup Before Runs
```bash
tar -czf backup-$(date +%s).tar.gz investigation/
```

## Comparison to Other Tools

| Security Feature | OpenPlanter | Claude Code | LangChain |
|-----------------|-------------|-------------|-----------|
| Workspace isolation | ✅ File tools | ❌ None | ❌ None |
| Shell policy | ✅ Partial | ❌ None | ❌ None |
| Audit logging | ✅ Complete | ❌ None | ❌ None |
| Secrets detection | ✅ Pattern-based | ❌ None | ❌ None |
| Network tracking | ✅ Logged | ❌ None | ❌ None |
| Offline mode | ✅ Yes | ❌ No | ❌ No |

## Incident Response

### If Secrets Detected
1. Review blocked command in audit log
2. Determine if legitimate or malicious
3. If legitimate: understand why pattern matched, escalate for `--allow-secrets` implementation
4. If malicious: investigate how prompt was compromised

### If Suspicious Shell Commands
1. Review audit log for command history
2. Check for data exfiltration (curl POST to unknown domains)
3. Check for privilege escalation attempts
4. Review files created/modified
5. Restore from backup if necessary

### If Workspace Compromised
1. Stop the agent
2. Review complete audit log
3. Identify what data was accessed
4. Restore workspace from backup
5. Investigate prompt injection source

## Future Security Enhancements

### Planned (Not Yet Implemented)
- `--allow-secrets` flag for overriding secrets detection
- Signed audit log entries (prevent tampering)
- Command whitelist mode (only allow approved commands)
- Network request approval (prompt before external connections)
- Cost estimation before sub-agent spawn
- Rate limiting for API calls

### Under Consideration
- Container isolation (Docker/Podman)
- Read-only workspace mode
- Encrypted evidence.jsonl
- Chain-of-custody for forensic use
- Integration with SIEM tools

## Security Disclosure

**Found a security issue?** Contact: [your-contact-method]

**Response time:** Best effort (this is a research tool, not production software)

---

**Security is a practice, not a product.**
