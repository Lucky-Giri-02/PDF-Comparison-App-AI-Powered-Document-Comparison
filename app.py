import os
import json
from datetime import datetime
import streamlit as st
from pdf_processor import PDFProcessor
from chatgpt_comparator import ChatGPTComparator
from report_generator import PDFReportGenerator
from utils import ensure_directories
from config import OPENAI_API_KEY, MODEL_NAME, MAX_TOKENS, TEMPERATURE

st.set_page_config(page_title="PDF Comparison App", layout="wide")
ensure_directories()

st.title("📄 PDF Comparison App")
st.markdown("Upload two PDFs. The AI will analyze the data, detect matching tables, find mismatches, and calculate a similarity score.")

# Sidebar
with st.sidebar:
    st.header("Configuration")
    if OPENAI_API_KEY:
        st.success("API Key Detected")
    else:
        st.error("Missing .env API Key")
        
    temp_val = st.slider("Creativity (0 = Strict)", 0.0, 1.0, 0.0, 0.1)

# File Uploaders
col1, col2 = st.columns(2)
with col1:
    file_a = st.file_uploader("1. First Document", type="pdf", key="f1")
with col2:
    file_b = st.file_uploader("2. Second Document", type="pdf", key="f2")

if st.button("🚀 Run Comparison", type="primary"):
    if not file_a or not file_b:
        st.error("Please upload both documents.")
    elif not OPENAI_API_KEY:
        st.error("OpenAI API Key is missing.")
    else:
        # Save files
        input_dir = "input_pdfs"
        path_a = os.path.join(input_dir, file_a.name)
        path_b = os.path.join(input_dir, file_b.name)
        
        with open(path_a, "wb") as f: f.write(file_a.getbuffer())
        with open(path_b, "wb") as f: f.write(file_b.getbuffer())
        
        # Process
        with st.status("Analyzing Documents...", expanded=True) as status:
            st.write("Reading PDF content...")
            pdf_contents = {
                file_a.name: PDFProcessor.extract_text_from_pdf(path_a),
                file_b.name: PDFProcessor.extract_text_from_pdf(path_b)
            }
            
            st.write("AI is analyzing tables and data...")
            comparator = ChatGPTComparator(temperature=temp_val)
            result = comparator.compare_pdfs(pdf_contents)
            
            st.write("Generating Report...")
            
            # --- CUSTOM FILENAME LOGIC ---
            # Take first 10 chars of filename, replace spaces with underscores
            short_name_1 = os.path.splitext(file_a.name)[0][:10].replace(" ", "_")
            short_name_2 = os.path.splitext(file_b.name)[0][:10].replace(" ", "_")
            
            report_filename = f"Comparison_Report_{short_name_1}_vs_{short_name_2}.pdf"
            report_path = os.path.join("output_reports", report_filename)
            # -----------------------------
            
            generator = PDFReportGenerator(report_path)
            generator.create_comparison_report(result)
            
            status.update(label="Analysis Complete!", state="complete")
            
        # Display Results
        comp_data = result.get("comparison", {})
        
        if "error" in result:
             st.error(result["error"])
        else:
            # Score
            score = comp_data.get("similarity_score", 0)
            if score > 90:
                st.success(f"Similarity Score: {score}%")
            elif score > 70:
                st.warning(f"Similarity Score: {score}%")
            else:
                st.error(f"Similarity Score: {score}%")

            st.subheader("Executive Summary")
            st.info(comp_data.get("executive_summary", ""))
            
            # Download Button
            if os.path.exists(report_path):
                with open(report_path, "rb") as f:
                    st.download_button(
                        label="📥 Download Comparison Report",
                        data=f,
                        file_name=report_filename,
                        mime="application/pdf",
                        use_container_width=True
                    )
            
            # Preview
            st.subheader("Detailed Mismatches")
            tables = comp_data.get("discrepancy_tables", [])
            for t in tables:
                with st.expander(t.get("title", "Table"), expanded=True):
                    rows = t.get("rows", [])
                    if rows:
                        st.dataframe(rows)