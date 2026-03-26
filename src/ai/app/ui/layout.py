# src/ai/app/ui/layout.py
import streamlit as st
from ai.app.ui.panels.top_bar import top_bar
from ai.app.ui.panels.watchlist import watchlist
from ai.app.ui.panels.chart_panel import chart_panel
from ai.app.ui.panels.ai_explain_panel import ai_explain_panel
from ai.app.ui.panels.performance_stub import performance_stub

def render_layout(orchestrator):
    top_bar(orchestrator)

    col1, col2 = st.columns([1, 3])
    with col1:
        watchlist(orchestrator)

    with col2:
        chart_panel(orchestrator)

    col3, col4 = st.columns([1, 2])
    with col3:
        ai_explain_panel(orchestrator)
    with col4:
        performance_stub()
