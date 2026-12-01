# UI and UX guidelines

Credyrix is a financial intelligence workspace. The eight pages divide
executive reporting, historical portfolio analysis, simulation, and model
evidence. Use the sidebar for persistent location and data-mode controls.
Page headings name the task, while the outlined label above them identifies
scope. KPI cards lead with values and carry denominator details in help text.

- Light theme uses navy text on cool neutrals and a teal primary action.
  Dark theme uses pale text on navy and a lighter teal accent. Streamlit
  owns native theme switching. CSS targets only a Credyrix-authored label.
- Express uncertainty, missing data and threshold direction in text and
  labels. Color reinforces those labels. Charts name units, populations and
  periods with visible axes, readable legends and accessible hover labels.
- Use columns for side-by-side comparison and native responsive tables and
  charts for narrow screens. Sidebar navigation can collapse and reopen.
- Keep UCI historical observations, independent synthetic examples and
  internal holdout evidence separate. State scope near each filter and warn
  when measurement is unavailable. Do not use lending-decision language.
- Keep compact pages on desktop and allow vertical scrolling on phones.
  Prefer deliberate tabs over overloading a single screen. Native controls
  preserve keyboard interaction. Errors and empty scopes are visible.
