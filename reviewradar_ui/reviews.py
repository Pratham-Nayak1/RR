"""Pull request review report workspace."""

from __future__ import annotations

import streamlit as st

from .components import metric_card, pill
from .mock_data import PullRequest, Repository, Review, review_for


def _selected_pr(pull_requests: tuple[PullRequest, ...]) -> PullRequest | None:
    selected = st.session_state.get("selected_pr")
    for pr in pull_requests:
        if selected == (pr.repository, pr.number):
            return pr
    return None


def _finding_counts(review: Review) -> dict[str, int]:
    counts = {severity: 0 for severity in ("Critical", "High", "Medium", "Low", "Informational")}
    for finding in review.findings:
        counts[finding.severity] = counts.get(finding.severity, 0) + 1
    return counts


def render_review_page(repositories: tuple[Repository, ...], pull_requests: tuple[PullRequest, ...], reviews: tuple[Review, ...]) -> None:
    pr = _selected_pr(pull_requests)
    if pr is None:
        st.warning("Choose a pull request before opening a report.")
        if st.button("Back to pull requests"):
            st.session_state.product_page = "Pull Requests"
            st.rerun()
        return

    review = review_for(pr, reviews)
    if st.button("← Back to pull requests"):
        st.session_state.product_page = "Pull Requests"
        st.rerun()

    st.markdown("<div class='eyebrow'>Review report / DEMO MODE</div>", unsafe_allow_html=True)
    st.header(f"#{pr.number} · {pr.title}")
    st.markdown(f"<div class='page-subtitle'>{pr.repository} · {pr.author} · {pr.source_branch} → {pr.target_branch}</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='meta-row'>Head commit <code>{pr.head_sha}</code> · analyzed {review.analyzed_at} · {pill(review.status)}</div>", unsafe_allow_html=True)
    st.info("Demo provenance: deterministic local fixture. Findings are examples and are not results from GitHub or OpenRouter.")

    if review.source_files:
        st.subheader("Demo source snapshot")
        for path, source in review.source_files:
            with st.expander(path):
                st.code(source, language="python")
    if review.diff:
        with st.expander("Demo pull-request diff"):
            st.code(review.diff, language="diff")

    st.markdown("<div class='section-rule'></div>", unsafe_allow_html=True)
    st.subheader("Finding summary")
    counts = _finding_counts(review)
    metrics = st.columns(5)
    for column, severity in zip(metrics, counts):
        with column:
            metric_card(severity, str(counts[severity]))

    st.subheader("Findings")
    if not review.findings:
        if review.status == "Failed":
            st.error("Analysis failed before all checks completed. This is not a clean-review result.")
        elif review.status == "Not analyzed":
            st.info("Analysis has not run yet. No findings can be inferred.")
        else:
            st.success("No actionable findings were detected by the completed checks. This does not prove the PR is defect-free.")
    else:
        categories = ("Bug and Security", "Architecture and Maintainability", "Static Analysis")
        for category in categories:
            category_findings = [finding for finding in review.findings if finding.category == category]
            if not category_findings:
                continue
            st.markdown(f"### {category}")
            for index, finding in enumerate(category_findings):
                with st.expander(f"{finding.title} · {finding.path}:{finding.lines}", expanded=index == 0):
                    st.markdown(f"<div class='finding-head'><div>{pill(finding.severity)} &nbsp; {pill(finding.verification)} &nbsp; <span class='muted'>Confidence: {finding.confidence}</span></div><div class='muted'>{finding.source}</div></div>", unsafe_allow_html=True)
                    st.markdown(f"<div class='finding-label'>Evidence</div><div class='evidence'>{finding.evidence}</div>", unsafe_allow_html=True)
                    left, right = st.columns(2)
                    with left:
                        st.markdown(f"**What is happening**  \n{finding.explanation}")
                        st.markdown(f"**Why it matters**  \n{finding.impact}")
                    with right:
                        st.markdown(f"**Suggested fix**  \n{finding.suggested_fix}")
                        st.markdown(f"**Suggested test**  \n{finding.suggested_test}")
                    st.caption(f"Location: `{finding.path}` · lines `{finding.lines}` · verification is illustrative and has not been performed by this prototype.")

    st.markdown("<div class='section-rule'></div>", unsafe_allow_html=True)
    st.subheader("Analysis limitations")
    if review.skipped_files:
        st.markdown("**Skipped files**")
        st.write(" · ".join(f"`{path}`" for path in review.skipped_files))
    for limitation in review.limitations:
        st.markdown(f"- {limitation}")
    st.caption("The prototype distinguishes completed, partial, failed, and not-analyzed states. No finding is evidence that a real repository was inspected.")
