# Applications log

One row per application folder in `_generated/`. The skill appends a row in Phase 7 and updates `sent` and `outcome` in Phase 9. Dates are YYYY-MM-DD.

- **fit:** exactly one of `strong`, `workable` or `unlikely` (Phase 1 fit check); the reasons go in the nuances column.
- **score:** the number `score_cv.py` printed in Phase 5 (for example `78`, or `52 of 65` when a part was not computed), or blank if not scored. Never an estimate. Gates must have passed.
- **sent:** the day the application went out; blank until the user confirms.
- **outcome:** `draft`, `skipped` (declined at the fit check; nothing drafted), `sent`, `viewed`, `no-reply` (21+ days), `rejected`, `interview`, `offer`, `withdrawn`; add the date and the reason when the email gives one, e.g. `rejected 2026-10-06 (experience not closely aligned)`.
- **channel:** company site, LinkedIn Easy Apply, job board, recruiter, referral, direct email.

| Date | Folder | Role | Positioning | Channel | Fit | Score | Sent | Outcome | Nuances recorded |
|---|---|---|---|---|---|---|---|---|---|
