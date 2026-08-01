import streamlit as st
import os
import json
from main import run_scam_analysis

st.set_page_config(page_title="Guardian Angel", page_icon="🛡️", layout="wide")

st.title("🛡️ Guardian Angel - AI Scam Detection")
st.markdown("Protecting senior citizens from fraud by analyzing text and voice messages using AI.")

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Input Message")
    input_type = st.radio("Choose input method:", ["Text", "Audio File (.mp3, .wav)"])
    
    user_text = ""
    uploaded_audio = None
    
    if input_type == "Text":
        user_text = st.text_area("Paste the suspicious message here:", height=150)
    else:
        uploaded_audio = st.file_uploader("Upload an audio message", type=['mp3', 'wav'])

    analyze_btn = st.button("Analyze Message", type="primary", use_container_width=True)

with col2:
    st.subheader("Analysis Results")
    
    if analyze_btn:
        input_data = ""
        
        if input_type == "Text":
            if not user_text.strip():
                st.warning("Please enter some text to analyze.")
                st.stop()
            input_data = user_text
        else:
            if uploaded_audio is None:
                st.warning("Please upload an audio file to analyze.")
                st.stop()
            
            # Save uploaded audio temporarily to pass path to pipeline
            temp_path = f"temp_{uploaded_audio.name}"
            with open(temp_path, "wb") as f:
                f.write(uploaded_audio.getbuffer())
            input_data = temp_path
            
        with st.spinner("Analyzing message... Please wait."):
            try:
                # Call the backend pipeline
                results = run_scam_analysis(input_data)
                
                # Check for overarching errors
                if "error" in results:
                    st.error(f"Error during analysis: {results['error']}")
                    st.stop()
                
                # Unpack results
                scam_detect = results.get("scam_detection", {})
                risk_assess = results.get("risk_assessment", {})
                comm_action = results.get("communication_action", {})
                ext_verify = results.get("external_verification", None)
                transcribed_text = results.get("input_processing", {}).get("transcribed_text", "")
                
                # Clean up temp file if needed
                if input_type == "Audio File (.mp3, .wav)" and os.path.exists(temp_path):
                    os.remove(temp_path)
                
                # 1. Show Transcribed Text if it was an audio file
                if input_type == "Audio File (.mp3, .wav)" and transcribed_text:
                    with st.expander("Transcribed Text", expanded=True):
                        st.write(f"*{transcribed_text}*")
                
                # 2. Risk Assessment Visualization
                risk_level = risk_assess.get("risk_level", "Unknown")
                final_score = risk_assess.get("risk_score_final", 0)
                
                st.write("### Risk Assessment")
                st.progress(final_score / 100.0, text=f"Final Risk Score: {final_score}/100")
                
                if risk_level == "Critical":
                    st.error(f"🚨 Risk Level: **{risk_level}**")
                elif risk_level == "High":
                    st.warning(f"⚠️ Risk Level: **{risk_level}**")
                else:
                    st.success(f"✅ Risk Level: **{risk_level}**")
                    
                # 3. Scam Details
                st.write("### Detection Details")
                st.write(f"**Is Scam:** {'⚠️ Yes' if scam_detect.get('is_scam', False) else '✅ No'}")
                st.write(f"**Scam Type:** {scam_detect.get('scam_type', 'None')}")
                st.write(f"**Manipulation Tactic:** {scam_detect.get('manipulation_type', 'None')}")
                st.write(f"**Confidence:** {scam_detect.get('confidence', 0)}%")
                
                reasons = scam_detect.get("reason", [])
                if reasons:
                    st.write("**Key Reasons & Evidence:**")
                    for r in reasons:
                        st.markdown(f"- {r}")

                
                # 4. External Verification (if present)
                if ext_verify:
                    st.write("### External Verification")
                    if "phone_check" in ext_verify and ext_verify["phone_check"]:
                        st.write("**📱 Phone Check:**", ext_verify["phone_check"])
                    if "email_check" in ext_verify and ext_verify["email_check"]:
                        st.write("**📧 Email Check:**", ext_verify["email_check"])
                    if "url_check" in ext_verify and ext_verify["url_check"]:
                        st.write("**🔗 URL Check:**", ext_verify["url_check"])
                
                # 5. Recommendation & Warning
                st.write("### Action Plan")
                st.info(f"**Recommendation:** {comm_action.get('recommended_action', 'None')}")
                st.write(f"**Warning Message:** {comm_action.get('warning_message', 'None')}")
                
                # 6. TTS Audio Support (if generated)
                if comm_action.get("tts_generated") and comm_action.get("tts_file"):
                    tts_file = comm_action["tts_file"]
                    if os.path.exists(tts_file):
                        st.write("🔊 **Audio Warning:**")
                        st.audio(tts_file, format="audio/mp3")

            except Exception as e:
                st.error(f"An unexpected error occurred during processing: {e}")
                
            finally:
                # Fallback cleanup just in case
                if 'temp_path' in locals() and os.path.exists(temp_path):
                    try:
                        os.remove(temp_path)
                    except:
                        pass
