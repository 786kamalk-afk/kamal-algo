# src/ai/app/ui/panels/ai_explain_panel.py
import streamlit as st

def ai_explain_panel(orchestrator):
    st.subheader("🧠 AI Reasoning")

    explanation = orchestrator.get_latest_explanation()
    decision = orchestrator.get_latest_decision()

    st.write(f"**Decision:** {decision}")
    st.write(explanation)
