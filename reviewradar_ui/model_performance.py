"""Model Performance page - Metrics, charts, and per-category table."""

from __future__ import annotations

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np

from .components import metric_card, section_rule


def _generate_mock_pr_curve() -> tuple[list[float], list[float]]:
    """Generate mock Precision-Recall curve data."""
    recall = np.linspace(0, 1, 20)
    precision = 1.0 - 0.5 * recall**1.5 + 0.1 * np.random.rand(20)
    precision = np.clip(precision, 0, 1)
    return recall.tolist(), precision.tolist()


def _generate_mock_confusion_matrix() -> np.ndarray:
    """Generate mock confusion matrix data."""
    return np.array([
        [85, 8, 3, 2, 2],
        [12, 78, 6, 3, 1],
        [5, 7, 92, 4, 2],
        [3, 2, 5, 88, 2],
        [2, 1, 2, 3, 92],
    ])


def _get_category_metrics() -> pd.DataFrame:
    """Get mock per-category metrics table."""
    return pd.DataFrame({
        "Category": ["Bug & Security", "Architecture", "Static Analysis", "Performance", "Dependencies"],
        "Precision": [0.94, 0.88, 0.96, 0.82, 0.91],
        "Recall": [0.89, 0.85, 0.92, 0.78, 0.87],
        "F1 Score": [0.91, 0.86, 0.94, 0.80, 0.89],
        "Count": [156, 203, 412, 87, 124],
    })


def render_model_performance_page() -> None:
    """Render the Model Performance page with metric cards, charts, and per-category table."""
    # 4 Metric cards at top
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        metric_card("Precision", "0.92", icon="🎯", trend="+0.03")
    with col2:
        metric_card("Recall", "0.87", icon="🔍", trend="+0.02")
    with col3:
        metric_card("F1 Score", "0.94", icon="⚖️", trend="+0.04")
    with col4:
        metric_card("Accuracy", "0.89", icon="📊", trend="+0.01")

    section_rule()

    # Two charts side by side
    st.markdown(
        """
        <h2 style="font-size: var(--rr-text-xl); font-weight: 600; color: var(--rr-text); margin-bottom: var(--rr-space-4);">
            Model Evaluation Charts
        </h2>
        """,
        unsafe_allow_html=True,
    )

    chart_col1, chart_col2 = st.columns(2)

    # PR Curve
    with chart_col1:
        st.markdown(
            """
            <h3 style="font-size: var(--rr-text-lg); font-weight: 600; color: var(--rr-text); margin-bottom: var(--rr-space-3);">
                Precision-Recall Curve
            </h3>
            """,
            unsafe_allow_html=True,
        )

        recall, precision = _generate_mock_pr_curve()

        fig_pr = go.Figure()
        fig_pr.add_trace(go.Scatter(
            x=recall,
            y=precision,
            mode='lines+markers',
            name='PR Curve',
            line=dict(color='#58A6FF', width=2),
            marker=dict(size=6, color='#58A6FF'),
            fill='tozeroy',
            fillcolor='rgba(88, 166, 255, 0.1)',
        ))

        fig_pr.update_layout(
            plot_bgcolor='#0D1117',
            paper_bgcolor='#0D1117',
            font=dict(family='Inter, sans-serif', color='#E6EDF3', size=12),
            xaxis=dict(
                title='Recall',
                gridcolor='#30363D',
                zerolinecolor='#30363D',
                range=[0, 1],
            ),
            yaxis=dict(
                title='Precision',
                gridcolor='#30363D',
                zerolinecolor='#30363D',
                range=[0, 1.05],
            ),
            margin=dict(l=50, r=30, t=30, b=50),
            height=350,
            showlegend=False,
        )

        st.plotly_chart(fig_pr, use_container_width=True, config={'displayModeBar': False})

    # Confusion Matrix
    with chart_col2:
        st.markdown(
            """
            <h3 style="font-size: var(--rr-text-lg); font-weight: 600; color: var(--rr-text); margin-bottom: var(--rr-space-3);">
                Confusion Matrix
            </h3>
            """,
            unsafe_allow_html=True,
        )

        cm = _generate_mock_confusion_matrix()
        labels = ["Bug & Sec", "Arch", "Static", "Perf", "Deps"]

        fig_cm = go.Figure(data=go.Heatmap(
            z=cm,
            x=labels,
            y=labels,
            colorscale=[[0, '#161B22'], [0.5, '#58A6FF'], [1, '#79C0FF']],
            showscale=True,
            colorbar=dict(
                thickness=15,
                len=0.7,
                bgcolor='#161B22',
                tickfont=dict(color='#8B949E', size=10),
            ),
            text=cm,
            texttemplate='%{text}',
            textfont=dict(color='#E6EDF3', size=11),
            hoverongaps=False,
        ))

        fig_cm.update_layout(
            plot_bgcolor='#0D1117',
            paper_bgcolor='#0D1117',
            font=dict(family='Inter, sans-serif', color='#E6EDF3', size=12),
            xaxis=dict(
                title='Predicted',
                gridcolor='#30363D',
                zerolinecolor='#30363D',
                side='bottom',
            ),
            yaxis=dict(
                title='Actual',
                gridcolor='#30363D',
                zerolinecolor='#30363D',
                autorange='reversed',
            ),
            margin=dict(l=60, r=50, t=30, b=50),
            height=350,
        )

        st.plotly_chart(fig_cm, use_container_width=True, config={'displayModeBar': False})

    section_rule()

    # Per-category sortable table
    st.markdown(
        """
        <h2 style="font-size: var(--rr-text-xl); font-weight: 600; color: var(--rr-text); margin-bottom: var(--rr-space-4);">
            Per-Category Metrics
        </h2>
        """,
        unsafe_allow_html=True,
    )

    df = _get_category_metrics()

    # Format the dataframe for display
    display_df = df.copy()
    display_df["Precision"] = display_df["Precision"].apply(lambda x: f"{x:.2f}")
    display_df["Recall"] = display_df["Recall"].apply(lambda x: f"{x:.2f}")
    display_df["F1 Score"] = display_df["F1 Score"].apply(lambda x: f"{x:.2f}")

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Category": st.column_config.TextColumn("Category", width="medium"),
            "Precision": st.column_config.TextColumn("Precision", width="small"),
            "Recall": st.column_config.TextColumn("Recall", width="small"),
            "F1 Score": st.column_config.TextColumn("F1", width="small"),
            "Count": st.column_config.NumberColumn("Count", width="small", format="%d"),
        },
    )

    st.caption("Mock data for demonstration. Metrics are illustrative and not from a live benchmark run.")