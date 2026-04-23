import streamlit as st
import pandas as pd
from pathlib import Path

# Setup
app_folder = Path(__file__).parent
data_path = app_folder.parent / "data"
log_folder = app_folder / "logs"

log_folder.mkdir(parents=True, exist_ok=True)

try:
    from tools import EntityResolutionAgent
    st.success("✅ Agent loaded successfully")
except ImportError as e:
    st.error(f"⚠️ Import error: {str(e)}. Run: pip install -r requirements.txt")
    st.stop()

agent = EntityResolutionAgent(threshold=0.80, confidence=0.90)

# Sample data load
if st.button("📊 Load Sample Banking Data") or "df" not in st.session_state:
    sample_file = data_path / "sample_banking_data.csv"
    if sample_file.exists():
        df = pd.read_csv(sample_file)
        st.session_state["df"] = df
        st.dataframe(df.head())
    else:
        st.info("Generating sample data...")
        df = agent.generate_sample_data(n=50)
        st.session_state["df"] = df

# Main interface
if "df" in st.session_state:
    df = st.session_state["df"]
    
    st.markdown("### 📊 Original Data")
    st.write(f"**{len(df)} records** × {df.shape[1]} columns")
    st.dataframe(df.head())
    
    # Analysis button
    if st.button("🚀 Run Deduplication", use_container_width=True):
        st.session_state["analyzing"] = True
        st.session_state["threshold"] = st.number_input("Match threshold:", min_value=0.5, max_value=0.95, value=0.80, key="thresh")
    
    if st.session_state.get("analyzing"):
        st.session_state["analyzing"] = False
        st.info("Processing...")
        with st.spinner("Analyzing duplicates..."):
            keys = agent.get_likely_keys(df)
            duplicate_pairs = agent.match(df, st.session_state["threshold"])
            merged_df = agent.merge(df, duplicate_pairs)
        
        # Results
        st.success("✅ Deduplication complete!")
        
        # Display duplicate pairs
        if duplicate_pairs:
            st.subheader(f"🔍 Found {len(duplicate_pairs)} matches")
            dup_df = pd.DataFrame([{
                "Index 1": d["idx1"],
                "Index 2": d["idx2"],
                "Score": f"{d['score']:.2f}",
                "Details": d["details"]
            } for d in duplicate_pairs])
            st.dataframe(dup_df)
        
        # Cleaned results
        st.subheader("✅ Cleaned Dataset")
        st.dataframe(merged_df)
        
        # Download
        csv = merged_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="💾 Download Cleaned Data (CSV)",
            data=csv,
            file_name="deduped_customers.csv",
            mime="text/csv",
            use_container_width=True
        )
        
        # Statistics
        st.subheader("📊 Analysis Results")
        c1, c2, c3 = st.columns([2, 1, 1])
        c1.metric("Original Records", len(df))
        c2.metric("Duplicates Removed", len(df) - len(merged_df))
        c3.metric("Final Unique Records", len(merged_df))
        
        # Detailed breakdown
        merged_cols = ["name", "email", "ssn", "account_number", "address", "account_type", "phone", "balance"]
        st.markdown("### Record Preview")
        st.dataframe(merged_df[merged_cols].head(10))
else:
    st.info("Click 'Load Sample Banking Data' to begin analysis")
    st.code("Sample data includes intentional duplicates:\n- Name typos (Jonh vs John)\n- Email variations\n- SSN matches\n- Address formatting differences")