"""
Module 2: Machine Learning Foundations
-----------------------------------------
Trains a resume-category classifier.

Pipeline:
  1. Load + clean data (Module 1 utilities)
  2. TF-IDF vectorize
  3. Tune Logistic Regression AND Random Forest with GridSearchCV
  4. Pick whichever generalizes best on cross-validation
  5. Evaluate on a held-out test set (accuracy, precision, recall, F1, confusion matrix)
  6. Save the winning model + vectorizer for the backend to load

Run:
    python src/train_model.py
"""

import os
import sys
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

sys.path.append(os.path.dirname(__file__))
from preprocessing import clean_text, handle_missing  # noqa: E402

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "resumes.csv")
MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "models")


def load_data():
    df = pd.read_csv(DATA_PATH)
    df = handle_missing(df)
    df["clean_text"] = df["resume_text"].apply(clean_text)
    return df


def main():
    os.makedirs(MODEL_DIR, exist_ok=True)
    df = load_data()
    print(f"Loaded {len(df)} resumes across {df['category'].nunique()} categories.")
    print(df["category"].value_counts(), "\n")

    X_train_text, X_test_text, y_train, y_test = train_test_split(
        df["clean_text"], df["category"],
        test_size=0.2, random_state=42, stratify=df["category"],
    )

    vectorizer = TfidfVectorizer(max_features=3000, ngram_range=(1, 2))
    X_train = vectorizer.fit_transform(X_train_text)
    X_test = vectorizer.transform(X_test_text)

    print("Tuning Logistic Regression...")
    lr_params = {"C": [0.1, 1, 5, 10], "solver": ["lbfgs", "saga"]}
    lr_grid = GridSearchCV(LogisticRegression(max_iter=1000), lr_params, cv=5, scoring="f1_weighted")
    lr_grid.fit(X_train, y_train)

    print("Tuning Random Forest...")
    rf_params = {"n_estimators": [100, 200], "max_depth": [None, 10, 20]}
    rf_grid = GridSearchCV(RandomForestClassifier(random_state=42), rf_params, cv=5, scoring="f1_weighted")
    rf_grid.fit(X_train, y_train)

    candidates = {"LogisticRegression": lr_grid, "RandomForest": rf_grid}
    best_name, best_grid = max(candidates.items(), key=lambda kv: kv[1].best_score_)
    best_model = best_grid.best_estimator_

    print(f"\n=== Best model: {best_name} ===")
    print(f"Best CV F1 (weighted): {best_grid.best_score_:.4f}")
    print(f"Best params: {best_grid.best_params_}")

    y_pred = best_model.predict(X_test)
    print("\n--- Test Set Evaluation ---")
    print(f"Accuracy: {accuracy_score(y_test, y_pred):.4f}")
    print(classification_report(y_test, y_pred))
    print("Confusion Matrix (rows=actual, cols=predicted):")
    print(pd.DataFrame(
        confusion_matrix(y_test, y_pred),
        index=best_model.classes_, columns=best_model.classes_,
    ))

    joblib.dump(best_model, os.path.join(MODEL_DIR, "resume_classifier.pkl"))
    joblib.dump(vectorizer, os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl"))
    print(f"\nSaved model + vectorizer to: {MODEL_DIR}")


if __name__ == "__main__":
    main()
