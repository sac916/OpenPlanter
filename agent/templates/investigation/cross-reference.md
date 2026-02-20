# Document Cross-Reference Template

Use this template for cross-referencing information across multiple documents.

## Task Structure

**Objective:** Cross-reference [TOPIC/CLAIM] across available document sources

**Key Questions:**
1. Does this information appear in multiple sources?
2. Are the sources independent or derivative?
3. Do sources corroborate or contradict each other?
4. What additional context does each source provide?
5. Which source is most authoritative?

**Cross-Reference Methodology:**
1. Identify the claim/fact to verify
2. Search all available document sources
3. Extract relevant passages from each source
4. Compare for consistency and contradictions
5. Assess source quality and independence
6. Determine confidence level

**Document Source Types:**
- Primary sources (emails, contracts, official filings)
- Secondary sources (news articles, reports)
- Tertiary sources (summaries, databases)

**Source Quality Assessment:**
- Proximity to events (primary > secondary > tertiary)
- Independence (original vs. derivative)
- Authority (official records > media)
- Timeliness (contemporaneous > retrospective)

**Output Requirements:**
1. Cross-reference report in `findings/cross-ref-[TOPIC].md`
2. Table comparing sources
3. Highlighted contradictions or gaps
4. Confidence assessment
5. Recommendations for further verification

**Comparison Table Format:**
```markdown
| Claim | Source A | Source B | Source C | Assessment |
|-------|----------|----------|----------|------------|
| [CLAIM] | [EXCERPT] | [EXCERPT] | [EXCERPT] | Corroborated/Contradicted/Partial |
```

**Evidence Logging:**
For each cross-referenced finding:
```
log_evidence(
    entity="[SUBJECT]",
    relationship="[FINDING]",
    source="Multiple: [SOURCE_A], [SOURCE_B], [SOURCE_C]",
    confidence="high|medium|low",
    notes="Cross-referenced across N sources. [CONTRADICTIONS/CORROBORATIONS]"
)
```

**Red Flags:**
- Single-source claims (require verification)
- Contradictions between sources
- Derivative sources masquerading as independent
- Gaps in the record

**Success Criteria:**
- ✅ Cross-reference report completed
- ✅ At least 3 sources compared
- ✅ Contradictions identified and explained
- ✅ Confidence levels assigned
- ✅ Follow-up questions documented
