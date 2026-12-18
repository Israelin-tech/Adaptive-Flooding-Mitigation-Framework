import streamlit as st
import matplotlib.pyplot as plt
from src.patent_model.pipeline import run_experiment

st.set_page_config(page_title="Adaptive Flooding Mitigation", page_icon="🛡️", layout="wide")
st.title("Adaptive Cyber Security Framework")
st.caption("Patent working prototype | Synthetic traffic only | Simulated remediation")

if "run_result" not in st.session_state:
    st.session_state.run_result = None

with st.sidebar:
    st.header("Experiment controls")
    seed = st.number_input("Random seed", min_value=1, max_value=99999, value=7)
    st.warning("This demo does not generate real attack traffic or change firewall settings.")
    if st.button("Run demonstration", type="primary", use_container_width=True):
        with st.spinner("Training DyADT and processing synthetic telemetry..."):
            st.session_state.run_result = run_experiment(seed=int(seed))

result = st.session_state.run_result
if result is None:
    st.info("Click Run demonstration in the sidebar to execute the complete workflow.")
    st.markdown("Workflow: SAL telemetry → SmartAdapt Ledger → DyADT → severity assessment → simulated remediation → retraining.")
else:
    summary = result["summary"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Observations", summary["observations"])
    c2.metric("Anomalies", summary["anomalies_detected"])
    c3.metric("Ledger entries", summary["ledger_entries"])
    c4.metric("Ledger integrity", "PASS" if summary["ledger_verified"] else "FAIL")

    st.subheader("DyADT training metrics")
    metrics = summary["training_metrics_initial"]
    cols = st.columns(4)
    for col, name in zip(cols, ["accuracy", "precision", "recall", "f1"]):
        col.metric(name.title(), f"{metrics[name]:.3f}")

    detections = result["detections"]
    st.subheader("Detection severity distribution")
    counts = detections["severity"].value_counts().reindex(
        ["NORMAL", "LOW", "MEDIUM", "HIGH"], fill_value=0
    )
    fig, ax = plt.subplots()
    counts.plot(kind="bar", ax=ax)
    ax.set_xlabel("Severity")
    ax.set_ylabel("Number of observations")
    ax.set_title("Synthetic demonstration observations")
    st.pyplot(fig)
    plt.close(fig)

    st.subheader("Observation-level detection results")
    columns = ["observation_id", "traffic_type", "packets_per_sec", "request_rate",
               "vpn_flag", "attack_probability", "risk_score", "severity", "sal_node", "sal_mode"]
    st.dataframe(detections[columns], use_container_width=True, hide_index=True)

    st.subheader("Simulated remediation actions")
    if result["remediations"].empty:
        st.write("No remediation actions were triggered in this run.")
    else:
        st.dataframe(result["remediations"], use_container_width=True, hide_index=True)

    st.subheader("Dynamic feature selection")
    st.write(", ".join(summary["selected_features_final"]))
    st.subheader("SmartAdapt Ledger verification")
    if summary["ledger_verified"]:
        st.success(summary["ledger_message"])
    else:
        st.error(summary["ledger_message"])
    st.caption(summary["note"])
    st.download_button(
        "Download detection results CSV",
        data=detections.to_csv(index=False).encode("utf-8"),
        file_name="detection_results.csv",
        mime="text/csv"
    )
