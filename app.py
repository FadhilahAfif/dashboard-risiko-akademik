import streamlit as st

st.set_page_config(page_title="Risiko akademik mahasiswa", page_icon="📊", layout="wide")
st.markdown("""<style>
.stMainBlockContainer{max-width:1440px;padding-top:2rem;padding-bottom:3rem}
h1{font-size:2rem!important;letter-spacing:-.025em}
div[data-testid="stMetricValue"]{font-size:2rem}
div[data-testid="stSidebar"] h2{font-size:1.1rem}
@media(max-width:600px){.stMainBlockContainer{padding-left:1rem;padding-right:1rem}h1{font-size:1.6rem!important}}
</style>""", unsafe_allow_html=True)
with st.sidebar:
    st.markdown("### Academic EWS")
    st.caption("Analisis risiko akademik mahasiswa")
page = st.navigation([
    st.Page("app_pages/ringkasan.py", title="Ringkasan", icon=":material/overview:", default=True),
    st.Page("app_pages/eksplorasi.py", title="Eksplorasi data", icon=":material/query_stats:"),
    st.Page("app_pages/prediksi.py", title="Prediksi risiko", icon=":material/model_training:"),
    st.Page("app_pages/evaluasi.py", title="Evaluasi model", icon=":material/fact_check:"),
])
page.run()
with st.sidebar:
    st.divider()
    st.caption("Proyek Big Data Analytics · Data historis pendidikan tinggi")
