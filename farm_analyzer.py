import matplotlib.pyplot as plt
import io
import streamlit as st
import pandas as pd
import plotly.express as px
import base64
from fpdf import FPDF

st.set_page_config(page_title="Erick Data Analyzer", page_icon="📊", layout="wide")

# --- SIDEBAR ---
st.sidebar.markdown("### 🚀 Need a Custom System?")
st.sidebar.write("Want this app customized with your business logo and advanced features?")
st.sidebar.markdown("**Contact Erick:**")
st.sidebar.write("📞 0141 325 479")
st.sidebar.write("📧 otienoerick2555@gmail.com")

st.title("📊 Erick Data Analyzer")
st.write("Professional Data Analysis. Upload Excel or CSV files to generate interactive insights.")

# --- TEMPLATE DOWNLOAD ---
def get_csv_template():
    template_data = "Date,Product,Category,Quantity_Sold,Revenue_KES,Location\n2024-05-01,Maize Flour,Grains,20,4000,Kisumu\n2024-05-01,Milk,Dairy,15,900,Kisumu\n2024-05-02,Cooking Oil,Grains,5,1500,Maseno"
    b64 = base64.b64encode(template_data.encode()).decode()
    href = f'<a href="data:file/csv;base64,{b64}" download="data_template.csv">📥 Download Blank Data Template</a>'
    return href

st.markdown(get_csv_template(), unsafe_allow_html=True)
st.divider()

# --- FILE UPLOADER ---
uploaded_file = st.file_uploader("Upload your data file", type=["csv", "xlsx"])

if uploaded_file is not None:
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
            
        # Clean Column Names
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
        
        # Auto-Clean Data
        original_rows = len(df)
        df = df.dropna(how='all')
        df = df.drop_duplicates()
        
        st.success(f"✅ Data processed successfully! Cleaned {original_rows - len(df)} bad rows.")
        
    except Exception as e:
        st.error("🚨 Oops! We couldn't read this file. Please ensure it's a valid Excel or CSV file.")
        st.stop()
else:
    st.info("👆 Please upload your data. (Showing sample Business data below).")
    df = pd.DataFrame({
        'date': ['2024-05-01', '2024-05-01', '2024-05-02', '2024-05-02', '2024-05-03'],
        'product': ['Maize Flour', 'Milk', 'Cooking Oil', 'Milk', 'Sugar'],
        'category': ['Grains', 'Dairy', 'Grains', 'Dairy', 'Groceries'],
        'quantity_sold': [20, 15, 5, 10, 30],
        'revenue_kes': [4000, 900, 1500, 600, 4500],
        'location': ['Kisumu', 'Kisumu', 'Maseno', 'Maseno', 'Kisumu']
    })

# --- ANALYTICS ENGINE ---
# --- ANALYTICS ENGINE ---
st.divider()
numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
text_cols = df.select_dtypes(include=['object', 'string']).columns.tolist()

if len(numeric_cols) == 0:
    st.warning("⚠️ No number columns found. Please ensure your file has numbers like Quantity or Revenue.")
else:
    # Check if this is survey data (has a 'section' column)
    if 'section' in df.columns:
        st.subheader("📊 Comprehensive Survey Analysis")
        
        # Create tabs for each section + one for the full dataset
        unique_sections = df['section'].dropna().unique().tolist()
        tab_names = [str(s) for s in unique_sections] + ["Full Dataset"]
        tabs = st.tabs(tab_names)
        
        # Find the metric to analyze (usually 'count' for surveys)
        target_metric = next((c for c in numeric_cols if 'count' in c), numeric_cols[0])
        
        # --- GENERATE EACH TAB ---
        for i, sec in enumerate(unique_sections):
            with tabs[i]:
                st.markdown(f"### Analysis for {sec}")
                sec_df = df[df['section'] == sec]
                
                # 1. Graph (Bar Chart)
                if 'question' in sec_df.columns and 'response' in sec_df.columns:
                    fig = px.bar(sec_df, x='question', y=target_metric, color='response', 
                                 title=f"Responses for {sec}", template="plotly_white")
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # 2. Pie Chart
                    fig2 = px.pie(sec_df, names='response', values=target_metric, 
                                  title=f"Overall Response Distribution for {sec}", hole=0.4)
                    st.plotly_chart(fig2, use_container_width=True)
                
                # 3. Automated Insights
                st.subheader("🤖 Automated Insights")
                if 'question' in sec_df.columns and 'response' in sec_df.columns:
                    top_row = sec_df.loc[sec_df[target_metric].idxmax()]
                    st.success(f"📌 **Key Finding:** The highest response in this section is **'{top_row['response']}'** for the question: *{top_row['question']}* (Count: {top_row[target_metric]}).")
                
                # 4. Raw Data
                with st.expander(f"View Cleaned Raw Data for {sec}"):
                    st.dataframe(sec_df, use_container_width=True)
        
        # --- FULL DATASET TAB ---
        with tabs[-1]:
            st.markdown("### Full Dataset Overview")
            total_val = df[target_metric].sum()
            st.metric(f"Total {target_metric.title()} Across All Sections", f"{total_val:,.2f}")
            
            fig_all = px.bar(df, x='section', y=target_metric, title="Total Responses by Section", color='section')
            st.plotly_chart(fig_all, use_container_width=True)
            
            with st.expander("View Full Raw Data"):
                st.dataframe(df, use_container_width=True)

    else:
        # --- FALLBACK FOR NON-SURVEY DATA (Like the Supermarket Data) ---
        st.subheader("📊 Data Insights Dashboard")
        colA, colB = st.columns(2)
        with colA:
            target_metric = st.selectbox("Analyze this number:", numeric_cols)
        with colB:
            if len(text_cols) > 0:
                group_by = st.selectbox("Group the results by:", ["None"] + text_cols)
            else:
                group_by = "None"
                
        total_val = df[target_metric].sum()
        avg_val = df[target_metric].mean()
        
        col1, col2, col3 = st.columns(3)
        col1.metric(f"Total", f"{total_val:,.2f}")
        col2.metric(f"Average", f"{avg_val:,.2f}")
        col3.metric(f"Maximum", f"{df[target_metric].max():,.2f}")
        
        if group_by != "None":
            grouped_data = df.groupby(group_by)[target_metric].sum().reset_index().sort_values(by=target_metric, ascending=False)
            fig = px.bar(grouped_data.head(15), x=group_by, y=target_metric, title=f"Total {target_metric} by {group_by}")
            st.plotly_chart(fig, use_container_width=True)
            st.success(f"Top Performer: {grouped_data.iloc[0][group_by]}")

    st.divider()

    # --- DOWNLOAD CLEAN DATA ---
    st.subheader("📥 Download Your Cleaned Data")
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(label="Download Cleaned CSV", data=csv, file_name='clean_data.csv', mime='text/csv')


    # --- UNIVERSAL PDF REPORT GENERATOR ---
    st.divider()
    st.subheader("📄 Generate Professional Report")
    st.write("Download a PDF report of your insights and data.")
    
        # --- UNIVERSAL MULTI-PAGE PDF REPORT GENERATOR ---
    st.divider()
    st.subheader("📄 Download Comprehensive PDF Report")
    st.write("Download a full document with insights and tables for every section.")
    
    def create_pdf_report(dataframe):
        pdf = FPDF()
        pdf.add_page()
        
        # 1. MAIN HEADER
        pdf.set_font("Arial", 'B', 18)
        pdf.cell(200, 15, txt="Comprehensive Data Analysis Report", ln=True, align='C')
        pdf.set_font("Arial", 'I', 12)
        pdf.cell(200, 10, txt="Generated by Erick Data Analyzer", ln=True, align='C')
        pdf.ln(10)
        
        # 2. EXECUTIVE SUMMARY
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(200, 10, txt="Executive Summary", ln=True)
        pdf.set_font("Arial", size=11)
        summary = f"This document contains a detailed analysis of the dataset. The dataset contains a total of {len(dataframe)} records. Below is a section-by-section breakdown of the key insights and data tables."
        pdf.multi_cell(0, 8, txt=summary)
        pdf.ln(10)

        # 3. SECTION-BY-SECTION ANALYSIS
        if 'section' in dataframe.columns:
            unique_sections = dataframe['section'].dropna().unique().tolist()
            
            for sec in unique_sections:
                sec_df = dataframe[dataframe['section'] == sec]
                
                # Section Title
                pdf.set_font("Arial", 'B', 14)
                pdf.set_text_color(0, 102, 204) # Blue color for section titles
                pdf.cell(200, 10, txt=f"Analysis for {sec}", ln=True)
                pdf.set_text_color(0, 0, 0) # Reset to black
                pdf.ln(2)
                
                # Insights for this section
                pdf.set_font("Arial", 'B', 12)
                pdf.cell(200, 10, txt="Key Insights:", ln=True)
                pdf.set_font("Arial", size=11)
                
                if 'question' in sec_df.columns and 'response' in sec_df.columns:
                    target_metric = next((c for c in sec_df.select_dtypes(include=['number']).columns if 'count' in c), None)
                    if target_metric:
                        top_row = sec_df.loc[sec_df[target_metric].idxmax()]
                        insight = f"- The highest response in this section is '{top_row['response']}' for the question '{top_row['question']}' (Total: {top_row[target_metric]})."
                        pdf.multi_cell(0, 8, txt=insight)
                else:
                    pdf.multi_cell(0, 8, txt="- Review the data table below for details.")
                
                pdf.ln(5)
                
                # Data Table for this section
                pdf.set_font("Arial", 'B', 12)
                pdf.cell(200, 10, txt="Data Table:", ln=True)
                pdf.ln(2)
                
                pdf.set_font("Arial", 'B', 9)
                cols = sec_df.columns.tolist()
                col_width = 190 / len(cols)
                
                for col in cols:
                    clean_col = str(col).replace('_', ' ').title()
                    pdf.cell(col_width, 8, clean_col, border=1, align='C')
                pdf.ln()
                
                pdf.set_font("Arial", size=8)
                # Show up to 25 rows per section to prevent massive PDFs
                for index, row in sec_df.head(25).iterrows():
                    for item in row:
                        text = str(item)[:20] # Allow slightly longer text
                        pdf.cell(col_width, 7, text, border=1, align='C')
                    pdf.ln()
                
                if len(sec_df) > 25:
                    pdf.set_font("Arial", 'I', 8)
                    pdf.cell(200, 6, txt=f"*Showing first 25 rows of {len(sec_df)} total.*", ln=True)
                
                pdf.ln(10)
                
                # Add a new page for the next section if we are near the bottom
                if pdf.get_y() > 230:
                    pdf.add_page()
        else:
            # Fallback if no 'section' column
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(200, 10, txt="General Data Analysis", ln=True)
            pdf.set_font("Arial", size=11)
            pdf.multi_cell(0, 8, txt="Dataset does not contain a 'section' column. Review the raw table below.")
            pdf.ln(5)
            
            pdf.set_font("Arial", 'B', 9)
            cols = dataframe.columns.tolist()
            col_width = 190 / len(cols)
            for col in cols:
                clean_col = str(col).replace('_', ' ').title()
                pdf.cell(col_width, 8, clean_col, border=1, align='C')
            pdf.ln()
            pdf.set_font("Arial", size=8)
            for index, row in dataframe.head(30).iterrows():
                for item in row:
                    text = str(item)[:20]
                    pdf.cell(col_width, 7, text, border=1, align='C')
                pdf.ln()
                
        return bytes(pdf.output())

    # Button to generate PDF
    try:
        pdf_bytes = create_pdf_report(df)
        st.download_button(
            label="📄 Download Full PDF Document",
            data=pdf_bytes,
            file_name="Full_Data_Analysis_Report.pdf",
            mime="application/pdf",
            type="primary"
        )
    except Exception as e:
        st.error(f"Could not generate PDF: {e}")
