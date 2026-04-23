import streamlit as st
import pandas as pd

st.title("🔍 Entity Resolution Agent")

try:
    from tools import EntityResolutionAgent
    agent = EntityResolutionAgent(threshold=0.80, confidence=0.90)
    st.success("✅ Agent ready!")
except Exception as e:
    st.error(f"Error: {str(e)}")
    st.stop()

if st.button("📊 Load Sample Data"):
    df = agent.generate_sample_data(n=100)
    st.session_state['df'] = df
    st.dataframe(df.head())

if 'df' in st.session_state:
    df = st.session_state['df']
    
    st.subheader("📥 Original Data")
    st.write(f"Records: {len(df)}")
    
    # Processing
    if st.button("🚀 Process Deduplication"):
        keys = agent.get_likely_keys(df)
        threshold = st.number_input("Match Threshold:", min_value=0.5, max_value=0.95, value=0.80)
        duplicate_pairs = agent.match(df, threshold)
        merged = agent.merge(df, duplicate_pairs)
        
        # Display duplicate pairs
        st.subheader(f"📊 Found {len(duplicate_pairs)} matches")
        if duplicate_pairs:
            st.dataframe(pd.DataFrame(duplicate_pairs))
            
            # Merge and show results
            st.subheader("✅ Cleaned Data Table")
            st.dataframe(merged)
            
            # Download
            csv = merged.to_csv().encode('utf-8')
            st.download_button("💾 Download CSV", csv, "cleaned_data.csv", "text/csv")
            
            # Statistics
            st.metric("Duplicates removed", len(df) - len(merged))
            st.metric("Final unique records", len(merged))
else:
    st.info("Click 'Load Sample Data' to begin")
