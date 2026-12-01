"""Recent review history workspace."""

from __future__ import annotations

import streamlit as st

from .components import empty_state, pill
from .mock_data import PullRequest, Repository, Review


def render_history_page(repositories: tuple[Repository, ...], pull_requests: tuple[PullRequest, ...], reviews: tuple[Review, ...]) -> None:
    st.markdown("<div class='eyebrow'>Workspace / recent reviews</div>", unsafe_allow_html=True)
    st.header("Recent reviews")
    st.write("A compact history of illustrative review runs. Persistence will arrive in a later phase.")

    first, second = st.columns([1.4, 1])
    with first:
        repo_filter = st.selectbox("Repository", ["All repositories", *[repo.full_name for repo in repositories]], key="history_repo")
    with second:
        status_filter = st.selectbox("Status", ["All statuses", "Completed", "Partial", "Failed", "Not analyzed"], key="history_status")

    visible = tuple(review for review in reviews if (repo_filter == "All repositories" or review.repository == repo_filter) and (status_filter == "All statuses" or review.status == status_filter))
    if not visible:
        empty_state("No recent reviews", "Completed or partial review history will appear here once analysis is connected.")
        return

    for review in visible:
        finding_count = len(review.findings)
        st.markdown(f"<div class='pr-card'><div class='finding-head'><div><div class='pr-title'>#{review.pr_number} · {review.title}</div><div class='repo-owner'>{review.repository} · {review.analyzed_at}</div></div><div>{pill(review.status)}</div></div><div class='meta-row'>{finding_count} finding{'s' if finding_count != 1 else ''} · {len(review.skipped_files)} skipped files</div></div>", unsafe_allow_html=True)
        if st.button(f"Open report · #{review.pr_number}", key=f"history-{review.repository}-{review.pr_number}"):
            st.session_state.selected_pr = (review.repository, review.pr_number)
            st.session_state.product_page = "Review Detail"
            st.rerun()
