"""Repositories workspace."""

from __future__ import annotations

import streamlit as st

from .components import empty_state, safe_github_url
from .mock_data import Repository


def render_repositories_page(repositories: tuple[Repository, ...]) -> None:
    st.caption("Workspace / repositories")
    st.header("Repositories")
    is_live = bool(repositories and repositories[0].source == "github")
    st.write("Browse repositories accessible to the connected GitHub App installation." if is_live else "Browse illustrative repositories while GitHub is not connected.")

    left, middle, right = st.columns([1.6, .8, .8])
    with left:
        query = st.text_input("Search repositories", placeholder="Search by name or owner", label_visibility="collapsed")
    with middle:
        visibility = st.selectbox("Visibility", ["All visibility", "Public", "Private"], label_visibility="collapsed")
    with right:
        language = st.selectbox("Language", ["All languages", "Python", "JavaScript"], label_visibility="collapsed")

    filtered = tuple(repo for repo in repositories if (not query or query.lower() in repo.full_name.lower() or query.lower() in repo.description.lower()) and (visibility == "All visibility" or repo.visibility == visibility) and (language == "All languages" or repo.language == language))
    if not filtered:
        empty_state("No repositories found", "Try a different name, owner, or language filter.")
        return

    st.caption(f"{len(filtered)} {'GitHub repositories' if is_live else 'illustrative repositories'}")
    columns = st.columns(2)
    for index, repo in enumerate(filtered):
        with columns[index % 2]:
            with st.container(border=True):
                st.subheader(repo.full_name)
                st.caption(repo.description)
                st.caption(f"Visibility: {repo.visibility}")
                st.caption(f"{repo.language} · {'Open PRs available' if repo.open_prs is None else f'{repo.open_prs} open PRs'}")
                st.caption(f"Default branch {repo.default_branch} · Active {repo.last_activity}")
            if url := safe_github_url(repo.url):
                st.link_button("Open repository on GitHub", url)
            if st.button(f"View pull requests · {repo.name}", key=f"repo-{repo.full_name}", use_container_width=True):
                st.session_state.selected_repo = repo.full_name
                st.session_state.product_page = "Pull Requests"
                st.rerun()
