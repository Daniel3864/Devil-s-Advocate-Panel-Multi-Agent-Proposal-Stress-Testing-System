import json
from pathlib import Path
import streamlit as st

from orchestrator import run_panel
from prompts import ADVOCATE_PROMPTS

st.set_page_config(
    page_title="Automated Devil's Advocate Panel",
    page_icon="⚖️",
    layout="wide",
)

SEVERITY_COLORS = {
    "High": "🔴 High",
    "Medium": "🟠 Medium",
    "Low": "🟢 Low",
}

VERDICT_STYLES = {
    "Proceed": "success",
    "Refine Before Building": "warning",
    "High Risk - Validate First": "error",
}


@st.cache_data
def load_samples() -> dict:
    sample_path = Path(__file__).parent / "sample_ideas.json"
    if sample_path.exists():
        return json.loads(sample_path.read_text(encoding="utf-8"))
    return {}


st.title("⚖️ Automated Devil's Advocate Panel")
st.caption("Stress-test proposals through parallel adversarial AI critics before building.")

samples = load_samples()

with st.sidebar:
    st.header("Panel Configuration")
    preset_choice = st.selectbox(
        "Load Sample Idea (Optional)",
        ["Custom Input"] + list(samples.keys()),
    )

    default_domain = (
        samples[preset_choice]["domain"]
        if preset_choice != "Custom Input"
        else "Software / AI Product"
    )
    default_proposal = (
        samples[preset_choice]["proposal"] if preset_choice != "Custom Input" else ""
    )

    domain = st.text_input("Domain / Context", value=default_domain)
    strictness = st.select_slider(
        "Critique Strictness",
        options=["Balanced", "Tough", "Brutal"],
        value="Tough",
    )
    selected_roles = st.multiselect(
        "Active Advocates",
        options=list(ADVOCATE_PROMPTS.keys()),
        default=list(ADVOCATE_PROMPTS.keys()),
    )

proposal_input = st.text_area(
    "Enter your project idea, architecture choice, or decision proposal:",
    value=default_proposal,
    height=150,
    placeholder="Describe what you want to build, target users, budget/timeline, and key goals...",
)

if st.button("Convene Devil's Advocate Panel", type="primary", use_container_width=True):
    if not proposal_input.strip():
        st.warning("Please enter a proposal or select a sample idea first.")
    elif not selected_roles:
        st.warning("Select at least one advocate in the sidebar.")
    else:
        with st.spinner("Extracting brief and convening advocates in parallel..."):
            try:
                result = run_panel(
                    raw_proposal=proposal_input.strip(),
                    domain=domain.strip(),
                    selected_roles=selected_roles,
                    strictness=strictness,
                )
            except Exception as exc:
                st.error(f"Panel execution failed: {exc}")
                st.stop()

        brief = result["brief"]
        memos = result["memos"]
        verdict = result["verdict"]

        # 1. Final Chair Verdict Banner
        st.divider()
        st.subheader("1. Panel Chair Verdict")
        banner_fn = getattr(st, VERDICT_STYLES.get(verdict.verdict, "info"))
        banner_fn(f"**Verdict: {verdict.verdict}** — {verdict.summary}")

        col_risks, col_verify = st.columns(2)
        with col_risks:
            st.markdown("**Top Ranked Risks**")
            for idx, risk in enumerate(verdict.top_risks, start=1):
                st.markdown(f"{idx}. {risk}")
        with col_verify:
            st.markdown("**Must Verify First**")
            for item in verdict.must_verify_first:
                st.markdown(f"- [ ] {item}")

        # 2. Individual Advocate Memos
        st.divider()
        st.subheader("2. Advocate Critiques")
        cols = st.columns(2)
        for idx, memo in enumerate(memos):
            with cols[idx % 2]:
                with st.container(border=True):
                    st.markdown(f"### {memo.role}")
                    st.markdown(
                        f"**Stance:** `{memo.stance}` &nbsp;|&nbsp; "
                        f"**Severity:** {SEVERITY_COLORS.get(memo.severity, memo.severity)}"
                    )
                    st.markdown(f"**Primary Objection:** {memo.primary_objection}")
                    st.markdown(f"**Hidden Assumption:** {memo.hidden_assumption}")
                    st.info(f"**Falsification Test:** {memo.falsification_test}")

        # 3. Extracted Brief (Inspectable Audit Trail)
        st.divider()
        with st.expander("3. View Normalized Proposal Brief"):
            st.markdown(f"**Core Claim:** {brief.claim}")
            st.markdown(f"**Target User:** {brief.target_user}")
            st.markdown("**Key Assumptions:**")
            for a in brief.key_assumptions:
                st.markdown(f"- {a}")
            if brief.constraints:
                st.markdown("**Constraints:** " + ", ".join(brief.constraints))
            if brief.success_criteria:
                st.markdown("**Success Criteria:** " + ", ".join(brief.success_criteria))