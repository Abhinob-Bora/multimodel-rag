"""
Ops Dashboard for monitoring system metrics and evaluation results.
"""
import json
from pathlib import Path
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Ops Dashboard", layout="wide")
st.title("📊 Ops & Quality Dashboard")

metrics_path = Path("./storage/metrics/metrics.jsonl")
eval_path = Path("./storage/metrics/eval_results.json")

col1, col2 = st.columns(2)

# Metrics display
if metrics_path.exists():
    with open(metrics_path, 'r', encoding='utf-8') as f:
        lines = [l for l in f if l.strip()]
    
    if lines:
        rows = []
        for line in lines[-50:]:  # Last 50 entries
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        
        if rows:
            try:
                # Use simpler DataFrame creation to avoid typing issues
                df = pd.DataFrame(rows)
                
                # Flatten nested spans if they exist
                if 'spans' in df.columns:
                    spans_df = pd.json_normalize(df['spans'].tolist(), max_level=1)
                    spans_df.columns = [f"spans.{col}" for col in spans_df.columns]
                    df = pd.concat([df.drop('spans', axis=1), spans_df], axis=1)
                
                col1.subheader("Recent Requests")
                # Show simplified view - check which columns exist
                display_cols = []
                if 'route' in df.columns:
                    display_cols.append('route')
                if 'meta.ts' in df.columns:
                    display_cols.append('meta.ts')
                elif 'meta' in df.columns:
                    # Try to show meta column if direct access doesn't work
                    display_cols.append('meta')
                
                display_df = df[display_cols].copy() if display_cols else df.head()
                col1.dataframe(display_df.tail(20), width=True)
                
                # Latency charts
                col2.subheader("Latency (ms)")
                if "spans.retrieve" in df.columns:
                    col2.bar_chart(df["spans.retrieve"].tail(50).fillna(0))
                elif "spans.llm" in df.columns:
                    col2.bar_chart(df["spans.llm"].tail(50).fillna(0))
                elif "spans.total" in df.columns:
                    col2.bar_chart(df["spans.total"].tail(50).fillna(0))
            except Exception as e:
                st.error(f"Error loading metrics: {e}")
                st.code(str(e))
                # Show raw data as fallback
                st.json(rows[-5:] if rows else {})
        else:
            st.warning("No valid metrics found")
    else:
        st.warning("No runtime metrics yet. Make some queries first.")
else:
    st.warning("No runtime metrics yet. Make some queries first.")

st.markdown("---")
st.subheader("📈 Evaluation Results")

# Evaluation results
if eval_path.exists():
    try:
        eval_data = json.loads(eval_path.read_text(encoding='utf-8'))
        
        # Create DataFrame with careful handling
        if eval_data and isinstance(eval_data, list):
            eval_df = pd.DataFrame(eval_data)
        else:
            eval_df = pd.DataFrame()
        
        # Display results
        if not eval_df.empty:
            st.dataframe(eval_df, width=True)
            
            # Calculate metrics
            valid_results = [r for r in eval_data if "error" not in r and isinstance(r, dict)]
            if valid_results:
                avg_latency = sum(r.get('latency_s', 0) for r in valid_results) / len(valid_results)
                
                judge_scores = []
                for r in valid_results:
                    if 'judge' in r and isinstance(r['judge'], dict):
                        judge_scores.append(r['judge'].get('score', 0))
                avg_judge = sum(judge_scores) / len(judge_scores) if judge_scores else 0
                
                avg_prec = sum(r.get('citation_precision', 0) for r in valid_results) / len(valid_results)
                
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Avg Judge Score", round(avg_judge, 3))
                col2.metric("Mean Latency (s)", round(avg_latency, 2))
                col3.metric("Citation Precision", round(avg_prec, 2))
                col4.metric("Total Cases", len(eval_data))
            else:
                st.error("All test cases failed")
        else:
            st.info("Evaluation results empty")
    except Exception as e:
        st.error(f"Error loading evaluation results: {e}")
        st.code(str(e))
else:
    st.info("Run: `python evaluation/eval_runner.py` to populate results.")

# Re-ingest corpus info
st.markdown("---")
st.subheader("📚 Corpus Info")
corpus_path = Path("./storage/text_chunks.json")
if corpus_path.exists():
    try:
        corpus_data = json.loads(corpus_path.read_text(encoding='utf-8'))
        st.metric("Total Chunks", len(corpus_data))
        
        # Show sample
        if st.checkbox("Show sample chunks"):
            st.json(corpus_data[:3])
    except Exception as e:
        st.error(f"Error loading corpus: {e}")
else:
    st.info("Corpus not yet populated. Ingest a PDF to build the corpus.")

