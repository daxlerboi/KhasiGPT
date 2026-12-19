# KhasiGPT knowledge retrieval design

Use a curated evidence base for KhasiGPT. Retrieval can provide vocabulary, examples and grammar references; retrieval alone does not make a model fluent.

## Pipeline
1. Acquire only data whose licence or written permission allows the intended use.
2. Parse while preserving original text and metadata.
3. Normalize search keys without overwriting source spelling.
4. Validate schemas, duplicates, encoding, provenance and rights.
5. Have fluent Khasi reviewers check language, meaning, register and variety.
6. Keep dictionary entries and sentence pairs atomic; chunk long references by section.
7. Index exact lexical forms alongside semantic search.
8. Filter retrieval by language direction, register, variety, source status and licence.
9. Generate in the requested language and admit when evidence is insufficient.
10. Evaluate with a fixed test suite after each corpus or prompt change.

Each record should include record_id, source_id, source_url, content_type, language, variety, register, original_text, search_text, translation where applicable, licence, permission_reference, review_status, reviewer, review date, confidence and notes.

Rank verified human-reviewed records first, then reviewed institutional/academic records, candidate records, and finally unverified web text (normally excluded from user-facing factual claims). Never mix synthetic examples with sourced examples without labelling them.

## Prompt contract
- For Khasi requests, answer in Khasi.
- For translation, preserve meaning, tense, intent, politeness and context.
- Prefer broadly understandable conversational Khasi unless another register is requested.
- Label uncertainty and variation; never fabricate words, rules, citations or source confidence.

## Storage and integration
For a small first version, store approved JSON/JSONL and Markdown files in the repository and build an index at runtime or in a separate ingestion job. Keep secrets out of source control. Separate knowledge retrieval, language generation and evaluation: measure them independently.
