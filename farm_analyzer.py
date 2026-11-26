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
st.divider()
numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
text_cols = df.select_dtypes(include=['object', 'string']).columns.tolist()

if len(numeric_cols) == 0:
    st.warning("⚠️ No number columns found. Please ensure your file has numbers like Quantity or Revenue.")
else:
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
    max_val = df[target_metric].max()
    
    col1, col2, col3 = st.columns(3)
    col1.metric(f"Total {target_metric.title()}", f"{total_val:,.2f}")
    col2.metric(f"Average {target_metric.title()}", f"{avg_val:,.2f}")
    col3.metric(f"Maximum {target_metric.title()}", f"{max_val:,.2f}")
    
    st.divider()

    # --- CHARTS & INSIGHTS (Dynamic) ---
    st.subheader("📈 Interactive Visual Insights")
    
    if group_by != "None":
        grouped_data = df.groupby(group_by)[target_metric].sum().reset_index().sort_values(by=target_metric, ascending=False)
        
        # Bar Chart
        fig = px.bar(grouped_data.head(15), x=group_by, y=target_metric, 
                     title=f"Total {target_metric.title()} by {group_by.title()}",
                     color=group_by, template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)
        
        # Pie Chart
        if len(grouped_data) <= 10:
            fig2 = px.pie(grouped_data, names=group_by, values=target_metric, 
                          title=f"Distribution of {target_metric.title()} by {group_by.title()}", hole=0.4)
            st.plotly_chart(fig2, use_container_width=True)
            
        st.subheader("🤖 Automated Insights")
        top_performer = grouped_data.iloc[0]
        st.success(f"📌 **Top Performer:** The highest total for **{target_metric}** is in **{top_performer[group_by]}** (Total: {top_performer[target_metric]:,.2f}).")
        
        if len(grouped_data) > 1:
            bottom_performer = grouped_data.iloc[-1]
            st.warning(f"⚠️ **Lowest Performer:** The lowest total is in **{bottom_performer[group_by]}** (Total: {bottom_performer[target_metric]:,.2f}).")
    else:
        st.info("Select a 'Group by' option above to generate charts and insights.")

    st.divider()

    # --- DOWNLOAD CLEAN DATA ---
    st.subheader("📥 Download Your Cleaned Data")
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download Cleaned CSV",
        data=csv,
        file_name='clean_data.csv',
        mime='text/csv',
    )

    with st.expander("View Raw Data"):
        st.dataframe(df, use_container_width=True)

    # --- UNIVERSAL PDF REPORT GENERATOR ---
    st.divider()
    st.subheader("📄 Generate Professional Report")
    st.write("Download a PDF report of your insights and data.")
    
    def create_pdf_report(dataframe, total_rev, avg_rev, rev_name, group_col):
        pdf = FPDF()
        pdf.add_page()
        
        # 1. HEADER
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(200, 10, txt="Data Analysis Report", ln=True, align='C')
        pdf.set_font("Arial", 'I', 12)
        pdf.cell(200, 10, txt="Generated by Erick Data Analyzer", ln=True, align='C')
        pdf.ln(10)
        
        # 2. EXECUTIVE SUMMARY
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(200, 10, txt="1. Executive Summary", ln=True)
        pdf.set_font("Arial", size=11)
        summary_text = f"This report analyzes the uploaded dataset. The primary metric analyzed is '{rev_name}'. The Total is {total_rev:,.2f} and the Average is {avg_rev:,.2f}. The dataset contains a total of {len(dataframe)} records."
        pdf.multi_cell(0, 8, txt=summary_text)
        pdf.ln(5)

        # 3. AUTOMATED INSIGHTS
        if group_col != "None":
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(200, 10, txt="2. Key Insights", ln=True)
            pdf.set_font("Arial", size=11)
            
            max_val = dataframe[rev_name].max()
            top_row = dataframe[dataframe[rev_name] == max_val].iloc[0]
            
            insight_text = f"- Highest Record: The highest value for {rev_name} is {max_val:,.2f}. This was seen in {group_col}: {top_row[group_col]}."
            pdf.multi_cell(0, 8, txt=insight_text)
            pdf.ln(5)

        # 4. DATA TABLE
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(200, 10, txt="3. Data Summary Table", ln=True)
        pdf.ln(2)
        
        pdf.set_font("Arial", 'B', 10)
        cols = dataframe.columns.tolist()
        col_width = 190 / len(cols)
        
        for col in cols:
            clean_col = str(col).replace('_', ' ').title()
            pdf.cell(col_width, 10, clean_col, border=1, align='C')
        pdf.ln()
        
        pdf.set_font("Arial", size=9)
        for index, row in dataframe.head(25).iterrows():
            for item in row:
                text = str(item)[:15] 
                pdf.cell(col_width, 8, text, border=1, align='C')
            pdf.ln()
            
        if len(dataframe) > 25:
            pdf.ln(5)
            pdf.set_font("Arial", 'I', 10)
            pdf.cell(200, 10, txt=f"*Showing first 25 rows of {len(dataframe)} total rows.*", ln=True)
            
        return bytes(pdf.output())

    # Button to generate PDF
    try:
        pdf_bytes = create_pdf_report(df, total_val, avg_val, target_metric, group_by)
        st.download_button(
            label="📄 Download PDF Report",
            data=pdf_bytes,
            file_name="Data_Analysis_Report.pdf",
            mime="application/pdf",
            type="primary"
        )
    except Exception as e:
        st.error(f"Could not generate PDF: {e}")
