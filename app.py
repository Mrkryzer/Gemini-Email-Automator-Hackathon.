# app.py - Final Streamlit UI

import streamlit as st
from ai_core import generate_email_response 

# --- UI Layout ---
st.set_page_config(layout="wide")
st.title("📧 AutoDraft: Intelligent Email Response Automator")
st.markdown("---")

# Email Input Area
email_input = st.text_area(
    "Paste the Customer Email Here:", 
    height=250, 
    placeholder="Example: I'm writing to complain about order #9876. I need help immediately!"
)

if st.button("Generate Smart Drafts", type="primary"):
    if not email_input.strip():
        st.warning("Please paste an email to analyze.")
    else:
        with st.spinner("Analyzing email and generating drafts..."):
            # Call the core AI function
            result = generate_email_response(email_input)
            
            if "error" in result:
                st.error(f"Generation Failed: {result['error']}")
                st.error(f"Details: {result.get('message', 'N/A')}")
            else:
                st.success("Analysis Complete!")
                
                # --- TOP SUMMARY ROW (The Winning Demo) ---
                col1, col2, col3 = st.columns(3)
                
                # 1. CATEGORY
                col1.metric("Category", result.get('category', 'N/A'))
                
                # 2. URGENCY FLAG
                urgency_status = "🚨 URGENT: Requires immediate escalation!" if result.get('is_urgent') else "✅ Normal Priority"
                col2.markdown(f"**Urgency Status:**")
                col2.markdown(f"## {urgency_status}")
                
                # 3. KEY ISSUES
                col3.markdown("**Key Issues Identified:**")
                for issue in result.get('key_issues', []):
                    col3.markdown(f"- **{issue}**")

                st.markdown("---")

                # --- RESPONSE DRAFTS ---
                st.header("📝 Generated Response Drafts")
                tabs = st.tabs(["Formal Draft", "Friendly Draft", "Apologetic Draft"])
                
                drafts = result.get('response_drafts', {})
                
                with tabs[0]:
                    st.subheader("Formal Draft")
                    st.text_area("Copy/Edit:", drafts.get('formal', 'Draft not available.'), height=300)

                with tabs[1]:
                    st.subheader("Friendly Draft")
                    st.text_area("Copy/Edit:", drafts.get('friendly', 'Draft not available.'), height=300)
                    
                with tabs[2]:
                    st.subheader("Apologetic Draft")
                    st.text_area("Copy/Edit:", drafts.get('apologetic', 'Draft not available.'), height=300)