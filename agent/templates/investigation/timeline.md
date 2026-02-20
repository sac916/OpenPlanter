# Timeline Construction Template

Use this template for building chronological timelines of events in investigations.

## Task Structure

**Objective:** Build chronological timeline for [INVESTIGATION_TOPIC]

**Key Questions:**
1. What are the key events in chronological order?
2. What dates can be verified vs. estimated?
3. What events are causally related?
4. What gaps exist in the timeline?
5. What events require further investigation?

**Event Categories:**
- Corporate actions (formations, mergers, dissolutions)
- Financial transactions (investments, transfers, contracts)
- Legal events (filings, lawsuits, rulings)
- Communications (emails, meetings, calls)
- Public statements (press releases, interviews)
- Regulatory actions (investigations, penalties)

**Data Sources:**
- Document dates and timestamps
- Public records with filing dates
- News article publication dates
- Email metadata and timestamps
- Court docket entries
- Corporate filing dates

**Timeline Format:**
```
YYYY-MM-DD | EVENT_TYPE | Description | Source | Confidence
```

**Output Requirements:**
1. Timeline document in markdown table format
2. Events sorted chronologically
3. Gaps and uncertainties noted
4. Evidence links for each event
5. Causal connections identified
6. Export-ready data (CSV/JSON)

**Evidence Logging:**
For each significant event:
```
log_evidence(
    entity="[ENTITY_INVOLVED]",
    relationship="[EVENT_TYPE]",
    source="[SOURCE WITH DATE: YYYY-MM-DD]",
    confidence="high|medium|low",
    notes="[EVENT DESCRIPTION]"
)
```

**Timeline Analysis:**
- Identify clusters of activity
- Find suspicious timing patterns
- Detect gaps requiring investigation
- Map cause-effect relationships

**Success Criteria:**
- ✅ Timeline document in `findings/timeline-[TOPIC].md`
- ✅ At least 10 dated events
- ✅ All dates sourced and cited
- ✅ Gaps and uncertainties documented
- ✅ Export file created (CSV or JSON)
