# ADR 0002: Dual dataset architecture

Status: accepted for the v0.2.0 public profile.

Use a named profile registry and dataset-specific validation. The public pipeline concerns anonymized Taiwanese credit card clients with monthly records in April through September 2005 and a next-month default label. Its monetary unit is NTD. Home Credit links sampled applications, previous applications and payment rows with separate identifiers and relative day offsets. Its payment-difficulty label uses an undisclosed threshold/window and its currency is unverified. IDs, outcomes, calendars and financial units cannot be interchanged between profiles.

Normalize UCI month-level status, bill and payment totals to one row per client and month. Keep the labeled client table at its own grain. Store original synthetic lending separately with independent loan identifiers, a fixed seed, 30-day spacing, and integer demo cents. The schedules amortize principal without interest; a paid schedule is paid in full once. No payment row represents an unpaid schedule. Data origins remain distinct.

The restricted profile is retained locally and suspended. Public preparation has no Home Credit input or dependency. Reuse hashing, test infrastructure and notebook conventions.
