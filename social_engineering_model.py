import warnings
warnings.filterwarnings('ignore') 

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import ElasticNet
from sklearn.cluster import KMeans
from sklearn.metrics import mean_squared_error, r2_score
import joblib

# ----- ANALIZ PARAMETRELERI -----
regression_model = None
clustering_model = None
feature_preprocessor = None
cluster_profiles = None

# ----- HEDEF DEGISKEN TANIMLARI -----
# Akademik geri bildirimlere gore: E-posta, Dosya, SMS/Arama ve Web sitesi guvenligi
TARGET_QUESTIONS = [
    "16. Günlük iş yoğunluğu sırasında, banka veya kargo şirketlerinden gelen 'Acil' başlıklı e-postaları detaylı incelemeden açabilirim.",
    "19. Telefondaki kişi kişisel bilgilerimi (Ad, TC vb.) doğru okuyarak teyit ederse, yetkili biri olduğuna güvenirim.",
    "20. Yüksek lisans ücretleri ödememek için, ihtiyaç duyduğum programların ücretsiz (crackli/korsan) versiyonlarını bulup kullanırım.",
    "21. İnternet tarayıcımda \"Güvenli Değil\" uyarısı veren sitelerde işlem yapmaktan kaçınırım." # Inverted
]

def clean_column_names(df):
    # Some CSVs might have different spacing or characters, let's normalize
    df.columns = [col.strip() for col in df.columns]
    return df

def run_individual_prediction(raw_input_df):
    global regression_model, feature_preprocessor, clustering_model
    
    if regression_model is None or feature_preprocessor is None:
        print("Error: Models aren't loaded in memory.")
        return None, None
        
    if isinstance(raw_input_df, dict):
        raw_input_df = pd.DataFrame([raw_input_df])
    
    raw_input_df = clean_column_names(raw_input_df)
    
    # Drop target columns and metadata if present
    cols_to_remove = TARGET_QUESTIONS + ['Zaman damgası', 'Puan', 'vulnerability_score', 'is_vulnerable']
    X_input = raw_input_df.drop(columns=[c for c in cols_to_remove if c in raw_input_df.columns])
    
    processed_x = feature_preprocessor.transform(X_input)
    
    # Predict vulnerability score
    score = regression_model.predict(processed_x)[0]
    # Keep score in 1-5 range
    score = np.clip(score, 1, 5)
    
    # Assign cluster
    cluster = clustering_model.predict(processed_x)[0]
    
    return score, cluster

# ----- EGITIM VE DISA AKTARIM -----
def train_and_export_pipeline():
    global regression_model, feature_preprocessor, clustering_model, cluster_profiles
    
    dataset_file = "data.csv"
    
    try:
        raw_survey_data = pd.read_csv(dataset_file)
        raw_survey_data = clean_column_names(raw_survey_data)
        
        # 1. Create Target Variable (vulnerability_score)
        for col in TARGET_QUESTIONS:
            raw_survey_data[col] = pd.to_numeric(raw_survey_data[col], errors='coerce')
        
        raw_survey_data['Q21_vulnerability'] = 6 - raw_survey_data[TARGET_QUESTIONS[3]]
        
        vulnerability_cols = TARGET_QUESTIONS[:3] + ['Q21_vulnerability']
        raw_survey_data['vulnerability_score'] = raw_survey_data[vulnerability_cols].mean(axis=1)
        
        raw_survey_data = raw_survey_data.dropna(subset=['vulnerability_score'])
        
        # 2. Define Features (X) and Target (y)
        time_columns = [col for col in raw_survey_data.columns if 'Zaman damgası' in col]
        metadata_cols = ['Puan', 'vulnerability_score', 'is_vulnerable', 'Q21_vulnerability']
        X_data = raw_survey_data.drop(columns=TARGET_QUESTIONS + time_columns + metadata_cols, errors='ignore')
        y_target = raw_survey_data['vulnerability_score']
        
        # 3. On Isleme (Preprocessing)
        cat_columns = X_data.select_dtypes(include=['object', 'category']).columns.tolist()
        num_columns = X_data.select_dtypes(include=['int64', 'float64']).columns.tolist()
        
        numeric_pipe = Pipeline([
            ('imputer', SimpleImputer(strategy='median')),
            ('scaler', StandardScaler())
        ])
        
        categorical_pipe = Pipeline([
            ('imputer', SimpleImputer(strategy='most_frequent')),
            ('encoder', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
        ])
        
        feature_preprocessor = ColumnTransformer(
            transformers=[
                ('num', numeric_pipe, num_columns),
                ('cat', categorical_pipe, cat_columns)
            ]
        )
        
        # 4. Modeli Egit (ElasticNet Regresyon)
        train_X, test_X, train_y, test_y = train_test_split(X_data, y_target, test_size=0.2, random_state=42)
        
        scaled_train_X = feature_preprocessor.fit_transform(train_X)
        scaled_test_X = feature_preprocessor.transform(test_X)
        
        regression_model = ElasticNet(alpha=0.1, l1_ratio=0.5, random_state=42)
        regression_model.fit(scaled_train_X, train_y)
        
        # Degerlendirme
        y_pred = regression_model.predict(scaled_test_X)
        print("\n--- ElasticNet Regresyon Modeli Sonuclari ---")
        print(f"R2 Skoru: {r2_score(test_y, y_pred):.4f}")
        print(f"MSE (Hata Payi): {mean_squared_error(test_y, y_pred):.4f}")
        
        # 5. Kumeleme Modeli (K-Means)
        print("\nKumeleme modeli egitiliyor...")
        from sklearn.decomposition import PCA
        clustering_model = KMeans(n_clusters=3, random_state=42, n_init=10)
        all_scaled_X = feature_preprocessor.transform(X_data)
        clusters = clustering_model.fit_predict(all_scaled_X)
        
        # PCA ile 2 Boyutlu Gorsellestirme
        pca = PCA(n_components=2)
        pca_results = pca.fit_transform(all_scaled_X)
        
        # 6. Kume Analizi
        raw_survey_data['Cluster'] = clusters
        raw_survey_data['PCA1'] = pca_results[:, 0]
        raw_survey_data['PCA2'] = pca_results[:, 1]
        
        cluster_analysis = raw_survey_data.groupby('Cluster')['vulnerability_score'].mean().reset_index()
        cluster_analysis = cluster_analysis.rename(columns={'vulnerability_score': 'Avg_Vulnerability'})
        
        # Kume numaralarini etiketlerle eslestir
        risk_sorted = cluster_analysis.sort_values(by='Avg_Vulnerability')
        cluster_map = {
            risk_sorted.iloc[0]['Cluster']: "resilient",
            risk_sorted.iloc[1]['Cluster']: "moderate",
            risk_sorted.iloc[2]['Cluster']: "vulnerable"
        }
        raw_survey_data['Cluster_Label'] = raw_survey_data['Cluster'].map(cluster_map)
        
        # Gorsellestirme verisini hazirla
        scatter_data = raw_survey_data[['PCA1', 'PCA2', 'Cluster_Label', 'vulnerability_score']].copy()
        
        # 7. Modelleri Kaydet
        joblib.dump(regression_model, "vulnerability_model.joblib")
        joblib.dump(clustering_model, "clustering_model.joblib")
        joblib.dump(pca, "pca_model.joblib")
        joblib.dump(feature_preprocessor, "preprocessor.pkl")
        joblib.dump(cluster_map, "cluster_map.joblib")
        joblib.dump(scatter_data, "scatter_data.joblib") 
        
        # Radar grafik profilleri
        profiles = raw_survey_data.groupby('Cluster_Label')[num_columns + ['vulnerability_score']].mean()
        joblib.dump(profiles, "cluster_profiles.joblib")
        
        print("Basarili: Tum modeller ve dosyalar disa aktarildi!")
    
    except Exception as e:
        import traceback
        print(f"Hata olustu: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    train_and_export_pipeline()
