import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.graph_objects as go

# ----------------- Configuration & CSS Profile -----------------
st.set_page_config(
    page_title="Social Engineering Vulnerability Predictor",
    page_icon="🛡️",
    layout="wide"
)

# Render professional thesis-level UX
st.markdown("""
    <style>
    .metric-box {
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 20px;
        color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .high-risk { background: linear-gradient(135deg, #FF416C 0%, #FF4B2B 100%); }
    .mid-risk { background: linear-gradient(135deg, #f7971e 0%, #ffd200 100%); }
    .low-risk { background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); }
    .section-title { color: #2C3E50; font-weight: bold; margin-top: 20px; margin-bottom: 10px; border-bottom: 2px solid #eee; }
    </style>
""", unsafe_allow_html=True)

# ----------------- Globalization / Language Engine -----------
lang = st.sidebar.radio("Lang", ["🇺🇸 English", "🇹🇷 Türkçe"], index=0, horizontal=True, label_visibility="collapsed")
is_tr = (lang == "🇹🇷 Türkçe")

t = {
    "title": "🛡️ Social Engineering Vulnerability Predictor" if not is_tr else "🛡️ Sosyal Mühendislik Zafiyet Tahminleyicisi",
    "subtitle": "**(A DATA MINING-BASED MODEL FOR SOCIAL ENGINEERING RISK PREDICTION)**" if not is_tr else "**(SOSYAL MÜHENDİSLİK RİSKİ TAHMİNİ İÇİN VERİ MADENCİLİĞİ TABANLI BİR MODEL)**",
    "desc": "This dashboard uses **ElasticNet Regression** to predict vulnerability scores and **K-Means Clustering** to segment participants into risk profiles." if not is_tr else "Bu panel, zafiyet skorlarını tahmin etmek için **ElasticNet Regresyon** ve katılımcıları risk profillerine ayırmak için **K-Means Kümeleme** kullanır.",
    "authors": "**Project Authors:** Eren Şahin, Mehmet Akif Güloğlu" if not is_tr else "**Proje Yazarları:** Eren Şahin, Mehmet Akif Güloğlu",
    "sidebar_header": "🕹️ Profile Sandbox" if not is_tr else "🕹️ Profil Laboratuvarı",
    "sidebar_desc": "Input individual characteristics to see predicted risk and cluster assignment." if not is_tr else "Tahmini riski ve küme atamasını görmek için bireysel özellikleri girin.",
    "likert_header": "**Behavioral Metrics (1-5)**" if not is_tr else "**Davranışsal Metrikler (1-5)**",
    "btn_run": "📊 Analyze Profile" if not is_tr else "📊 Profili Analiz Et",
    "sys_offline": "⚠️ **System Offline: Missing Weights/Artifacts**" if not is_tr else "⚠️ **Sistem Çevrimdışı: Eksik Model Dosyaları**",
    "sys_offline_sub": "Please run the training script first." if not is_tr else "Lütfen önce eğitim betiğini çalıştırın.",
    "result_header": "### 🔍 Analysis Result" if not is_tr else "### 🔍 Analiz Sonucu",
    "score_label": "Vulnerability Score" if not is_tr else "Zafiyet Skoru",
    "cluster_label": "Risk Profile Group" if not is_tr else "Risk Profili Grubu",
    "radar_title": "Characteristic Comparison" if not is_tr else "Davranışsal Özellik Karşılaştırması",
    "scatter_title": "Participant Segmentation Map" if not is_tr else "Katılımcı Segmentasyon Haritası",
    "scatter_desc": "This map shows where you stand among other participants based on your digital habits." if not is_tr else "Bu harita, dijital alışkanlıklarınıza göre diğer katılımcılar arasındaki konumunuzu gösterir.",
    "batch_title": "### 📁 Batch Processing" if not is_tr else "### 📁 Toplu İşleme",
    "high_risk": "HIGH RISK 🚨" if not is_tr else "YÜKSEK RİSK 🚨",
    "mid_risk": "MODERATE RISK ⚠️" if not is_tr else "ORTA RİSK ⚠️",
    "low_risk": "RESILIENT ✅" if not is_tr else "DAYANIKLI ✅",
    "proc_complete": "Processing Complete: {} profiles analyzed." if not is_tr else "İşlem Tamamlandı: {} profil analiz edildi.",
}

# Cluster Translations
c_names = {
    "resilient": {"en": "Resilient Profile", "tr": "Dayanıklı Profil"},
    "moderate": {"en": "Moderate Risk Profile", "tr": "Orta Riskli Profil"},
    "vulnerable": {"en": "High Vulnerability Profile", "tr": "Yüksek Zafiyetli Profil"}
}

def get_c_name(label):
    return c_names[label]["tr" if is_tr else "en"]

st.title(t["title"])
st.markdown(t["subtitle"])
st.markdown(t["desc"])
st.markdown(t["authors"])
st.markdown("---")

# ----------------- Model Yukleme -----------------
@st.cache_resource
def load_ml_components():
    try:
        reg_model = joblib.load("vulnerability_model.joblib")
        clu_model = joblib.load("clustering_model.joblib")
        pca_model = joblib.load("pca_model.joblib")
        preprocessor = joblib.load("preprocessor.pkl")
        cluster_map = joblib.load("cluster_map.joblib")
        cluster_profiles = joblib.load("cluster_profiles.joblib")
        scatter_data = joblib.load("scatter_data.joblib")
        return reg_model, clu_model, pca_model, preprocessor, cluster_map, cluster_profiles, scatter_data
    except Exception as e:
        return None, None, None, None, None, None, None

reg_model, clu_model, pca_model, preprocessor, cluster_map, cluster_profiles, scatter_data = load_ml_components()

if reg_model is None:
    st.error(t["sys_offline"])
    st.warning(t["sys_offline_sub"])
    st.stop()

# ----------------- Kullanici Girdileri (Sidebar) -----------
st.sidebar.header(t["sidebar_header"])

def render_dropdown(label_en, label_tr, options_en, options_tr):
    label = label_tr if is_tr else label_en
    options = options_tr if is_tr else options_en
    selected = st.sidebar.selectbox(label, options)
    idx = options.index(selected)
    return options_tr[idx]

gender = render_dropdown("Gender", "Cinsiyet", ["Female", "Male", "Prefer not to say"], ["Kadın", "Erkek", "Belirtmek istemiyorum"])
age = render_dropdown("Age", "Yaş", ["18–24", "25–34", "35–44", "45–54", "55 and above"], ["18–24", "25–34", "35–44", "45–54", "55 ve üzeri"])
region = render_dropdown("Region", "Bölge", ["Marmara", "Aegean", "Central Anatolia", "Mediterranean", "Black Sea", "Eastern Anatolia", "Southeastern Anatolia", "Abroad"], ["Marmara Bölgesi", "Ege Bölgesi", "İç Anadolu Bölgesi", "Akdeniz Bölgesi", "Karadeniz Bölgesi", "Doğu Anadolu Bölgesi", "Güneydoğu Anadolu Bölgesi", "Yurtdışı"])
education = render_dropdown("Education", "Eğitim", ["High school or below", "Associate degree", "Bachelor's", "Master's", "PhD"], ["Lise veya altı", "Ön lisans", "Lisans", "Yüksek lisans", "Doktora"])
tech_field = render_dropdown("Tech Field?", "Teknoloji Alanı?", ["Yes", "No"], ["Evet", "Hayır"])
internet_usage = render_dropdown("Internet Usage", "İnternet Kullanımı", ["Less than 1 hour", "1–3 hours", "4–6 hours", "7 hours+"], ["1 saatten az", "1–3 saat", "4–6 saat", "7 saat ve üzeri"])
device = render_dropdown("Devices", "Cihazlar", ["Smartphone", "Laptop", "Desktop", "Tablet", "Smartphone & Laptop"], ["Akıllı telefon", "Dizüstü bilgisayar", "Masaüstü bilgisayar", "Tablet", "Akıllı telefon, Dizüstü bilgisayar"])
privacy = render_dropdown("Privacy Settings", "Gizlilik Ayarları", ["All Private", "Some Private", "All Public", "I don't use it"], ["Tümü Gizli", "Bazıları Gizli", "Tümü Herkese Açık", "Kullanmıyorum"])

st.sidebar.markdown("---")
st.sidebar.markdown(t["likert_header"])

def q_trans(en, tr): return tr if is_tr else en

q9  = st.sidebar.slider(q_trans("9. Same password usage", "9. Aynı şifre kullanımı"), 1, 5, 3)
q10 = st.sidebar.slider(q_trans("10. Long term password", "10. Uzun süreli şifre kullanımı"), 1, 5, 3)
q11 = st.sidebar.slider(q_trans("11. Complex passwords", "11. Karmaşık şifre seçimi"), 1, 5, 3)
q12 = st.sidebar.slider(q_trans("12. Postpone updates", "12. Güncelleme erteleme"), 1, 5, 3)
q13 = st.sidebar.slider(q_trans("13. Stranger requests", "13. Tanımadık istekleri kabul"), 1, 5, 3)
q14 = st.sidebar.slider(q_trans("14. Giveaway forms", "14. Çekiliş formları doldurma"), 1, 5, 3)
q15 = st.sidebar.slider(q_trans("15. Public Wi-Fi", "15. Açık Wi-Fi kullanımı"), 1, 5, 3)
q17 = st.sidebar.slider(q_trans("17. Official email look", "17. Resmi e-posta görünümü güveni"), 1, 5, 3)
q18 = st.sidebar.slider(q_trans("18. High profit links", "18. Yüksek kazançlı linkler"), 1, 5, 3)

predict_btn = st.sidebar.button(t["btn_run"], type="primary")

# ----------------- Tahmin Fonksiyonu --------
def execute_prediction(dataframe):
    dataframe.columns = [col.strip() for col in dataframe.columns]
    
    # Target kolonlarini feature listesinden cikar
    target_cols = [
        "16. Günlük iş yoğunluğu sırasında, banka veya kargo şirketlerinden gelen 'Acil' başlıklı e-postaları detaylı incelemeden açabilirim.",
        "19. Telefondaki kişi kişisel bilgilerimi (Ad, TC vb.) doğru okuyarak teyit ederse, yetkili biri olduğuna güvenirim.",
        "20. Yüksek lisans ücretleri ödememek için, ihtiyaç duyduğum programların ücretsiz (crackli/korsan) versiyonlarını bulup kullanırım.",
        "21. İnternet tarayıcımda \"Güvenli Değil\" uyarısı veren sitelerde işlem yapmaktan kaçınırım."
    ]
    meta_cols = ['Puan', 'vulnerability_score', 'is_vulnerable', 'Vulnerable']
    term_cols = [c for c in dataframe.columns if 'Zaman damgası' in c]
    
    X_clean = dataframe.drop(columns=target_cols + meta_cols + term_cols, errors='ignore')
    
    processed_inputs = preprocessor.transform(X_clean)
    scores = reg_model.predict(processed_inputs)
    clusters = clu_model.predict(processed_inputs)
    pca_res = pca_model.transform(processed_inputs)
    
    return np.clip(scores, 1, 5), clusters, pca_res

# ----------------- Analiz Sonuclari -----------------
if predict_btn:
    manual_payload = {
        '1. Cinsiyetiniz nedir? ': [gender],
        '2. Yaşınız kaç?  ': [age],
        '3. Yaşamınızın büyük bölümünü hangi bölgede geçirdiniz?  ': [region],
        '4. Eğitim durumunuz nedir?  ': [education],
        '5. Bilişim/Teknoloji ile ilgili bir bölümde mi okuyorsunuz/çalışıyorsunuz?': [tech_field],
        '6. Günde ortalama internet kullanım süreniz ': [internet_usage],
        '7. En sık kullandığınız cihazlar nelerdir? (birden fazla seçilebilir)  ': [device],
        '8. Sosyal medya hesaplarınızın gizlilik ayarları nasıldır?': [privacy],
        '9. Çok fazla şifreyi akılda tutmak zor olduğu için, akılda kalıcı birkaç şifremi birçok farklı sitede kullanmayı tercih ederim.': [q9],
        '10. Şifrelerimi değiştirmem gerekse bile, unutmama endişesiyle mevcut şifremi uzun süre kullanmaya devam ederim. ': [q10],
        '11. Şifrelerimi oluştururken tahmin edilmesi zor (harf, rakam, sembol içeren) kombinasyonlar seçerim.': [q11],
        '12. İşlerimi bölmemesi veya cihazımı yavaşlatmaması için gelen güncellemeleri bazen ertelerim.': [q12],
        '13.  Sosyal çevremi genişletmek veya takipçi sayımı artırmak amacıyla, tanıdık gelmese bile gelen istekleri kabul edebilirim.': [q13],
        '14. İlgimi çeken bir kampanya veya çekiliş olduğunda, katılım formunda istenen kişisel bilgileri hızlıca doldururum.': [q14],
        '15. İnternet paketim azaldığında veya bağlantım olmadığında, kafe/havaalanı gibi yerlerdeki açık Wi-Fi ağlarını kullanmaktan çekinmem.': [q15],
        '17. Gelen bir e-postanın logosu ve tasarımı kurumsal görünüyorsa, gönderen adresini kontrol etme gereği duymayabilirim.': [q17],
        '18. Sosyal medyada gördüğüm yüksek kazançlı yatırım fırsatlarını veya ürün indirimlerini kaçırmamak için linkleri incelerim.': [q18]
    }
    
    score, cluster_id, pca_u = execute_prediction(pd.DataFrame(manual_payload))
    score = score[0]
    cluster_label = cluster_map[cluster_id[0]]
    cluster_name = get_c_name(cluster_label)
    
    st.markdown(t["result_header"])
    c1, c2 = st.columns(2)
    
    with c1:
        color_class = "high-risk" if score > 3.5 else "mid-risk" if score > 2.5 else "low-risk"
        risk_label = t["high_risk"] if score > 3.5 else t["mid_risk"] if score > 2.5 else t["low_risk"]
        st.markdown(f'<div class="metric-box {color_class}"><h2>{risk_label}</h2><p>{t["score_label"]}: {score:.2f} / 5.0</p></div>', unsafe_allow_html=True)
        
    with c2:
        st.info(f"**{t['cluster_label']}:**\n\n### {cluster_name}")
        st.write("Based on your behavioral data, you share similar traits with this segment of the population." if not is_tr else "Davranışsal verilerinize dayanarak, toplumun bu kesimiyle benzer özellikler paylaşıyorsunuz.")

    # Radar & Scatter Visuals
    v1, v2 = st.columns(2)
    
    with v1:
        st.markdown('<div class="section-title">' + t["radar_title"] + '</div>', unsafe_allow_html=True)
        categories = ['Passwords', 'Updates', 'Social Habits', 'Vulnerability']
        user_vals = [(q9 + q10 + (6-q11))/3, q12, (q13 + q14 + q15)/3, score]
        
        fig_r = go.Figure()
        for lab in cluster_profiles.index:
            prof = cluster_profiles.loc[lab]
            fig_r.add_trace(go.Scatterpolar(
                r=[3, 3, 3, prof['vulnerability_score']], 
                theta=categories, fill='toself', name=get_c_name(lab), opacity=0.4
            ))
        fig_r.add_trace(go.Scatterpolar(r=user_vals, theta=categories, fill='toself', name='YOU', line_color='red'))
        fig_r.update_layout(polar=dict(radialaxis=dict(visible=True, range=[1, 5])), showlegend=True, height=400)
        st.plotly_chart(fig_r, width="stretch")
        
    with v2:
        st.markdown('<div class="section-title">' + t["scatter_title"] + '</div>', unsafe_allow_html=True)
        st.caption(t["scatter_desc"])
        
        fig_s = go.Figure()
        
        # Plot existing participants
        for lab in c_names.keys():
            sub = scatter_data[scatter_data['Cluster_Label'] == lab]
            fig_s.add_trace(go.Scatter(
                x=sub['PCA1'], y=sub['PCA2'],
                mode='markers',
                name=get_c_name(lab),
                marker=dict(size=8, opacity=0.4),
                text=[f"Risk: {v:.2f}" for v in sub['vulnerability_score']],
                hoverinfo='text+name'
            ))
            
        # Plot YOU
        fig_s.add_trace(go.Scatter(
            x=[pca_u[0, 0]], y=[pca_u[0, 1]],
            mode='markers+text',
            name='YOU',
            text=["📍"],
            textposition="top center",
            marker=dict(size=15, color='white', line=dict(width=2, color='red')),
            hoverinfo='name'
        ))
        
        fig_s.update_layout(
            xaxis_title="Digital Maturity Index 1",
            yaxis_title="Digital Maturity Index 2",
            height=400,
            margin=dict(l=0, r=0, t=0, b=0)
        )
        st.plotly_chart(fig_s, width="stretch")

# ----------------- Batch Processing -----------
st.markdown(t["batch_title"])
uploaded_file = st.file_uploader("Upload CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    scores, clusters, _ = execute_prediction(df)
    results = df.copy()
    results['Predicted_Score'] = scores
    results['Risk_Profile'] = [get_c_name(cluster_map[c]) for c in clusters]
    st.success(t["proc_complete"].format(len(results)))
    st.dataframe(results.head(10))
    st.download_button("Download Predictions", results.to_csv(index=False).encode('utf-8'), "predictions.csv", "text/csv")
