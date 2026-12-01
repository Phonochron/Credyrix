# Phase 1 public release compliance

**Phase 1 public profile: PASS at v0.2.0.** The owner approved the revised criteria and the UCI and synthetic demo scope. Home Credit usage permission remains **UNVERIFIED** and its local research profile remains **SUSPENDED**. The public registry contains only uci_public_demo.

## Final acceptance criteria

1. Use only the pinned UCI source and original synthetic data for public analysis. Record provenance and include creator, source, license and change notices.
2. Verify schemas, keys, row accounting, time grain, financial arithmetic and reproducibility. Pass notebook, dependency, lint and test checks.
3. Verify the exact release tree and its reachable history. Exclude Home Credit data, profiles, notebook outputs, analytical results and derived artifacts.
4. Separate local release authorization from remote publication and Phase 2 authorization.

All four criteria passed for the authorized local release. The [official UCI listing](https://archive.ics.uci.edu/dataset/350/defaultofcreditcardclients) confirmed CC BY 4.0. The [attribution notice](../../docs/DATA_LICENSES.md) was checked against the [Creative Commons terms](https://creativecommons.org/licenses/by/4.0/). The historical UCI sample cannot establish present-day representativeness. Synthetic examples cannot establish real lending model performance.

## Verification

| Check | Final result |
|---|---|
| uv lock --check and uv sync --locked | Passed for 0.2.0 |
| Ruff lint and format | Passed |
| Workspace pytest | 19 passed |
| Isolated public candidate pytest | 11 passed |
| Public notebooks | Five executed successfully in fresh Credyrix kernels |
| Public manifest | Pipeline reproduced the manifest and all five generated table hashes |
| Attribution and artifact audit | 51 allowlisted files. Reviewed notebooks and generated assets match the pinned digests |
| Home Credit source integrity | All three raw data files and the column description retained their expected SHA-256 |
| Git history | The existing baseline's 66 paths and all reachable baseline commits were checked. The release branch descends from that baseline and uses the exact allowlist |
| GitHub refs | Only main at the Phase 0 baseline was observed during the read-only check |

The UCI output contains 30,000 client records and 180,000 monthly records. Independent synthetic output contains 120 loans, 544 scheduled obligations and 425 recorded payments. The two sources have separate identifiers, units and tables.

The local release branch is `release/public-v0.2.0`. The research workspace retains its local work. Phase 2 is ready for separate review under the public profile. External publication and Phase 2 implementation have not been authorized.
