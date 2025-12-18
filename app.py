import streamlit as st
import pandas as pd

from src.classifier import ZeroShotClassifier
from src.categories import DEFAULT_LABELS, infer_priority

st.set_page_config(page_title="AI Bug Triage Classifier", page_icon="🐛", layout="centered")
st.title("🐛 AI Bug Triage Classifier")
st.caption("Zero-shot NLP for faster, consistent bug triage")

@st.cache_resource
def get_classifier():
    return ZeroShotClassifier()

with st.sidebar:
    st.header("Settings")
    multi_label = st.checkbox("Allow multi-label classification", value=True)
    hypothesis_template = st.text_input(
        "Hypothesis template",
        value="This issue is related to {}.",
        help="How labels are framed to the model",
    )
    top_k = st.number_input("Top-K labels", min_value=1, max_value=10, value=3, step=1)
    threshold = st.slider("Confidence threshold", min_value=0.0, max_value=1.0, value=0.5, step=0.05)

bug_text = st.text_area(
    "Bug Description",
    placeholder="Describe the issue. Example: 'App crashes when uploading images larger than 5MB after latest release.'",
    height=180,
)

labels = st.multiselect(
    "Candidate Categories",
    options=DEFAULT_LABELS,
    default=DEFAULT_LABELS,
    help="Select or customize labels to classify against",
)

classify = st.button("Classify")

if classify:
    if not bug_text.strip():
        st.error("Please enter a bug description.")
        st.stop()
    if not labels:
        st.error("Please select at least one category label.")
        st.stop()

    clf = get_classifier()
    with st.spinner("Running zero-shot classification..."):
        result = clf.classify(
            bug_text,
            candidate_labels=labels,
            hypothesis_template=hypothesis_template,
            multi_label=multi_label,
        )

    df = pd.DataFrame({"label": result["labels"], "confidence": result["scores"]})
    df = df.sort_values("confidence", ascending=False).reset_index(drop=True)

    st.subheader("Results")
    st.dataframe(df, use_container_width=True)

    # Show top-k labels with scores
    topk_df = df.head(top_k)
    st.markdown("**Top-K Labels**")
    st.table(topk_df)

    # Show labels above threshold
    above_threshold_df = df[df["confidence"] >= threshold]
    st.markdown(f"**Labels ≥ {threshold:.2f}**")
    st.table(above_threshold_df)

    suggested_priority = infer_priority(
        bug_text,
        top_labels=df["label"].tolist(),
        top_scores=df["confidence"].tolist(),
    )

    st.markdown("---")
    st.subheader("Recommendation")
    st.write(f"Suggested Priority: **{suggested_priority}**")
    if len(df):
        st.write(f"Most likely category: **{df.iloc[0]['label']}**")

    with st.expander("Raw Model Output"):
        st.json(result)
