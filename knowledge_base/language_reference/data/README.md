# Data contribution guide

Only add data when its origin and reuse rights are known.

## Record requirements

Each record must include:
- stable unique ID;
- source ID and source URL;
- original Khasi text exactly as published/spoken (where applicable);
- English translation only when available or reviewed;
- register and variety labels only when supported;
- licence/permission status;
- review status and reviewer notes.

See the JSON templates in this directory.

## Review statuses

- `candidate`: collected but not checked.
- `needs_review`: parsed and ready for a fluent speaker.
- `reviewed`: checked by a named reviewer; unresolved questions may remain.
- `verified`: approved by a fluent Khasi reviewer with provenance.
- `rejected`: known error or unsuitable data.
- `restricted`: cannot be redistributed or indexed for the intended purpose.

## Sentence pair guidance

Do not create a translation by asking an LLM and then mark it verified. Machine suggestions may be stored only with `origin: machine_generated` and `review_status: candidate`. A human reviewer should confirm that the Khasi is natural and that meaning, tense/aspect, politeness and context are preserved.

Keep literal and idiomatic translations in separate fields. Include context so ambiguous words are not treated as universal one-to-one equivalents.

## File formats

- Lexicon: JSON array/object, UTF-8.
- Parallel sentences: JSONL, one JSON object per line.
- Long grammar references: Markdown with source citations and reviewed examples.

Do not add scanned books, copyrighted dictionary dumps, full newspaper articles or third-party corpora until the applicable rights holder explicitly permits the intended use.
