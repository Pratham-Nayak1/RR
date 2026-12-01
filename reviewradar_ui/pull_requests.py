"""Pull request listing workspace."""

from __future__ import annotations

import streamlit as st

from .components import empty_state, safe_github_url
from .mock_data import PullRequest, Repository


STATUSES = ["All statuses", "Not analyzed", "Queued", "Analyzing", "Completed", "Partial", "Failed"]


def render_pull_requests_page(repositories: tuple[Repository, ...], pull_requests: tuple[PullRequest, ...]) -> None:
    st.caption("Workspace / pull requests")
    st.header("Pull requests")
    st.write("Review open work across the repositories in this illustrative workspace.")

    repo_options = ["All repositories", *[repo.full_name for repo in repositories]]
    selected_repo = st.session_state.get("selected_repo") or "All repositories"
    if selected_repo not in repo_options:
        selected_repo = "All repositories"
    first, second, third = st.columns([1.25, 1.5, 1])
    with first:
        repo_filter = st.selectbox("Repository", repo_options, index=repo_options.index(selected_repo))
    with second:
        query = st.text_input("Search pull requests", placeholder="Search title or number", label_visibility="collapsed")
    with third:
        status_filter = st.selectbox("Status", STATUSES, label_visibility="collapsed")

    visible = tuple(
        pr for pr in pull_requests
        if (repo_filter == "All repositories" or pr.repository == repo_filter)
        and (not query or query.lower() in pr.title.lower() or query.strip().lstrip("#") in str(pr.number))
        and (status_filter == "All statuses" or pr.status == status_filter)
    )
    is_live = bool(visible and visible[0].source == "github")
    st.caption(f"{len(visible)} open pull requests · {'GitHub data; review engine not yet connected' if is_live else 'all states are mock analysis states'}")
    if not visible:
        empty_state("No pull requests match", "Clear a filter or search for a different title or number.")
        return

    for pr in visible:
        with st.container(border=True):
            st.subheader(f"#{pr.number} · {pr.title}")
            st.caption(f"{pr.repository} · opened by {pr.author}")
            st.caption(f"Status: {pr.status}")
            st.caption(f"{pr.source_branch} → {pr.target_branch} · {pr.changed_files} files · +{pr.additions} / -{pr.deletions} · updated {pr.updated}")
        if url := safe_github_url(pr.url):
            st.link_button("Open pull request on GitHub", url)
        if st.button(f"Open review report · #{pr.number}", key=f"pr-{pr.repository}-{pr.number}", use_container_width=False):
            st.session_state.selected_pr = (pr.repository, pr.number)
            st.session_state.product_page = "Review Detail"
            st.rerun()
