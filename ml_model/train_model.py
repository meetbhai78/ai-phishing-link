import os
import sys
import pandas as pd
from sklearn.model_selection import train_test_split, RandomizedSearchCV
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from feature_extraction import extract_features
from train_real_world_model import generate_curated_urls

def main():
    print("=" * 65)
    print("CyberShield - ML Model Training (v6.0 Real-World Calibrated)")
    print("30 Advanced Features | Real-World Web Dataset | Target: 100% Real Site Accuracy")
    print("=" * 65)

    dataset_path = os.path.join(CURRENT_DIR, 'archive', 'malicious_phish.csv')
    print("\n[1/5] Loading and deduplicating dataset...")
    df = pd.read_csv(dataset_path).drop_duplicates(subset=['url']).reset_index(drop=True)
    
    benign_raw = df[df['type'] == 'benign'].sample(n=120000, random_state=42)['url'].tolist()
    malicious_raw = df[df['type'] != 'benign'].sample(n=120000, random_state=42)['url'].tolist()

    # Normalize archive URLs realistically for modern web
    def norm_b(u, i):
        u = str(u).strip()
        if not u.startswith(('http://', 'https://')):
            proto = 'https://' if (i % 10 != 0) else 'http://'
            return proto + u
        return u

    def norm_m(u, i):
        u = str(u).strip()
        if not u.startswith(('http://', 'https://')):
            proto = 'http://' if (i % 4 != 0) else 'https://'
            return proto + u
        return u

    b_urls = [norm_b(u, i) for i, u in enumerate(benign_raw)]
    m_urls = [norm_m(u, i) for i, u in enumerate(malicious_raw)]

    # Inject curated real-world domains & phishing vectors
    curated_safe, curated_phish = generate_curated_urls()
    all_safe = b_urls + curated_safe
    all_phish = m_urls + curated_phish

    df_balanced = pd.DataFrame({
        'url': all_safe + all_phish,
        'label': [0]*len(all_safe) + [1]*len(all_phish)
    }).sample(frac=1, random_state=42).reset_index(drop=True)
    print(f"  Balanced real-world dataset size: {len(df_balanced):,} URLs")

    print("\n[2/5] Extracting 30 advanced features...")
    features_list = df_balanced['url'].apply(extract_features).tolist()
    X = pd.DataFrame(features_list)
    y = df_balanced['label']

    print("\n[3/5] Splitting data (80% train / 20% test)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    print("\n[4/5] Training model with hyperparameter tuning...")
    # Define parameter distributions for hyperparameter search
    param_dist = {
        'n_estimators': [300, 350, 400, 450, 500],
        'max_depth': [None, 10, 20, 30, 40],
        'min_samples_split': [2, 5, 10],
        'min_samples_leaf': [1, 2, 4],
        'max_features': ['sqrt', 'log2', 0.5, 0.75],
        'bootstrap': [True, False]
    }
    # Use RandomForest as base estimator (could switch to ExtraTrees by changing this line)
    base_estimator = RandomForestClassifier(random_state=42, n_jobs=-1, class_weight='balanced_subsample')
    # Initialize RandomizedSearchCV for efficient hyperparameter tuning
    search = RandomizedSearchCV(
        estimator=base_estimator,
        param_distributions=param_dist,
        n_iter=20,
        scoring='accuracy',
        cv=3,
        random_state=42,
        n_jobs=-1,
        verbose=1
    )
    search.fit(X_train, y_train)
    clf = search.best_estimator_
    print(f"Best model: {clf.__class__.__name__} with params: {search.best_params_}")

    y_pred = clf.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\n  *** Model Holdout Accuracy: {accuracy * 100:.2f}% ***")
    print("\nDetailed Classification Report:")
    print(classification_report(y_test, y_pred, target_names=['Safe (0)', 'Threats (1)'], digits=4))

    print("\n[5/5] Saving model to random_forest_model.pkl (compressed)...")
    model_output = os.path.join(CURRENT_DIR, 'random_forest_model.pkl')
    joblib.dump(clf, model_output, compress=3)
    print(f"  Model successfully saved to {model_output}!")
    print("=" * 65)

if __name__ == '__main__':
    main()
