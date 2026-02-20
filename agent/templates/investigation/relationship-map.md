# Relationship Mapping Template

Use this template for mapping connections between entities in investigations.

## Task Structure

**Objective:** Map relationships between [ENTITY_A] and [ENTITY_B] (or within a network)

**Key Questions:**
1. What is the nature of the relationship?
2. When did the relationship begin/end?
3. What evidence documents this relationship?
4. Are there intermediaries or shared connections?
5. What is the strength/confidence of this connection?

**Relationship Types to Investigate:**
- Corporate: board membership, ownership, employment
- Financial: investments, loans, transactions
- Personal: family, social, professional networks
- Legal: lawsuits, contracts, agreements
- Political: campaign contributions, lobbying, appointments

**Data Sources:**
- Corporate filings and disclosures
- Court records and legal documents
- Email archives and correspondence
- Flight logs and travel records
- Property records and shared addresses
- Event attendance and photographs
- News articles and profiles

**Output Requirements:**
1. Relationship graph visualization (text or data format)
2. Evidence for each connection
3. Timeline of relationship development
4. Strength/confidence assessment
5. Network analysis (if mapping multiple entities)

**Evidence Logging Pattern:**
```
log_evidence(
    entity="[ENTITY_A]",
    relationship="[TYPE: board_member, partner, etc.]",
    target="[ENTITY_B]",
    source="[SOURCE WITH DATE]",
    confidence="high|medium|low",
    notes="[CONTEXT: dates, additional details]"
)
```

**Network Analysis:**
- Identify central/hub entities
- Find clusters or groups
- Detect intermediaries/brokers
- Map information flow

**Success Criteria:**
- ✅ Relationship map document in `findings/relationship-map-[NAME].md`
- ✅ Evidence entries for all connections
- ✅ Timeline showing relationship evolution
- ✅ Export-ready network data (if applicable)
