"""Read-only GitHub pull-request detail presentation."""

from __future__ import annotations

import streamlit as st

from reviewradar_ai import OpenRouterProvider, ProviderError, ReviewOrchestrator
from reviewradar_github.models import PullRequestDetail
from reviewradar_analysis import analyze_pull_request, analyze_pull_request_bandit, build_unified_review, sanitize_display_patch, sanitize_display_text, sanitize_display_value

from .components import safe_github_url


def render_live_review_page(detail: PullRequestDetail, service=None) -> None:
    pr = detail.pull_request
    title = sanitize_display_text(pr.title, 240) or "Untitled pull request"
    author = sanitize_display_text(pr.author, 240) or "Unknown author"
    source_branch = sanitize_display_text(pr.source_branch, 240) or "Unknown source branch"
    target_branch = sanitize_display_text(pr.target_branch, 240) or "Unknown target branch"
    state = sanitize_display_text(pr.state, 80) or "Unknown state"
    head_sha = sanitize_display_text(pr.head_sha, 120) or "Unavailable"
    if st.button("← Back to pull requests"):
        st.session_state.product_page = "Pull Requests"
        st.rerun()

    st.caption("GitHub / pull request detail")
    st.header(f"#{pr.number} · {title}")
    st.caption(f"{sanitize_display_text(pr.owner, 120) or 'Unknown owner'}/{sanitize_display_text(pr.repository, 200) or 'Unknown repository'} · {author} · {source_branch} → {target_branch}")
    st.caption(f"GitHub live · {state} · {'Draft' if pr.draft else 'Ready for review'} · head {head_sha}")
    if url := safe_github_url(pr.html_url):
        st.link_button("Open pull request on GitHub", url)

    st.divider()
    if service is None:
        st.info("Review analysis has not been run. GitHub metadata and changed files have been retrieved successfully.")
    else:
        _render_full_review_action(detail, service)
        key = f"ruff:{pr.owner}/{pr.repository}:{pr.number}:{pr.head_sha}"
        if key not in st.session_state:
            st.session_state[key] = analyze_pull_request(service, detail)
        review = st.session_state[key]
        st.subheader("Ruff analysis")
        if review.status == "completed":
            st.success("Ruff completed with no findings." if not review.findings else f"Ruff found {len(review.findings)} finding(s).")
        elif review.status == "no_supported_python":
            st.info("No supported Python files were changed in this pull request.")
        else:
            st.warning(f"Ruff analysis was not complete: {review.status}.")
        for finding in review.findings:
            location = f":{finding.start_line}" if finding.start_line else ""
            with st.expander(f"{sanitize_display_text(finding.severity, 40) or 'Unknown'} · {sanitize_display_text(finding.rule, 80) or 'Unknown rule'} · {sanitize_display_text(finding.path, 240) or 'Unknown file'}{location}"):
                st.write(sanitize_display_text(finding.message, 1_000) or "Finding message unavailable.")
                st.caption(f"Changed-line attribution: {finding.changed_line_status}")
                evidence = sanitize_display_text(finding.evidence)
                if evidence:
                    st.code(evidence, language="python")
                elif finding.evidence is not None:
                    st.caption("Source evidence unavailable for safe display.")
        bandit_key = f"bandit:{pr.owner}/{pr.repository}:{pr.number}:{pr.head_sha}"
        if bandit_key not in st.session_state:
            st.session_state[bandit_key] = analyze_pull_request_bandit(service, detail)
        bandit_review = st.session_state[bandit_key]
        unified_key = f"evidence:{pr.owner}/{pr.repository}:{pr.number}:{pr.head_sha}"
        if unified_key not in st.session_state:
            st.session_state[unified_key] = build_unified_review(detail, review, bandit_review)
        unified = st.session_state[unified_key]
        st.subheader("Bandit security analysis")
        if bandit_review.eligible_files:
            st.caption(f"Bandit coverage: {bandit_review.eligible_files} eligible · {bandit_review.attempted_files} attempted · {bandit_review.analyzed_files} successfully analyzed · {bandit_review.failed_files} failed · {bandit_review.skipped_files} skipped.")
        if bandit_review.truncated:
            st.warning("Bandit analysis is incomplete because the configured per-review file limit was reached.")
        if bandit_review.status == "completed":
            st.success("Bandit completed with no findings." if not bandit_review.findings else f"Bandit found {len(bandit_review.findings)} finding(s).")
        elif bandit_review.status == "no_supported_python":
            st.info("No supported Python files were changed for Bandit analysis.")
        else:
            st.warning(f"Bandit analysis was not complete: {bandit_review.status}.")
        for finding in bandit_review.findings:
            location = f":{finding.start_line}" if finding.start_line else ""
            with st.expander(f"{sanitize_display_text(finding.severity, 40) or 'Unknown'} · {sanitize_display_text(finding.confidence, 40) or 'Unknown'} · {sanitize_display_text(finding.test_id, 80) or 'Unknown test'} · {sanitize_display_text(finding.path, 240) or 'Unknown file'}{location}"):
                st.write(sanitize_display_text(finding.test_name, 1_000) or "Finding description unavailable.")
                evidence = sanitize_display_text(finding.evidence) or "No source evidence available."
                st.caption(f"{evidence} · Changed-line attribution: {finding.changed_line_status}")
        st.subheader("Unified evidence")
        st.caption(f"Overall analysis status: {unified.status}")
        analyzers = st.multiselect("Analyzer", ["ruff", "bandit"], default=["ruff", "bandit"], key=f"evidence-analyzer:{unified_key}")
        severities = sorted({item.severity for item in unified.findings if item.severity})
        selected_severities = st.multiselect("Severity", severities, default=severities, key=f"evidence-severity:{unified_key}")
        attributions = st.multiselect("Changed-line attribution", ["changed", "unchanged", "unknown"], default=["changed", "unchanged", "unknown"], key=f"evidence-attribution:{unified_key}")
        files = sorted({item.file_path for item in unified.findings})
        selected_files = st.multiselect("File", files, default=files, key=f"evidence-file:{unified_key}")
        visible = tuple(item for item in unified.findings if item.analyzer in analyzers and (item.severity is None or item.severity in selected_severities) and item.changed_line_status in attributions and item.file_path in selected_files)
        if unified.status == "completed" and not unified.findings:
            st.success("Both analyzers completed with no findings.")
        elif not visible and unified.status != "completed":
            st.warning("Analysis is incomplete; no findings match the selected filters.")
        for item in visible:
            location = f":{item.start_line}" if item.start_line else ""
            confidence = f" · confidence {item.confidence}" if item.confidence else ""
            with st.expander(f"{sanitize_display_text(item.analyzer, 40) or 'Unknown'} · {sanitize_display_text(item.rule_id, 80) or 'Unknown rule'} · {sanitize_display_text(item.file_path, 240) or 'Unknown file'}{location}"):
                st.write(sanitize_display_text(item.message, 1_000) or "Finding message unavailable.")
                st.caption(f"severity {item.severity or 'unknown'}{confidence} · attribution {item.changed_line_status}")
                evidence = sanitize_display_text(item.evidence)
                if evidence:
                    st.code(evidence, language="python")
                elif item.evidence is not None:
                    st.caption("Source evidence unavailable for safe display.")
    columns = st.columns(4)
    columns[0].metric("Files changed", len(detail.files))
    columns[1].metric("Additions", pr.additions if pr.additions is not None else "Unavailable")
    columns[2].metric("Deletions", pr.deletions if pr.deletions is not None else "Unavailable")
    columns[3].metric("Diff status", "Truncated" if detail.diff.truncated else "Retrieved" if detail.diff.retrieved else "Unavailable")

    with st.expander("Pull request description", expanded=bool(pr.body)):
        body, body_truncated = sanitize_display_value(pr.body, 6_000, "No pull request description was provided.")
        st.text(body)
        if body_truncated:
            st.caption("Pull request description truncated for safe display.")

    st.subheader("Changed files")
    if not detail.files:
        st.info("No changed files were returned by GitHub.")
    for changed_file in detail.files:
        filename = sanitize_display_text(changed_file.filename, 240) or "Unknown file"
        file_status = sanitize_display_text(changed_file.status, 80) or "Unknown status"
        label = f"{filename} · {file_status} · +{changed_file.additions} / -{changed_file.deletions}"
        with st.expander(label):
            if changed_file.previous_filename:
                previous_filename = sanitize_display_text(changed_file.previous_filename, 240) or "Unknown file"
                st.caption(f"Renamed from `{previous_filename}`")
            if changed_file.patch:
                display_patch, patch_truncated = sanitize_display_patch(changed_file.patch)
                st.code(display_patch, language="diff")
                if patch_truncated:
                    st.warning("The displayed patch was redacted and truncated for safe presentation.")
            else:
                st.warning("GitHub did not provide a patch for this file. It may be binary, too large, or otherwise unavailable.")
            links = [safe_github_url(link) for link in (changed_file.blob_url, changed_file.raw_url) if link]
            links = [sanitize_display_text(link, 500) for link in links if link]
            if links:
                st.caption(" · ".join(links))

    st.subheader("Diff retrieval")
    if detail.diff.truncated:
        st.warning("The raw diff was retrieved but truncated at the configured safety limit.")
    elif detail.diff.retrieved:
        st.caption("The raw pull-request diff was retrieved within the configured safety limit.")
    else:
        st.warning("The raw pull-request diff was unavailable.")


def _render_full_review_action(detail: PullRequestDetail, service: object) -> None:
    review_key = f"orchestrated:{detail.pull_request.owner}/{detail.pull_request.repository}:{detail.pull_request.number}:{detail.pull_request.head_sha}"
    st.subheader("End-to-end review")
    st.caption("Runs the verified snapshot, Ruff, Bandit, and both role-separated AI reviewers.")
    if st.button("Start review", key=f"start-review:{review_key}", type="primary"):
        try:
            provider = OpenRouterProvider.from_env()
        except ProviderError:
            provider = None
        with st.spinner("Reviewing the selected pull request…"):
            st.session_state[review_key] = ReviewOrchestrator(service, provider).run(detail.pull_request.owner, detail.pull_request.repository, detail.pull_request.number)
    result = st.session_state.get(review_key)
    if result is None:
        st.info("Choose Start review when the selected head commit is ready to analyze.")
        return
    if result.status == "completed":
        st.success("Review completed.")
    elif result.status == "partial":
        st.warning("Analysis is incomplete; valid findings are preserved below.")
    else:
        st.error("Review could not be completed.")
    for stage in result.stages:
        message = f" — {stage.message}" if stage.message else ""
        st.caption(f"{stage.name}: {stage.status}{message}")
    if result.ai_review is None:
        return
    st.subheader("AI review findings")
    if not result.ai_review.findings:
        st.info("No verified AI findings were returned.")
    for item in result.ai_review.findings:
        finding = item.finding
        with st.expander(f"{finding.severity.value} · {finding.file_path}:{finding.start_line} · {finding.title}"):
            st.write(sanitize_display_text(finding.description, 1_000) or "Finding description unavailable.")
            st.caption(f"Source: {finding.category} · Verification: {item.status.value} · Reviewer: {finding.finding_id}")
            if finding.evidence:
                st.code(sanitize_display_text(finding.evidence) or "", language="python")
    if result.ai_review.rejected:
        st.warning(f"{len(result.ai_review.rejected)} AI finding(s) were rejected during verification.")
