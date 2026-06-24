# Social Engineering Vulnerability Predictor

**A Data Mining-Based Model for Social Engineering Risk Prediction**

This repository contains the source code and implementation details for a machine learning pipeline designed to predict individuals' vulnerability to social engineering attacks. The prediction is based on the analysis of digital literacy, demographic background, and behavioral habits using data mining techniques.

The project encompasses an end-to-end pipeline covering data preprocessing, model training, and a Streamlit-based interactive decision-support dashboard.

**Authors:** Eren Şahin, Mehmet Akif Güloğlu

---

## 1. Project Objective

Human error remains a critical vulnerability in cybersecurity. While technical defenses mitigate automated threats, social engineering attacks (e.g., phishing, vishing, baiting) directly manipulate user behavior. 

This study and the accompanying codebase aim to:
1. Construct a unified **Vulnerability Score** (ranging from 1.0 to 5.0) based on empirical responses to different attack vectors (Email, Phone, Software, Web).
2. Predict this vulnerability score using an **ElasticNet Regression Model**.
3. Segment individuals into actionable behavioral profiles (Resilient, Moderate, Vulnerable) using **K-Means Clustering**.
4. Provide a prototype **Web Dashboard** demonstrating how real-time behavioral inputs can be translated into risk profiles and tailored recommendations.

---

## 2. Model Architecture & Methodology

The core machine learning pipeline (`social_engineering_model.py`) executes the following operations:
- **Data Preprocessing:** Handles missing values using Median Imputation and normalizes numerical features via Standard Scaling. Categorical demographic features are One-Hot Encoded.
- **ElasticNet Regression:** Predicts the continuous vulnerability score. L1 and L2 regularization ensures that only statistically significant behavioral features impact the final score, thereby reducing overfitting and noise.
- **K-Means Clustering:** Groups participants into 3 distinct behavioral clusters based on 51 processed features. The optimal cluster count (k=3) was empirically validated using the Elbow Method and Silhouette Analysis.
- **Dimensionality Reduction (PCA):** Reduces the 51-dimensional feature space into 2 principal components to visualize participant segments on a scatter plot.

---

## 3. Project Structure

```text
social_engineering_project/
│
├── data.csv                        # Raw anonymized survey dataset (n=322)
├── social_engineering_model.py     # Core ML pipeline (Data prep, ElasticNet, K-Means)
├── app.py                          # Streamlit interactive dashboard
├── requirements.txt                # Python package dependencies
├── setup_check.py                  # Automated dependency installation script
├── run_project.bat                 # Windows launch script
└── run_project_mac.command         # macOS/Linux launch script
```

---

## 4. Execution Guide

The application can be launched using the provided automation scripts or executed manually in a standard Python environment.

### 4.1. Automated Execution (Windows)
1. Ensure Python 3.9+ is installed and added to the system PATH.
2. Navigate to the project directory and double-click `run_project.bat`.
3. The script will automatically verify dependencies, install missing packages from `requirements.txt`, and launch the web dashboard in the default browser.

### 4.2. Automated Execution (macOS / Linux)
1. Open a terminal and navigate to the project directory.
2. Grant execution permission: `chmod +x run_project_mac.command`
3. Execute the script: `./run_project_mac.command`

### 4.3. Manual Execution
For development or academic review, the system can be run manually:
```bash
# Initialize a virtual environment
python -m venv .venv

# Activate the environment (Windows)
.venv\Scripts\activate
# Activate the environment (macOS/Linux)
source .venv/bin/activate

# Install required dependencies
pip install -r requirements.txt

# Launch the dashboard
streamlit run app.py
```

---

## 5. Dashboard Features

- **Profile Sandbox:** Interactively adjust simulation parameters (e.g., password habits, public Wi-Fi usage) to observe changes in the predicted behavioral profile.
- **Real-Time Inference:** Instantly view the predicted Vulnerability Score and Risk Cluster Assignment based on the underlying ElasticNet and K-Means models.
- **Radar Charts:** Compare individual risk vectors against the mean behavioral profile of the assigned cluster.
- **PCA Scatter Plot:** Visually locate the simulated profile within the global sample distribution of 322 participants.
- **Batch Processing:** Upload a CSV matrix of user profiles to generate predictions and cluster assignments in bulk.

---

## 6. Model Retraining

The dashboard utilizes pre-trained models stored as `.joblib` and `.pkl` artifacts to ensure low-latency inference. If the `data.csv` dataset is expanded or updated, the models must be retrained:

```bash
python social_engineering_model.py
```

Executing this script will run the entire pipeline, output the updated performance metrics (R² scores, MAE, RMSE), and overwrite the serialized model artifacts with the newly computed weights.
