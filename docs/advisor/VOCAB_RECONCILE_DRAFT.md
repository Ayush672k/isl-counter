# Vocabulary reconciliation — draft for the fluent ISL lead (2026-12-17)

Source: Astra refined verdict step 1. **Status: proposal only — no config changed.**
The fluent lead must approve one local form, permitted variants and exclusions per
label, and an exact English phrase table, before any capture or training.

## The gap

`config/signs.json` (12 candidate labels) and the 12 ISLRTC dictionary probe clips
(`v_*.mp4`, local cache `isl_poses.zip`) share only **4 labels**:

| config label | ISLRTC probe clip |
|---|---|
| YES | `v_Yes` |
| NO | `v_No` |
| WAIT | `v_Wait` |
| WHERE | `v_Where` |
| HELP, WHICH, TOMORROW, WHY, THANK_YOU, HOW_LONG, TODAY, DOCUMENT | — |

Probe-only words (no config label): **COLLEGE, DATE, HELLO, OFFICE, PLEASE, STUDENT, TIME, TOILET**.
Consequence: `WHERE + OFFICE → "Where is the office?"` is unavailable today because OFFICE is not a label.

## Two ways out (fluent lead decides)

**Option A — adopt the probe-friendly 12** (recommended if the department counter is the demo):
YES, NO, WAIT, WHERE, COLLEGE, DATE, HELLO, OFFICE, PLEASE, STUDENT, TIME, TOILET.
- Every label has an ISLRTC dictionary reference clip to show a signer and to check a form.
- Enables phrase table: `WHERE OFFICE → Where is the office?`, `WHERE TOILET → Where is the toilet?`,
  `WHERE COLLEGE → Where is the college?`, `WAIT PLEASE → Please wait.`, `HELLO → Hello`.
- Cost: drops HELP, WHICH, TOMORROW, WHY, THANK_YOU, HOW_LONG, TODAY, DOCUMENT from the candidate set.
- Still K=12, still one gloss per turn; no 15th class.

**Option B — keep config's 12**: no phrase `WHERE + OFFICE`; ISLRTC probe recall can only ever be
reported as 4/12 (yes, no, wait, where); phrase table built from HELP/WHICH/TODAY/DOCUMENT instead.

## Phrase table (exact-match tuples only; unmatched stays a literal gloss chip)

Option A proposal for sign-off (English must be ours, not a translation promise):
- `WHERE OFFICE` → "Where is the office?"
- `WHERE TOILET` → "Where is the toilet?"
- `WHERE COLLEGE` → "Where is the college?"
- `WAIT PLEASE` → "Please wait."
- `HELLO` → "Hello"
- `YES` → "Yes" ; `NO` → "No"
- `STUDENT` / `DATE` / `TIME` / `COLLEGE` / `OFFICE` / `TOILET` → single gloss chips unless a tuple is approved.

## Questions for the fluent lead (one line each)

1. For each of the 12 labels: is this ONE sign in your local/college variety, or a multi-sign phrase?
2. Permitted variants (alternate handshape, two-handed vs one, dialect)? List up to 2.
3. Exclusions (look-alike signs or gestures that must NOT be accepted as this label)?
4. Which ISLRTC dictionary clip matches your form, and which differs?
5. Approve/edit the phrase tuples above; confirm negation and dates are never inferred.
6. Sign-off line: name, date, language variety, and which labels remain unapproved.

## Notes

- The 12 ISLRTC clips are reference/exhibition only: never train on them, never tune on them,
  never use a template as its own query. (Astra audit: probe recall is 1/6 in-vocabulary today.)
- Recording consent forms: `docs/phase1/consent-form-draft.md`; participants + landmarks stay off Colab/Git.
