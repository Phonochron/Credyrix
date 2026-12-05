# Deployment readiness

Private Streamlit Community Cloud and Neon PostgreSQL staging are provisioned.
See the [cloud verification report](../reports/development/cloud_deployment_completion.md)
for the verified deployment baseline and its limitations.

For Phase 8 account setup and private staging prerequisites, use the
[deployment guide](DEPLOYMENT_GUIDE.md).

## Runtime

Use Python 3.11 and run from the repository root:

```powershell
uv sync --locked --no-dev
uv run --no-dev python -m streamlit run dashboard/app.py
```

The editable package uses the source checkout for assets and data. A wheel
alone does not contain the dashboard, configuration, or snapshots. A
requirements-only install also works from the checkout. The Streamlit
entrypoint resolves the repository and `src` relative to its own location.
`requirements.txt` contains pinned runtime dependencies with hashes.
Jupyter, Ruff and pytest are from the development group.

For a future Community Cloud deployment, select Python 3.11 and
`dashboard/app.py`. The service resolves dependencies from the repository's
lockfile if it is selected by the host. Keep the GitHub repository visibility
and app access subject to the publication decision.
[Streamlit file organization](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization)
and [dependency selection](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)
describe the platform behavior.

## Database

The verified snapshot works without a database. For a future Neon setup,
use a private connection secret in the host configuration for
`CREDYRIX_DATABASE_URL`. Convert the PostgreSQL scheme to
`postgresql+psycopg` and retain the provider's TLS options. Apply migrations
and the approved public ETL as a separate, authorized database owner.
At runtime use a different role with only schema USAGE and SELECT on the
required objects in `core`, `analytics`, and `audit`. Do not grant runtime
roles schema ownership, writes, or database creation. Review PUBLIC grants
too. The dashboard also uses explicit read-only transactions.

## Frozen model delivery

Inference uses the trusted Phase 4 joblib bundle (94,071 bytes). Its SHA-256:

```text
a34fc4fe1dcc67523391a80c44646a590df84a4b738f62830f057ea0a3d12ccc
```

Use the exact ordered `FEATURES["A"]` from
`src/credyrix/features/engineering.py`. It includes the NTD credit limit and
six months of status, bill and payment observations. The frozen preprocessing
uses a training-median imputer followed by the selected XGBoost estimator.
The loader checks the hash, feature schema, preprocessing, threshold and
frozen metadata independently. Use the locked Python and package versions.

For local inference set `CREDYRIX_DASHBOARD_MODEL_ROOT` to the directory
containing `artifacts/models/uci_phase04.joblib` and
`artifacts/experiments/model_freeze.json`. Open Credit risk demo and use one
of the built-in invented scenarios. Published aggregate evaluation remains
available without these files. For Phase 8, consider a private, versioned
artifact store with deployment-only read permissions. Retrieve the exact
reviewed bundle into a local private path and verify its hash before loading.
The binary remains local until separately authorized.
