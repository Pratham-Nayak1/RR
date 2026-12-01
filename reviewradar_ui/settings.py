"""Settings and future GitHub installation workspace."""

from __future__ import annotations

import streamlit as st

from reviewradar_github.config import GitHubConfig
from reviewradar_github.errors import GitHubAPIError
from reviewradar_github.service import GitHubService

from .components import pill


def render_settings_page(config: GitHubConfig, service: GitHubService, connection: dict[str, object] | None) -> None:
    st.markdown("<div class='eyebrow'>Workspace / settings</div>", unsafe_allow_html=True)
    st.header("Settings & GitHub installation")
    st.write("Connect a GitHub App installation with read-only access to repositories and pull requests.")

    left, right = st.columns([1.2, 1])
    with left:
        status = "Connected" if connection and connection.get("status") == "connected" else "Not connected"
        detail = "GitHub repository data can be retrieved read-only." if status == "Connected" else "No repository data is being fetched until an installation is validated."
        st.markdown(f"<div class='panel'><div class='metric-label'>GitHub App connection</div><div style='margin:.55rem 0'>{pill(status, kind='green' if status == 'Connected' else 'slate')}</div><p class='muted'>{detail}</p></div>", unsafe_allow_html=True)
        if config.installation_url():
            st.link_button("Install GitHub App", config.installation_url(), use_container_width=True)
        else:
            st.button("Install GitHub App · configure slug first", disabled=True, use_container_width=True)
    with right:
        configuration = "Configured" if config.app_configured else "Configuration required"
        missing = ", ".join(config.missing()) or "none"
        st.markdown(f"<div class='panel'><h3>GitHub App configuration</h3><p>{pill(configuration, kind='green' if config.app_configured else 'amber')}</p><p class='muted'>Missing: {missing}</p><p class='muted'>API version: {config.api_version}</p></div>", unsafe_allow_html=True)

    st.subheader("Installation validation")
    default_id = str(connection.get("installation_id")) if connection and connection.get("installation_id") else (str(config.installation_id) if config.installation_id else "")
    installation_id = st.text_input("Installation ID", value=default_id, help="The redirect normally supplies installation_id. A local environment-variable fallback is also supported.")
    if st.button("Validate installation", type="primary", disabled=not config.app_configured):
        try:
            parsed_id = int(installation_id)
            installation = service.connect(parsed_id)
            st.session_state.github_connection = {"status": "connected", "installation_id": parsed_id, "account": installation.account, "repository_selection": installation.repository_selection}
            st.success("GitHub App installation validated. Tokens remain server-side in memory.")
            st.rerun()
        except (ValueError, GitHubAPIError) as exc:
            st.session_state.github_connection = {"status": "error", "message": str(exc)}
            st.error("The GitHub App installation could not be validated. Check the installation ID and read-only permissions.")

    st.markdown("<div class='section-rule'></div>", unsafe_allow_html=True)
    st.subheader("Read-only permissions")
    st.markdown("- Repository metadata: read\n- Contents: read\n- Pull requests: read\n- Webhooks: not implemented in Phase 2")
    st.info("No comments, approvals, merges, pushes, or repository modifications are implemented. GitHub credentials are never sent to the browser or stored on disk.")
