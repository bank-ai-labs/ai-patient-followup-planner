import os
from typing import Optional

import streamlit as st
from openai import OpenAI


OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")


def get_api_key() -> Optional[str]:
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        return api_key

    try:
        return st.secrets.get("OPENAI_API_KEY")
    except Exception:
        return None


def ask_openai(prompt: str) -> str:
    api_key = get_api_key()
    if not api_key:
        st.error("Please set OPENAI_API_KEY in your environment variable or Streamlit secrets.")
        st.stop()

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You create patient-friendly follow-up planning materials from clinician-provided notes. "
                    "You do not prescribe or replace clinician instructions. Preserve uncertainty."
                ),
            },
            {"role": "user", "content": prompt},
        ],
    )
    return response.choices[0].message.content


st.set_page_config(
    page_title="AI Patient Follow-up Planner",
    page_icon="FOLLOW",
    layout="centered",
)

st.title("AI Patient Follow-up Planner")
st.write("Convert visit notes into a clear follow-up plan, reminders, and patient questions.")
st.warning("Educational use only. Not medical advice. Follow clinician instructions.")

visit_note = st.text_area(
    "Paste visit note, discharge instructions, or care plan",
    height=320,
    placeholder="Example: Follow up in 2 weeks. Repeat CBC. Continue current medication. Return if fever or worsening pain...",
)

if st.button("Create Follow-up Plan"):
    if not visit_note.strip():
        st.error("Please paste a note or care plan.")
    else:
        prompt = f"""
Create a patient-friendly follow-up plan from this medical note.

Note:
{visit_note}

Format:
# Patient Follow-up Plan

## Next Appointments

## Tests or Labs to Complete

## Medicines or Care Instructions Mentioned

## Warning Signs

## Daily/Weekly Checklist

## Questions to Ask at Follow-up

## What Is Not Specified

Keep it concise. Do not add instructions that are not supported by the note.
"""
        with st.spinner("Creating follow-up plan..."):
            try:
                st.markdown(ask_openai(prompt))
            except Exception as exc:
                st.error(f"OpenAI request failed: {exc}")
