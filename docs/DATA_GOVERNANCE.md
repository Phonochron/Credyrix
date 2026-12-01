# Data governance

## Dataset boundaries

`uci_public_demo` is the enabled profile. Its UCI source, transformed files, and published-output candidates use dedicated paths. Its optional synthetic demonstration uses independent identifiers and demo cents. Original synthetic records never join UCI client histories.

`home_credit_research` preserves earlier local engineering and audit work. External usage is unverified. Processing through supported commands is suspended pending permission. The public release registry includes only the UCI profile. The original research pipeline remains available for regression tests using synthetic fixtures. The research dataset card and dictionary remain local reference material.

## Public publication allowlist

Use `configs/publication_allowlist.json` as the exact file allowlist. Pass the candidate path list to `credyrix.reporting.publication.check_publication`. Unknown paths fail closed. Optional raw UCI and generated data, and reviewed executed notebooks, must match recorded hashes. Include DATA_LICENSES.md with selected data or UCI notebooks. Review source and documentation content as well as paths before approval.

| Material | Public policy |
|---|---|
| Source code and project documentation | Select the reviewed public stack and generic helpers. |
| UCI source and properly attributed derivatives | Eligible with dataset attribution, license and change notices. |
| Original synthetic data | Eligible with explicit synthetic labeling and no restricted lineage. |
| Public-profile notebook outputs | Eligible after attribution and review of aggregate outputs. |
| Future model artifacts | Add only after approval, lineage proving exclusive use of approved data, and artifact-specific review. No current entries. |
| Future public dashboard artifacts | Add only after data lineage, attribution and publication review. No current entries. |
| Home Credit data, detailed documentation, notebooks, metrics, figures and model derivatives | Excluded, including aggregates. |

Never bulk-stage the local research work. Some research documents have tracked Phase 0 placeholders, so ignore patterns do not prevent staging their modified contents. Validate the exact candidate list and use a curated tree. Previously allowed paths can still receive different content; check the content and pin approved outputs again only after review. The v0.2.0 publication scope is approved for a local release commit. External publication remains a separate decision.
