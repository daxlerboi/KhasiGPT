# KhasiGPT evaluation plan

A retrieval system can return good documents while the model still produces unnatural Khasi. Evaluate retrieval and generation separately.

## Test categories

1. Word lookup: common words, multiple senses, spelling variants.
2. Translation EN → Khasi: everyday statements, questions, requests and negation.
3. Translation Khasi → EN: literal meaning and pragmatic meaning.
4. Conversation: greetings, introductions, follow-up questions, polite requests and natural replies.
5. Grammar explanation: rule accuracy, examples and limits.
6. Register: conversational versus formal/written output.
7. Robustness: misspellings, code-switching, short fragments and ambiguous context.
8. Cultural context: avoid stereotypes; distinguish sourced facts from generalization.

## Gold-set record

Every benchmark item should contain:
- prompt and expected task;
- reference answer(s), not necessarily a single canonical phrasing;
- acceptable variants and unacceptable meaning changes;
- register and variety;
- source/provenance;
- native-speaker reviewer and review date;
- scoring rubric.

## Human scoring

Ask at least two fluent Khasi reviewers to rate:
- semantic fidelity;
- grammaticality;
- naturalness/idiomaticity;
- spelling/orthography;
- register appropriateness.

Resolve disagreements with notes. Do not use the model being evaluated as the only judge of its own Khasi.

## Metrics

Track exact-match only for tasks with a single expected form. For translation and conversation, use human ratings and error categories. Track retrieval precision/recall on queries with known relevant records, plus answer faithfulness to retrieved evidence.

## Release gate

Do not claim a quality improvement from a larger corpus alone. Compare the same fixed test set before and after ingestion, report reviewer agreement and disclose coverage gaps.
