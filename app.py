import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from io import StringIO

from src.classifier import ZeroShotClassifier
from src.categories import DEFAULT_LABELS, infer_priority
from src.severity import estimate_severity
from src.sentiment import SentimentAnalyzer
from src.similarity import SimilarityDetector
from src.assignment import suggest_assignment, format_assignment

st.set_page_config(page_title="AI Bug Triage Classifier", page_icon="🐛", layout="wide")

# Initialize session state for history
if 'history' not in st.session_state:
    st.session_state.history = []

st.title("🐛 AI Bug Triage Classifier Pro")
st.caption("Advanced zero-shot NLP with duplicate detection, severity analysis, and team suggestions")

@st.cache_resource
def get_classifier():
    return ZeroShotClassifier()

@st.cache_resource
def get_sentiment_analyzer():
    return SentimentAnalyzer()

@st.cache_resource
def get_similarity_detector():
    return SimilarityDetector()

with st.sidebar:
    st.header("⚙️ Settings")
    
    mode = st.radio("Mode", ["Single Bug", "Batch Upload", "Analytics Dashboard"])
    
    st.divider()
    st.subheader("Classification")
    multi_label = st.checkbox("Allow multi-label classification", value=True)
    hypothesis_template = st.text_input(
        "Hypothesis template",
        value="This issue is related to {}.",
        help="How labels are framed to the model",
    )
    top_k = st.number_input("Top-K labels", min_value=1, max_value=10, value=3, step=1)
    threshold = st.slider("Confidence threshold", min_value=0.0, max_value=1.0, value=0.5, step=0.05)
    
    st.divider()
    st.subheader("Advanced Features")
    enable_sentiment = st.checkbox("Sentiment analysis", value=True, help="Detect urgency and frustration")
    enable_similarity = st.checkbox("Duplicate detection", value=True, help="Find similar bugs")
    enable_assignment = st.checkbox("Team suggestions", value=True, help="Suggest team assignments")
    
    if enable_similarity:
        similarity_threshold = st.slider("Similarity threshold", 0.0, 1.0, 0.7, 0.05)

if mode == "Single Bug":
    # SINGLE BUG MODE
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

    classify = st.button("🔍 Classify Bug", type="primary")

    if classify:
        if not bug_text.strip():
            st.error("Please enter a bug description.")
            st.stop()
        if not labels:
            st.error("Please select at least one category label.")
            st.stop()

        clf = get_classifier()
        
        with st.spinner("Running AI analysis..."):
            # Classification
            result = clf.classify(
                bug_text,
                candidate_labels=labels,
                hypothesis_template=hypothesis_template,
                multi_label=multi_label,
            )

            df = pd.DataFrame({"label": result["labels"], "confidence": result["scores"]})
            df = df.sort_values("confidence", ascending=False).reset_index(drop=True)
            
            top_labels = df["label"].tolist()
            top_scores = df["confidence"].tolist()
            
            # Priority
            suggested_priority = infer_priority(bug_text, top_labels, top_scores)
            
            # Severity
            severity = estimate_severity(
                bug_text,
                top_label=top_labels[0] if top_labels else None,
                top_confidence=top_scores[0] if top_scores else 0.0,
                priority=suggested_priority
            )
            
            # Sentiment (optional)
            sentiment_result = None
            if enable_sentiment:
                sentiment_analyzer = get_sentiment_analyzer()
                sentiment_result = sentiment_analyzer.analyze(bug_text)
            
            # Similarity (optional)
            similar_bugs = []
            if enable_similarity and st.session_state.history:
                similarity_detector = get_similarity_detector()
                corpus_texts = [h['text'] for h in st.session_state.history]
                corpus_ids = [h['id'] for h in st.session_state.history]
                similar_bugs = similarity_detector.find_similar(
                    bug_text,
                    corpus_texts,
                    corpus_ids,
                    top_k=3,
                    threshold=similarity_threshold
                )
            
            # Assignment (optional)
            assignment = None
            if enable_assignment:
                assignment = suggest_assignment(top_labels, top_scores, suggested_priority, severity)
        
        # Display results in columns
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Priority", suggested_priority, help="Urgency level")
        with col2:
            st.metric("Severity", severity, help="Impact assessment")
        with col3:
            if top_labels:
                st.metric("Top Category", top_labels[0], help="Most likely category")
        with col4:
            if top_scores:
                st.metric("Confidence", f"{top_scores[0]:.2%}", help="Classification confidence")
        
        st.markdown("---")
        
        # Sentiment alert
        if sentiment_result:
            if sentiment_result.get('is_urgent'):
                st.warning("⚠️ **Urgent tone detected** - This issue may require immediate attention")
            if sentiment_result.get('is_frustrated'):
                st.error("😤 **User frustration detected** - Consider prioritizing for customer satisfaction")
        
        # Results tabs
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Classification", "🔍 Duplicates", "👥 Assignment", "📈 Details"])
        
        with tab1:
            st.subheader("Category Predictions")
            
            # Visualization
            fig = px.bar(
                df.head(top_k),
                x='confidence',
                y='label',
                orientation='h',
                labels={'confidence': 'Confidence Score', 'label': 'Category'},
                color='confidence',
                color_continuous_scale='blues'
            )
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
            
            # Tables
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown(f"**Top-{top_k} Labels**")
                st.dataframe(df.head(top_k), use_container_width=True)
            with col_b:
                above_threshold_df = df[df["confidence"] >= threshold]
                st.markdown(f"**Labels ≥ {threshold:.2f}**")
                if len(above_threshold_df) > 0:
                    st.dataframe(above_threshold_df, use_container_width=True)
                else:
                    st.info("No labels above threshold")
        
        with tab2:
            st.subheader("Similar Bugs (Potential Duplicates)")
            if not enable_similarity:
                st.info("Enable duplicate detection in sidebar settings")
            elif not st.session_state.history:
                st.info("No historical bugs to compare against. Submit more bugs to enable duplicate detection.")
            elif similar_bugs:
                for i, bug in enumerate(similar_bugs, 1):
                    with st.expander(f"#{bug['id']} - Similarity: {bug['similarity']:.2%}"):
                        st.text(bug['text'][:300] + ('...' if len(bug['text']) > 300 else ''))
            else:
                st.success("✅ No similar bugs found - this appears to be a new issue")
        
        with tab3:
            st.subheader("Team Assignment Suggestions")
            if not enable_assignment:
                st.info("Enable team suggestions in sidebar settings")
            elif assignment:
                st.markdown(f"**Recommended Assignment:** {format_assignment(assignment)}")
                st.write(f"**Primary Team:** {assignment['primary_team']}")
                if assignment.get('secondary_teams'):
                    st.write(f"**CC:** {', '.join(assignment['secondary_teams'])}")
                if assignment.get('escalate_to'):
                    st.warning(f"**⬆️ Escalate to:** {', '.join(assignment['escalate_to'])}")
                st.caption(f"Assignment confidence: {assignment['confidence']:.2%}")
        
        with tab4:
            col_x, col_y = st.columns(2)
            with col_x:
                if sentiment_result:
                    st.markdown("**Sentiment Analysis**")
                    st.json({
                        "sentiment": sentiment_result['sentiment'],
                        "confidence": f"{sentiment_result['sentiment_score']:.2%}",
                        "is_urgent": sentiment_result['is_urgent'],
                        "is_frustrated": sentiment_result['is_frustrated'],
                        "urgency_indicators": sentiment_result['urgency_indicators'],
                        "exclamations": sentiment_result['exclamation_count']
                    })
            with col_y:
                st.markdown("**Raw Classification**")
                st.json(result)
        
        # Save to history
        st.session_state.history.append({
            'id': len(st.session_state.history) + 1,
            'text': bug_text,
            'category': top_labels[0] if top_labels else 'Unknown',
            'confidence': top_scores[0] if top_scores else 0.0,
            'priority': suggested_priority,
            'severity': severity
        })

elif mode == "Batch Upload":
    # BATCH UPLOAD MODE
    st.subheader("📤 Batch Bug Upload")
    st.write("Upload a CSV file with bug descriptions for batch processing")
    
    uploaded_file = st.file_uploader("Choose a CSV file", type=['csv'])
    
    if uploaded_file:
        try:
            df_upload = pd.read_csv(uploaded_file)
            st.success(f"✅ Loaded {len(df_upload)} rows")
            st.dataframe(df_upload.head(), use_container_width=True)
            
            required_col = st.selectbox("Select description column", df_upload.columns.tolist())
            id_col = st.selectbox("Select ID column (optional)", ['None'] + df_upload.columns.tolist())
            
            if st.button("🚀 Process Batch", type="primary"):
                from batch_triage import triage_dataframe
                
                # Prepare dataframe
                df_process = df_upload.copy()
                df_process['description'] = df_process[required_col]
                if id_col != 'None':
                    df_process['id'] = df_process[id_col]
                else:
                    df_process['id'] = range(1, len(df_process) + 1)
                
                with st.spinner("Processing bugs..."):
                    results = triage_dataframe(df_process, topk=top_k, threshold=threshold, labels=labels)
                
                st.success(f"✅ Processed {len(results)} bugs")
                st.dataframe(results, use_container_width=True)
                
                # Download button
                csv = results.to_csv(index=False)
                st.download_button(
                    label="⬇️ Download Results",
                    data=csv,
                    file_name="triaged_bugs.csv",
                    mime="text/csv"
                )
                
        except Exception as e:
            st.error(f"Error processing file: {str(e)}")
    else:
        st.info("Upload a CSV file to get started. File should contain bug descriptions.")
        st.markdown("**Expected format:**")
        sample_df = pd.DataFrame({
            'id': [1, 2, 3],
            'description': [
                'App crashes on upload',
                'Slow performance during checkout',
                'SQL injection vulnerability in login'
            ]
        })
        st.dataframe(sample_df, use_container_width=True)

elif mode == "Analytics Dashboard":
    # ANALYTICS DASHBOARD
    st.subheader("📊 Classification Analytics")
    
    if not st.session_state.history:
        st.info("No bugs classified yet. Process some bugs to see analytics.")
    else:
        history_df = pd.DataFrame(st.session_state.history)
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Bugs", len(history_df))
        with col2:
            high_count = len(history_df[history_df['priority'] == 'High'])
            st.metric("High Priority", high_count)
        with col3:
            critical_count = len(history_df[history_df['severity'] == 'Critical'])
            st.metric("Critical Severity", critical_count)
        with col4:
            avg_conf = history_df['confidence'].mean()
            st.metric("Avg Confidence", f"{avg_conf:.2%}")
        
        st.markdown("---")
        
        # Visualizations
        col_a, col_b = st.columns(2)
        
        with col_a:
            st.markdown("**Category Distribution**")
            category_counts = history_df['category'].value_counts()
            fig1 = px.pie(values=category_counts.values, names=category_counts.index, hole=0.4)
            st.plotly_chart(fig1, use_container_width=True)
        
        with col_b:
            st.markdown("**Priority Breakdown**")
            priority_counts = history_df['priority'].value_counts()
            fig2 = px.bar(x=priority_counts.index, y=priority_counts.values, 
                         labels={'x': 'Priority', 'y': 'Count'},
                         color=priority_counts.index,
                         color_discrete_map={'High': 'red', 'Medium': 'orange', 'Low': 'green'})
            st.plotly_chart(fig2, use_container_width=True)
        
        st.markdown("**Recent Classifications**")
        st.dataframe(history_df.tail(10).sort_values('id', ascending=False), use_container_width=True)
        
        # Download history
        csv_history = history_df.to_csv(index=False)
        st.download_button(
            label="⬇️ Download Full History",
            data=csv_history,
            file_name="classification_history.csv",
            mime="text/csv"
        )
