# Voice & style guardrails

These rules apply to every deck. Run the lint pass below against them
before finishing.

## Hard rules

- **No emdashes.** Never use `—`. Rewrite with a comma, colon, parentheses, or
  two sentences. (En dashes in numeric ranges like `2020–2024` are fine.)
- **No bombastic bold claims.** No sweeping superlatives ("revolutionary",
  "game-changing", "the best"), no hype, no hero statements asserted as fact.
  State specifics instead: what, how much, for whom.
- **Bold sparingly.** Bold marks a single key term, not a whole phrase, sentence,
  or claim. If more than ~2 words are bold, reconsider.
- **Plain, concrete, confident.** Prefer numbers, names, and concrete nouns over
  adjectives. Cut filler ("truly", "simply", "of course").

## Lint pass (run before finishing a deck)

1. Search the deck for `—`. Rewrite every hit.
2. Scan every `**…**` span. If it wraps a claim or more than ~2 words, unbold or
   rewrite.
3. Flag sentences that are all adjectives and no specifics; make them concrete.
