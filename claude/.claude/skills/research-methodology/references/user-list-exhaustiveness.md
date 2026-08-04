# User-Provided List Exhaustiveness Problem

## Problem

When a user provides a list (books read, tools used, languages known, skills
mastered), agents tend to treat the list as exhaustive and build recommendations
on the assumption that anything NOT in the list is a gap to be filled.

This assumption is almost always wrong. Users omit items because:
- They compiled the list in a different context (e.g., yearly reading log vs
  "everything I've ever read by author X")
- They forgot
- They considered the item too obvious to mention
- The list was created for a purpose that didn't require exhaustiveness

## Failure Pattern

```
1. User provides list of books read (2018-2025)
2. Agent analyzes list, identifies "gaps" (authors/genres absent from the list)
3. Agent recommends books to fill those "gaps"
4. User corrects: "I already read that"
5. Agent recommends another "gap" book
6. User corrects again: "That one too"
```

Each correction erodes trust. After 2+ corrections on the same pattern, the
user reasonably concludes the agent isn't learning.

## Session Evidence

Session 2026-05-30 (book recommendations):
- User provided reading list with 5 Nietzsche works listed
- Agent recommended *Genealogia da Moral* as "missing" → user had read it
- Agent recommended *Crepúsculo dos Ídolos* as "missing" → user had read it
- User had read 6 Nietzsche works; only 5 were in the list
- List was a yearly log, not an author-complete catalog

## Correct Protocol

### For Analysis (Safe)
- "You've read X works by author Y" ← based on what IS in the list
- "Your most-read author is Z" ← safe, based on present data
- "Cluster A dominates your reading at ~25%" ← safe, proportions hold

### For Gap Identification (Requires Verification)
- Before recommending: "You listed 5 Nietzsche works. Have you also read
  *Além do Bem e do Mal* and *Crepúsculo dos Ídolos*, or are those gaps?"
- Frame the gap as a QUESTION, not a claim
- Batch the verification: ask about ALL suspected gaps in one message
- Only after confirmation, proceed to recommendations

### When Corrected
- On first correction: immediately re-evaluate ALL other "gap" claims
  about the same category. If the user corrected one Nietzsche gap, the
  other Nietzsche gaps are also suspect.
- Ask: "What other Nietzsche works have you read that aren't in the list?"
- Do NOT recommend another Nietzsche book without explicit confirmation

## Generalization

This pattern applies to ANY user-provided list used for gap analysis:
- Programming languages known
- Tools/frameworks used
- Countries visited
- Skills mastered
- Papers read
- Courses taken

The rule: **the list proves presence, not absence.**
