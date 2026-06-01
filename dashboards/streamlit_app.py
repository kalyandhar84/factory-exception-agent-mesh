from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st


def main() -> None:
    st.set_page_config(page_title="Factory Exception Agent Mesh", layout="wide")
    st.title("Factory Exception Agent Mesh")
    triage_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("reports/triage_report.json")
    if not triage_path.exists():
        st.warning("Run factorymesh triage first or pass a triage JSON path.")
        return
    triage = json.loads(triage_path.read_text(encoding="utf-8"))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Exception", triage.get("exception_type"))
    c2.metric("Severity", triage.get("severity"))
    c3.metric("Priority", triage.get("priority_score"))
    c4.metric("Confidence", triage.get("confidence"))
    st.subheader("Summary")
    st.write(triage.get("summary"))
    st.subheader("Recommended actions")
    for action in triage.get("recommended_actions", []):
        st.write(f"* {action}")
    st.subheader("Evidence cards")
    for card in triage.get("evidence_cards", []):
        with st.expander(f"{card.get('title')} | {card.get('severity')} | {card.get('confidence')}"):
            st.write(card.get("summary"))
            st.write("Facts")
            for fact in card.get("facts", []):
                st.write(f"* {fact}")
            st.write("Recommendations")
            for rec in card.get("recommendations", []):
                st.write(f"* {rec}")
    st.subheader("A2A messages")
    st.dataframe(triage.get("a2a_messages", []), use_container_width=True)


if __name__ == "__main__":
    main()
