# Entity Profile Template

Use this template for building comprehensive profiles of individuals or organizations during investigations.

## Task Structure

**Objective:** Build a detailed profile of [ENTITY_NAME]

**Key Questions:**
1. Who is this entity? (individual/organization/both)
2. What are their known roles and positions?
3. What connections exist to other entities of interest?
4. What public records are available?
5. What is their historical timeline?

**Data Sources to Check:**
- Corporate registries (SEC filings, Companies House, etc.)
- Public records databases
- News archives and media mentions
- Court records and legal documents
- Social media and public profiles
- Domain registrations (WHOIS)
- Campaign finance records (FEC for US)
- Property records

**Output Requirements:**
1. Profile summary (who/what/where/when)
2. Known positions and roles
3. Entity relationships (board members, partnerships, ownership)
4. Timeline of key events
5. Evidence tracker entries for each finding
6. Source citations for all claims

**Evidence Logging:**
For each significant finding, use `log_evidence()`:
```
log_evidence(
    entity="[ENTITY_NAME]",
    relationship="[ROLE/CONNECTION]",
    source="[SOURCE WITH DATE]",
    confidence="high|medium|low",
    target="[RELATED_ENTITY]",
    notes="[ADDITIONAL_CONTEXT]"
)
```

**Success Criteria:**
- ✅ Profile document created in `findings/entity-profile-[ENTITY_NAME].md`
- ✅ At least 5 evidence entries logged
- ✅ Timeline constructed with dates
- ✅ All sources cited
- ✅ High-confidence findings verified from multiple sources
