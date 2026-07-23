# Sample RAG Corpus — Medical Reference Bot

This is a small starter corpus (6 documents) you can use to build and test your RAG pipeline before scaling up to real datasets (PubMed, DailyMed, WHO/NICE guidelines, etc.).

## Files
| File | Type | Topic |
|---|---|---|
| drug_metformin.md | Drug label | Type 2 diabetes medication |
| drug_lisinopril.md | Drug label | Hypertension / ACE inhibitor |
| drug_amoxicillin.md | Drug label | Antibiotic |
| guideline_hypertension.md | Clinical guideline | BP management |
| guideline_type2_diabetes.md | Clinical guideline | Diabetes management |
| research_statins_summary.md | Research summary | Statins & CV risk |

## Structure — why it's built this way
Each file has:
1. **YAML front matter** (`doc_id`, `doc_type`, `source`, `last_updated`) — this becomes your **metadata** for each chunk. Store it alongside the embedding vector so retrieved chunks can cite their source.
2. **Section headings** (`## Indications`, `## Contraindications`, etc.) — chunk **by section**, not by fixed character count. This keeps each chunk semantically complete (e.g., a full contraindications list stays together instead of being split mid-sentence).

## Suggested chunking approach
```
For each .md file:
    parse front matter -> metadata dict
    split body by "## " headers -> list of (section_title, section_text)
    for each section:
        chunk = {
            "text": section_text,
            "metadata": {
                **front_matter,
                "section": section_title
            }
        }
        embed(chunk["text"]) -> vector
        store(vector, chunk["metadata"])
```

## Why this matters for your bot
When a user asks *"Can I take amoxicillin with allopurinol?"*, retrieval should surface the **Drug Interactions** section of `drug_amoxicillin.md` specifically — not the whole document. That's the payoff of section-based chunking + metadata: your bot can answer **and** say *"Source: Amoxicillin drug label, Drug Interactions section."*

## Important notes
- These are **illustrative samples**, not verified current clinical data — don't use them for real medical decisions. For a real project, pull actual current data from DailyMed, PubMed Central, WHO, or NICE.
- Keep the "not diagnosis" framing you mentioned: this bot should retrieve and summarize reference information, and always include a disclaimer to consult a professional for individual medical decisions.
- Add more documents in this same format (front matter + `## ` sections) and your existing chunking code will handle them without changes.
