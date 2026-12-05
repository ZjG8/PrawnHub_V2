"""Streamlit interface for the published-data research demonstration."""
from __future__ import annotations

import json
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd

from train_model import FEATURES, MODEL_PATH, TARGET, load_dataset, train_final_model

ROOT = Path(__file__).resolve().parent
METADATA_PATH = ROOT / "model" / "metadata.json"
EVALUATION_PATH = ROOT / "evaluation.json"


def load_model_and_metadata():
    if not MODEL_PATH.exists() or not METADATA_PATH.exists():
        train_final_model()
    return joblib.load(MODEL_PATH), json.loads(METADATA_PATH.read_text(encoding="utf-8"))


def treatment_frame(doc_values, density: int, probiotic: str) -> pd.DataFrame:
    return pd.DataFrame({
        "doc": doc_values,
        "stocking_density_pcs_m2": [density] * len(doc_values),
        "probiotic_treatment": [probiotic] * len(doc_values),
    }, columns=FEATURES)


def predict_mean_weight(model, doc: int, density: int, probiotic: str) -> float:
    if isinstance(doc, bool) or not isinstance(doc, int) or not 0 <= doc <= 90:
        raise ValueError("DOC must be a whole number from 0 through 90.")
    if density not in (20, 40) or probiotic not in ("No", "Yes"):
        raise ValueError("Choose one of the published treatment groups.")
    return float(model.predict(treatment_frame([doc], density, probiotic))[0])


def render_app() -> None:
    import streamlit as st

    st.set_page_config(page_title="PrawnHub 90-Day Research ML", page_icon="🦐", layout="wide")
    st.title("Prawn Growth Research Model")
    st.caption("Standalone research demonstration using published Litopenaeus vannamei data; not PrawnHub farm data.")

    try:
        model, metadata = load_model_and_metadata()
        data = load_dataset()
    except Exception as error:  # Surface setup/data failures in the interface.
        st.error(f"Model or dataset could not be loaded: {error}")
        st.stop()

    st.success(f"Model ready: {metadata['model_type']} · {metadata['training_rows']} published observations")
    st.markdown("Source: Kumari, Naik, and Reddy (2018), Table 1, pp. 7681–7682.")
    st.warning("Experimental demonstration only. One study and four ponds do not establish generalization or causal treatment effects.")

    with st.sidebar:
        st.header("Prediction input")
        doc = st.slider("Days of culture (DOC)", min_value=0, max_value=90, value=30, step=1)
        density = st.selectbox("Stocking density", [20, 40], format_func=lambda value: f"{value} pcs/m²")
        probiotic = st.selectbox("Probiotic treatment", ["No", "Yes"])
        predict = st.button("Predict mean body weight", type="primary")

    if predict:
        value = predict_mean_weight(model, doc, density, probiotic)
        st.metric("Predicted mean body weight", f"{value:.2f} g", help="Model output; not a published observation.")
        st.caption("This predicts the study group's mean body weight. It does not predict a sample range or individual prawn weight.")

    selected = data[
        (data["stocking_density_pcs_m2"] == density)
        & (data["probiotic_treatment"] == probiotic)
    ].sort_values("doc")
    curve_docs = list(range(0, 91))
    curve_inputs = treatment_frame(curve_docs, density, probiotic)
    curve_weights = model.predict(curve_inputs)

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(curve_docs, curve_weights, color="#167d8d", label="Random Forest prediction")
    ax.scatter(selected["doc"], selected[TARGET], color="#e67e4a", marker="o", s=55,
               label="Published observations", zorder=3)
    ax.scatter([doc], [predict_mean_weight(model, doc, density, probiotic)],
               color="#422c82", marker="X", s=85, label="Selected prediction", zorder=4)
    ax.set(xlabel="Days of culture (DOC)", ylabel="Mean body weight (g)", xlim=(0, 90),
           title=f"{density} pcs/m² · probiotic: {probiotic}")
    ax.grid(alpha=0.25)
    ax.legend()
    st.pyplot(fig, clear_figure=True)
    plt.close(fig)

    st.subheader("Chronological holdout evaluation")
    if EVALUATION_PATH.exists():
        evaluation = json.loads(EVALUATION_PATH.read_text(encoding="utf-8"))
        c1, c2, c3 = st.columns(3)
        c1.metric("MAE", f"{evaluation['mae_g']:.3f} g")
        c2.metric("RMSE", f"{evaluation['rmse_g']:.3f} g")
        c3.metric("R²", f"{evaluation['r2']:.3f}")
        st.caption(f"{evaluation['train_observations']} training rows (DOC 0, 30, 45, 60); {evaluation['test_observations']} test rows (DOC 75, 90).")
        st.caption(evaluation["interpretation"])
    else:
        st.info("Evaluation summary not found. Run evaluate_model.py to generate it.")

    with st.expander("Research limitations"):
        st.markdown("""
        - The model is trained on a single published study, not PrawnHub farm records.
        - Four ponds provide one pond for each density-by-probiotic combination; pond effects are confounded with treatment.
        - Training has 16 treatment-by-DOC means and testing has 8 means from DOC75 and DOC90. These are repeated observations from the same four ponds, not independent cultures.
        - The model predicts published group mean body weight, not individual weights, sample endpoints, biomass, or harvest outcomes.
        - DOC0–90 is within the study's sampled range, but most selectable DOC values are interpolation between observations.
        - Evaluation metrics are descriptive and are not evidence of external validity or causal probiotic effects.
        """)


if __name__ == "__main__":
    render_app()
