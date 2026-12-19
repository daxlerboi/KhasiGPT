# Khasi language: research profile

## 1. Scope

Khasi (often called **Ka Ktien Khasi**) is an Austroasiatic language spoken principally in Meghalaya, Northeast India, with speaker communities in adjoining areas. It is a low-resource language in digital NLP: high-quality machine-readable, aligned, annotated and openly reusable resources are much scarcer than for major languages.

This project targets:
- everyday conversational Khasi;
- formal, educational and written Khasi;
- English ↔ Khasi understanding and translation;
- explanation of vocabulary, grammar and usage;
- culturally grounded answers when reliable sources are available.

Do not collapse Khasi into neighbouring languages or varieties. Pnar/Jaintia and other related varieties should be separately labelled unless a linguistic source explicitly establishes the relationship and the intended task.

## 2. Writing and orthography

The discovered resources use Roman-script Khasi. Preserve the source's exact orthography, capitalization, punctuation and diacritics. Do not transliterate or “correct” a spelling automatically. Store normalized search keys separately from source text and retain a reversible link to the original.

A corpus may contain older spellings, editorial conventions, OCR errors or inconsistent punctuation. Record these as source properties; do not treat every variation as a dialect difference.

## 3. Grammar research areas

The repository should build a sourced grammar reference rather than infer rules from isolated examples. Collect examples and citations for:

- constituent order and basic clause patterns;
- noun phrases, articles/determiners, number and classifiers if applicable;
- pronouns and person distinctions;
- demonstratives, interrogatives and quantification;
- verb forms, tense/aspect/mood and negation;
- particles, auxiliaries and grammatical markers;
- possession and relations between nouns;
- transitive/intransitive clauses, argument marking and voice;
- questions, commands, conditionals and complex sentences;
- agreement, word formation and derivation;
- discourse markers, politeness and pragmatic usage.

For each rule, record the source, exact example, morpheme/gloss information when available, translation, exceptions and reviewer. Do not publish a rule as established merely because a language model generated it.

## 4. Lexical and conversational coverage

Prioritize useful everyday domains:
- greetings, introductions and courtesy;
- family and relationships;
- home, food, cooking and shopping;
- directions, transport and places;
- time, dates, weather and numbers;
- school, work and public services;
- health and emergencies (with careful review);
- feelings, opinions, requests and everyday small talk;
- technology and modern life.

For each lexical entry, capture part of speech, sense, usage register, example, collocations, alternate forms and regional label where supported. A single English word may map to multiple Khasi senses; avoid one-to-one assumptions.

## 5. Variation and register

Use labels such as `formal_written`, `conversational`, `educational`, `literary`, `colloquial` and a named variety only when the source supports it. A source's location or speaker metadata is not enough by itself to assert a dialect boundary.

When KhasiGPT is asked for “natural Khasi”, it should prefer reviewed conversational examples where available, but mention uncertainty if the corpus contains only formal/written evidence.

## 6. Resource evidence currently identified

- Tham Khasi annotated corpus: educational textbook sentences, manually POS-tagged using BIS tagset; 4,386 sentences and 83,312 words are reported in its ISLRN record.
- Arunodaya: collaborative four-language pilot dictionary with approximately 3,000 curated words and domain categories; the project page cautions that the pilot may contain imperfections.
- KhasiDRP: volunteer digitalisation of a Khasi–Khasi dictionary.
- Bharatavani: catalogue of Khasi dictionary/glossary resources.
- Project BoLI: speech, transcription and translation material with speaker metadata; public preview and full research dataset have distinct access conditions.

See `sources/source_registry.json` for links and reuse notes.

## 7. Known limitations and next research

This first research pass does not establish a complete grammar, a verified everyday conversation corpus, exhaustive dialect map, or a licence to redistribute third-party resources. Next steps are to contact resource owners, inspect item-level terms, obtain permission where needed, recruit fluent reviewers, and create a small gold-standard conversational benchmark.

## 8. Evidence hierarchy

Prefer, in order:
1. reviewed data from fluent speakers with consent and clear metadata;
2. peer-reviewed linguistic descriptions and academic corpora with documented annotation;
3. institutional dictionaries and educational resources with identifiable editors;
4. community-maintained resources with transparent provenance;
5. general web text, which must remain unverified until checked.

No source is automatically error-free. Record disagreements rather than silently choosing one form.
