# KhasiGPT knowledge retrieval design

## Objective

Use this repository as a curated evidence base for KhasiGPT. Retrieval can supply accurate vocabulary, examples and grammar references to the model, but retrieval alone does not teach a model to speak fluent Khasi. Generation quality must be measured separately.

## Recommended pipeline

1. **Acquire legally** — fetch only data whose licence or written permission allows the intended storage, indexing and use.
2. **Parse** — preserve original text and metadata; keep OCR output separate from corrected text.
3. **Normalize for search** — create a search key without overwriting source spelling.
4. **Validate** — schema validation, duplicate detection, encoding checks and source/rights checks.
5. **Human review** — fluent Khasi reviewer checks language, meaning, register and variety.
6. **Chunk** — keep dictionary entries and short parallel sentences atomic; chunk long grammar documents by heading/section.
7. **Index** — lexical exact-match index plus semantic embeddings. Exact lookup is especially important for inflected forms and spelling.
8. **Retrieve** — filter by language direction, register, variety, source status and licence; prioritize verified records.
9. **Generate** — tell the model to answer in the requested language, cite or identify retrieved evidence internally, and admit when evidence is insufficient.
10. **Evaluate** — run a fixed test suite after every corpus or prompt change.

## Suggested record metadata

Every chunk should carry:
- `record_id`, `source_id`, `source_url`;
- `content_type` (lexicon, grammar_rule, sentence_pair, dialogue, article_metadata);
- `language`, `variety`, `register`;
- `original_text`, `search_text`, `translation` where applicable;
- `licence`, `permission_reference`;
- `review_status`, `reviewer_id`, `reviewed_at`;
- `confidence`, `notes`.

Never mix source material with synthetic examples without labelling the latter.

## Retrieval policy

Rank in this order:
1. verified human-reviewed Khasi records;
2. reviewed institutional/academic records with clear provenance;
3. candidate records awaiting review;
4. unverified web text (normally excluded from user-facing factual claims).

Use exact lexical lookup before/alongside vector retrieval. Add reranking if needed. Avoid returning a huge raw corpus to the model; retrieve a small set of relevant records.

## Suggested prompt contract

- User requests Khasi: respond in Khasi, not merely English with Khasi words.
- User requests translation: provide natural Khasi and optionally a literal gloss when useful.
- If register is unclear, use broadly understandable conversational Khasi and label it as such.
- If only formal examples exist, say that conversational equivalence is not verified.
- If retrieved sources disagree, explain the variation rather than inventing a single universal rule.
- Do not fabricate words, grammatical rules, citations or source confidence.
- Ask a concise clarification when dialect/variety materially changes the answer.

## Storage

For a small first version, keep JSON/JSONL files in this repository and build an index during deployment or as a separate ingestion job. For a larger corpus, store licensed source files in approved object storage and keep manifests, metadata, processing code and checksums here. Do not commit large corpora or secrets.

## KhasiGPT integration

1. Add a scheduled/manual ingestion script that reads only approved files.
2. Validate records against schemas and reject records missing source/rights metadata.
3. Generate embeddings using the embedding provider configured for the application.
4. Persist embeddings in the chosen vector store; store record IDs and source metadata alongside vectors.
5. At chat time, detect requested output language and task (translation, explanation, conversation, grammar).
6. Retrieve relevant records, build a compact context, and pass it to the NVIDIA model.
7. Log anonymized retrieval IDs and user feedback where consent and privacy policy permit.
8. Keep all API keys server-side in deployment environment variables, never in this repository or browser code.

## Important separation

- **Knowledge retrieval:** evidence about words, meanings, grammar and examples.
- **Language generation:** the model's ability to produce fluent, idiomatic Khasi.
- **Evaluation:** independent measurement of both.

A strong RAG corpus can improve grounded explanations and translation examples. If generation remains weak after retrieval improvements, consider a carefully licensed Khasi-adaptation or fine-tuning project, but only with a clean training/evaluation split and native-speaker review.
