"""Phase 4 validation and internal holdout evidence."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from dashboard.components.charts import PALETTE, lines, show
from dashboard.components.status import heading
from dashboard.services.data_provider import DataUnavailable
from dashboard.services.model_service import evidence


def render():
    heading(
        "Model evaluation",
        "Model performance lab",
        "Compare candidate models and see how the selected model performed on historical data reserved for testing.",
    )
    try:
        artifact = evidence()
    except DataUnavailable as error:
        st.error(str(error))
        return
    dev, test, xai = artifact["development"], artifact["test"], artifact["explanations"]
    st.caption(
        f"UCI historical sample | {test['test_rows']:,} internal test clients | no independent external validation."
    )
    a, b, c = st.tabs(
        ["Model development", "Test results", "Score explanations and groups"]
    )
    with a:
        compare = pd.DataFrame(
            [
                {
                    "Experiment": row["id"],
                    "Model": row["model"],
                    "Feature set": row["feature_set"],
                    "Train CV AP": row["selected_cv_ap"],
                    "Validation AP": row["validation"]["average_precision"],
                    "Validation ROC-AUC": row["validation"]["roc_auc"],
                }
                for row in dev["experiments"]
            ]
        )
        show(
            px.bar(
                compare,
                x="Experiment",
                y="Validation AP",
                color="Feature set",
                hover_data=["Model", "Train CV AP"],
                title="Average precision of candidate models on validation data",
                color_discrete_sequence=PALETTE,
            )
        )
        st.dataframe(compare, hide_index=True, width="stretch")
        st.caption(
            f"Selected {dev['selected']} | Probability map: {dev['calibration_selected']} | selection fixed before test."
        )
        calibration = pd.DataFrame(
            [
                {"Method": method, "Brier": row["brier"], "Log loss": row["log_loss"]}
                for method, row in dev["calibration"].items()
            ]
        )
        st.dataframe(calibration, hide_index=True, width="stretch")
        sweep = pd.DataFrame(dev["threshold_sweep"]).rename(
            columns={"flagged_share": "flagged share"}
        )
        figure = lines(
            sweep,
            "threshold",
            ["precision", "recall", "f1", "flagged share"],
            "Operating point trade-offs | validation population",
            {"threshold": "Threshold", "value": "Proportion", "variable": "Metric"},
        )
        figure.add_vline(
            x=test["threshold"], line_dash="dash", annotation_text="Frozen threshold"
        )
        show(figure)
    with b:
        metrics = (
            "average_precision",
            "roc_auc",
            "precision",
            "recall",
            "f1",
            "accuracy",
            "brier",
            "log_loss",
        )
        frame = pd.DataFrame(
            {
                name: {key: test[name][key] for key in metrics}
                for name in ("selected", "dummy")
            }
        )
        st.dataframe(
            frame.rename(
                columns={"selected": "Frozen model", "dummy": "Dummy"},
                index={
                    "average_precision": "Average precision",
                    "roc_auc": "ROC-AUC",
                    "precision": "Precision",
                    "recall": "Recall",
                    "f1": "F1",
                    "accuracy": "Accuracy",
                    "brier": "Brier score",
                    "log_loss": "Log loss",
                },
            ),
            width="stretch",
        )
        intervals = pd.DataFrame(
            test["bootstrap_ci"], index=["95% lower", "95% upper"]
        ).T
        st.dataframe(
            intervals.rename(
                index={
                    "average_precision": "Average precision",
                    "roc_auc": "ROC-AUC",
                    "ap_gain_vs_dummy": "AP gain vs Dummy",
                }
            ),
            width="stretch",
        )
        s = test["selected"]
        show(
            px.imshow(
                [[s["tn"], s["fp"]], [s["fn"], s["tp"]]],
                text_auto=True,
                x=["No flag", "Flag"],
                y=["Observed 0", "Observed 1"],
                title=f"Internal test confusion matrix | threshold {test['threshold']:.2f}",
                labels={
                    "x": "Threshold result",
                    "y": "Observed UCI label",
                    "color": "Clients",
                },
                color_continuous_scale="Oranges",
            )
        )
        for key, x, y, title in (
            ("roc", "fpr", "tpr", "ROC curve"),
            ("pr", "recall", "precision", "Precision-recall curve"),
            ("reliability", "predicted", "observed", "Reliability curve"),
        ):
            names = {
                "fpr": "False positive rate",
                "tpr": "True positive rate",
                "recall": "Recall",
                "precision": "Precision",
                "predicted": "Mean estimated probability",
                "observed": "Observed share",
            }
            curve = pd.DataFrame(test[key])
            figure = lines(curve, x, y, f"{title} | frozen internal test", names)
            if key == "pr":
                figure.add_hline(
                    y=test["positives"] / test["test_rows"], line_dash="dash"
                )
            else:
                figure.add_trace(
                    go.Scatter(
                        x=[0, 1],
                        y=[0, 1],
                        mode="lines",
                        name="Reference",
                        line={"dash": "dash", "color": "#808080"},
                    )
                )
            show(figure)
    with c:
        top = pd.DataFrame(xai["global"][:10]).sort_values("mean_abs_shap")
        show(
            px.bar(
                top,
                x="mean_abs_shap",
                y="feature",
                orientation="h",
                labels={
                    "mean_abs_shap": f"Mean absolute contribution ({xai['units']})",
                    "feature": "Feature",
                },
                title=f"Global SHAP | {xai['sample_rows']} seeded validation clients",
                color_discrete_sequence=PALETTE,
            )
        )
        st.caption(
            "SHAP reflects base model associations. Subgroup metrics use a common threshold and are exploratory."
        )
        table = pd.DataFrame(test["subgroups"])
        st.dataframe(
            table,
            hide_index=True,
            width="stretch",
            column_config={
                key: st.column_config.NumberColumn(key, format="percent")
                for key in ("prevalence", "tpr", "fpr", "precision", "mean_prediction")
            },
        )


if __name__ == "__main__":
    render()
