# Phase 8 private staging

The proposed topology is Streamlit Community Cloud with read-only Neon
PostgreSQL, verified snapshot mode, and separately authorized private
GitHub model assets. No hosted service is established by this guide.

## Neon

The owner-provided Neon project is `credyrix`, branch `production`,
database `neondb`, and region AWS Singapore. The connected server reported
PostgreSQL 18.7. Verify the actual account plan and resource usage. Keep scale to
zero enabled. Neon lists 1 GB storage, 100 CU-hours/month and 5 GB public
transfer per Free project. The local approved database measured 42,036,371
bytes, so the initial data is expected to fit. Observe actual storage,
compute and transfer after provisioning. See [Neon plans](https://neon.com/docs/introduction/plans)
and [regions](https://neon.com/docs/introduction/regions).

Set the migration owner's direct, TLS-protected URL in the migration shell
as `CREDYRIX_DATABASE_URL`, using the `postgresql+psycopg` scheme. Prefer
`sslmode=verify-full` with an appropriate trust store. Supply credentials
through secure local configuration and keep them out of shell history and chat.

```powershell
uv sync --locked
uv run alembic upgrade head
uv run alembic current
uv run python -m scripts.run_etl --profile uci_public_demo
```

Check the committed audit record, manifest, keys and counts. Load the
approved profile only. For `psql`, set `PGHOST`, `PGPORT`, `PGDATABASE`,
`PGUSER`, `PGSSLMODE` and trust settings in the local environment. Use the
interactive password prompt. As the owner, run once on the dedicated database:

```powershell
psql -X -W -v ON_ERROR_STOP=1 -f sql/deployment/runtime_role.sql
psql -X -W -c '\password credyrix_runtime'
```

Switch the connection to `credyrix_runtime`, then run
`psql -X -W -v ON_ERROR_STOP=1 -f sql/deployment/verify_runtime.sql`.
The SQL-created role has no administrative memberships and only the
required reads. Start with a direct TLS runtime connection. Validate
transaction semantics before selecting a pooled endpoint.

## Frozen model delivery

After separate artifact publication review and upload authorization,
create a versioned release in the **private** Credyrix repository and
upload the two byte-exact files below. Record the numeric asset IDs.

| Asset | Bytes | SHA-256 |
| --- | ---: | --- |
| `uci_phase04.joblib` | 94,071 | `a34fc4fe1dcc67523391a80c44646a590df84a4b738f62830f057ea0a3d12ccc` |
| `model_freeze.json` | 2,806 | `7e0d41c443cc18abbcbccac1ecf888326f96ee5369bf743e32b0df48c32be4c9` |

Create an expiring fine-grained token scoped to `Phonochron/Credyrix`
with only **Contents: read**. Enter it in Streamlit secrets. The loader
accepts numeric asset IDs and pins both sizes and hashes. HTTPS uses an
eight-second socket timeout. The token is sent to the GitHub API only.
Both payloads are verified before a private temporary directory is passed
to the existing trusted loader. Successful loads are cached in the app
process. Restart after changing secrets. Missing or incorrect assets
disable inference and leave aggregate evaluation available.
[GitHub release asset documentation](https://docs.github.com/en/rest/releases/assets#get-a-release-asset)

## Streamlit

After an authorized push, sign in to [Streamlit Community Cloud](https://share.streamlit.io/)
using the authorized account with access to the private repository.

| Setting | Value |
| --- | --- |
| Repository | `Phonochron/Credyrix` |
| Branch | `dev/phase-08-cloud-deployment` |
| Entrypoint | `dashboard/app.py` |
| Python | `3.11` in Advanced settings |
| Preferred subdomain | `credyrix`, if available |
| Sharing | Private, authorized viewers only |

Use the root lockfile. Community Cloud prioritizes `uv.lock` over
`requirements.txt` in the same directory. Keep repository visibility
unchanged and verify the app's private access controls.
[Dependency selection](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)
and [sharing settings](https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app)

Enter top-level keys in **Advanced settings → Secrets**, using secure values
only in the provider interface. The database value must use the runtime
credential. Leave model keys unset until the assets are approved.

```toml
CREDYRIX_DATABASE_URL = "<read-only direct TLS SQLAlchemy URL>"
CREDYRIX_MODEL_ASSET_ID = "<numeric joblib asset ID>"
CREDYRIX_FREEZE_ASSET_ID = "<numeric freeze asset ID>"
CREDYRIX_GITHUB_ASSET_TOKEN = "<repository-scoped read-only token>"
```

[Streamlit secrets](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management)

## Verification and recovery

Record the actual private URL, deployed SHA, Linux/Python runtime and
redacted startup logs. Run notebook 17 and the [browser matrix](TESTING_GUIDE.md#manual-browser-check-before-public-release)
while signed in. Check all nine pages, both providers and downloaded reports.
Compare the approved invented model scenario to the local score using an
absolute tolerance of 1e-6 and check its explanation. Record cloud cold/warm
latency, observed idle/wake behavior, plan status and usage.

Select Verified snapshot explicitly if Neon is unavailable. If inference
fails, review asset permissions and hashes. Restore only a reviewed staging
commit through an authorized deployment update. Use Neon restore only for a
verified incident on the dedicated project. Avoid keep-alive traffic.
