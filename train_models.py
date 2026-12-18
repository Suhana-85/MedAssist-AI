import os
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score
import joblib
 
os.makedirs('datasets', exist_ok=True)
os.makedirs('models', exist_ok=True)
 
np.random.seed(42)
 
print("Downloading and training on real medical datasets...")
 
# --- 1. Diabetes Dataset (Pima Indians) ---
print("\n[1/6] Fetching Pima Indians Diabetes Dataset...")
url_diabetes = 'https://raw.githubusercontent.com/jbrownlee/Datasets/master/pima-indians-diabetes.data.csv'
col_names_diabetes = ['Pregnancies', 'Glucose', 'BloodPressure', 'SkinThickness', 'Insulin', 'BMI', 'DiabetesPedigreeFunction', 'Age', 'Outcome']
diabetes_df = pd.read_csv(url_diabetes, header=None, names=col_names_diabetes)
 
X_diab = diabetes_df[['Pregnancies', 'Glucose', 'BloodPressure', 'SkinThickness', 'Insulin', 'BMI', 'DiabetesPedigreeFunction', 'Age']]
y_diab = diabetes_df['Outcome']
clf_diab = RandomForestClassifier(n_estimators=100, random_state=42)
clf_diab.fit(X_diab, y_diab)
acc_diab = accuracy_score(y_diab, clf_diab.predict(X_diab)) * 100
joblib.dump(clf_diab, 'models/diabetes_model.pkl')
diabetes_df.to_csv('datasets/diabetes.csv', index=False)
print(f"Saved: datasets/diabetes.csv | Training Accuracy: {acc_diab:.2f}%")
 
# --- 2. Heart Disease Dataset (UCI Cleveland) ---
print("\n[2/6] Fetching UCI Heart Disease Dataset...")
url_heart = 'https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data'
col_names_heart = ['age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 'restecg', 'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal', 'num']
heart_df = pd.read_csv(url_heart, header=None, names=col_names_heart, na_values='?')
heart_df.dropna(inplace=True)
heart_df['Target'] = (heart_df['num'] > 0).astype(int)
 
X_ht = heart_df[['age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 'restecg', 'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal']]
y_ht = heart_df['Target']
clf_ht = LogisticRegression(max_iter=2000)
clf_ht.fit(X_ht, y_ht)
acc_ht = accuracy_score(y_ht, clf_ht.predict(X_ht)) * 100
joblib.dump(clf_ht, 'models/heart_model.pkl')
heart_df.to_csv('datasets/heart.csv', index=False)
print(f"Saved: datasets/heart.csv | Training Accuracy: {acc_ht:.2f}%")
 
# --- 3. Parkinson's Dataset (UCI) ---
print("\n[3/6] Fetching UCI Parkinson's Dataset...")
url_parkinsons = 'https://archive.ics.uci.edu/ml/machine-learning-databases/parkinsons/parkinsons.data'
park_df = pd.read_csv(url_parkinsons)
 
park_df.drop('name', axis=1, inplace=True)
X_pk = park_df.drop('status', axis=1)
y_pk = park_df['status']
park_features = X_pk.columns.tolist()
joblib.dump(park_features, 'models/parkinsons_features.pkl')
 
clf_pk = RandomForestClassifier(n_estimators=100, random_state=42)
clf_pk.fit(X_pk, y_pk)
acc_pk = accuracy_score(y_pk, clf_pk.predict(X_pk)) * 100
joblib.dump(clf_pk, 'models/parkinsons_model.pkl')
park_df.to_csv('datasets/parkinsons.csv', index=False)
print(f"Saved: datasets/parkinsons.csv | Training Accuracy: {acc_pk:.2f}%")
 
# --- 4. Kidney Disease Dataset (UCI) ---
print("\n[4/6] Fetching Kidney Disease Dataset...")
url_kidney = 'https://raw.githubusercontent.com/snigdhasambitak/Chronic_Kidney_Disease_Dataset/master/kidneyChronic.csv'
try:
    kidney_df = pd.read_csv(url_kidney)
    kidney_df.replace('?', np.nan, inplace=True)
    kidney_df.replace('\t?', np.nan, inplace=True)
    kidney_df.replace('\tno', 'no', inplace=True)
    kidney_df.replace('\tyes', 'yes', inplace=True)
    kidney_df.replace(' yes', 'yes', inplace=True)
    kidney_df.replace(' ck', 'ckd', inplace=True)
    
    kidney_df.drop(kidney_df[kidney_df['class'] == 'notckd'].index[150:], inplace=True, errors='ignore')
    
    kidney_df['class'] = kidney_df['class'].map({'ckd': 1, 'ckd\t': 1, 'notckd': 0})
    
    num_cols = ['age', 'bp', 'sg', 'al', 'su', 'bgr', 'bu', 'sc', 'sod', 'pot', 'hemo', 'pcv', 'wbcc', 'rbcc']
    cat_cols = ['rbc', 'pc', 'pcc', 'ba', 'htn', 'dm', 'cad', 'appet', 'pe', 'ane']
    
    for col in num_cols:
        kidney_df[col] = pd.to_numeric(kidney_df[col], errors='coerce')
        
    num_imputer = SimpleImputer(strategy='median')
    kidney_df[num_cols] = num_imputer.fit_transform(kidney_df[num_cols])
    
    cat_imputer = SimpleImputer(strategy='most_frequent')
    kidney_df[cat_cols] = cat_imputer.fit_transform(kidney_df[cat_cols])
    
    for col in cat_cols:
        kidney_df[col] = kidney_df[col].map({'normal': 0, 'abnormal': 1, 'present': 1, 'notpresent': 0, 'yes': 1, 'no': 0, 'good': 0, 'poor': 1})
        
    kidney_df.dropna(subset=['class'], inplace=True)
    
    X_kidney = kidney_df.drop('class', axis=1)
    y_kidney = kidney_df['class']
    
    clf_kidney = RandomForestClassifier(n_estimators=100, random_state=42)
    clf_kidney.fit(X_kidney, y_kidney)
    acc_kidney = accuracy_score(y_kidney, clf_kidney.predict(X_kidney)) * 100
    joblib.dump(clf_kidney, 'models/kidney_model.pkl')
    kidney_df.to_csv('datasets/kidney.csv', index=False)
    print(f"Saved: datasets/kidney.csv | Training Accuracy: {acc_kidney:.2f}%")
 
except Exception as e:
    print(f"Error training kidney model: {e}")
 
 
# --- 5. Symptoms Dataset (Used for actual ML) ---
print("\n[5/6] Generating symptoms data...")
texts = [
    "I have a terrible chest pain and shortness of breath",
    "My arm hurts and my heart is beating fast",
    "chest pain and pressure",
    "Feeling nauseous and have diarrhea",
    "My stomach hurts and I am vomiting",
    "stomach ache and stomach pain",
    "Severe back pain and joint ache",
    "My knees hurt when I walk",
    "joint pain and back pain",
    "Throbbing headache and dizzy vision",
    "I have a migraine and sensitivity to light",
    "migrane and head pain",
    "headache and migrane",
    "My skin is itching and red rash",
    "Allergic reaction on my skin",
    "skin allergy and itching rash",
    "I have a fever, cough and sore throat",
    "Sneezing, cold and feeling tired",
    "cough and cold with fever",
    "I feel generally fatigued and stressed",
    "I'm feeling very weak and tired all day"
]
labels = [
    "Cardiac Ischemia Warning",
    "Cardiac Ischemia Warning",
    "Cardiac Ischemia Warning",
    "Gastroenteritis / Food Poisoning",
    "Gastroenteritis / Food Poisoning",
    "Gastroenteritis / Food Poisoning",
    "Musculoskeletal Strain / Arthritis",
    "Musculoskeletal Strain / Arthritis",
    "Musculoskeletal Strain / Arthritis",
    "Migraine / Tension Headache",
    "Migraine / Tension Headache",
    "Migraine / Tension Headache",
    "Migraine / Tension Headache",
    "Allergic Reaction / Dermatitis",
    "Allergic Reaction / Dermatitis",
    "Allergic Reaction / Dermatitis",
    "Viral Infection / Flu",
    "Viral Infection / Flu",
    "Viral Infection / Flu",
    "General Fatigue / Stress",
    "General Fatigue / Stress"
]
 
symptoms_clf = make_pipeline(TfidfVectorizer(), MultinomialNB())
symptoms_clf.fit(texts, labels)
acc_sym = accuracy_score(labels, symptoms_clf.predict(texts)) * 100
joblib.dump(symptoms_clf, 'models/symptoms_model.pkl')
print(f"Model trained and saved: models/symptoms_model.pkl | Training Accuracy: {acc_sym:.2f}%")
 
# --- 6. Chatbot Intent Classifier ---
print("\n[6/6] Training Chatbot Intent Classifier...")
chat_texts = [
    # greeting
    "hello", "hi", "hey", "how are you", "good morning", "good evening",
    "what can you do", "help me", "who are you", "what is medassist",
 
    # headache
    "headache", "my head hurts", "migraine", "head pain", "throbbing head",
    "I have a headache", "severe headache", "head is pounding", "tension headache",
 
    # fever
    "fever", "high temperature", "feeling hot", "I have a fever", "body temperature high",
    "chills and fever", "sweating with fever", "my temperature is high", "running a fever",
 
    # diabetes
    "diabetes", "check sugar", "glucose check", "I have diabetes", "blood sugar high",
    "diabetic", "insulin problem", "sugar level check", "frequent urination thirst",
    "sugar test", "glucose level", "type 2 diabetes",
 
    # heart
    "chest pain", "heart problem", "cardio check", "heart attack symptoms",
    "chest tightness", "cardiac issue", "palpitations", "heart is racing",
    "shortness of breath chest", "chest pressure", "heart disease risk",
 
    # parkinson
    "parkinson", "voice check", "tremors", "shaking hands", "movement disorder",
    "my hands shake", "voice tremor", "parkinson disease", "slow movement",
    "stiffness in body", "loss of balance", "speech problem",
 
    # cough
    "cough", "sore throat", "sneezing", "I have a cough", "throat pain",
    "dry cough", "wet cough", "coughing blood", "throat infection",
    "cold and cough", "phlegm", "mucus in throat",
 
    # kidney
    "kidney", "renal check", "urine issue", "kidney disease", "creatinine high",
    "kidney pain", "kidney infection", "swollen legs kidney", "frequent urination",
    "kidney stone", "urine colour change", "renal failure symptoms",
 
    # skin
    "skin", "rash image", "skin problem", "skin rash", "visual detector",
    "skin condition", "acne", "eczema", "psoriasis", "skin lesion",
    "itchy skin", "red spots on skin", "skin infection", "dermatitis",
 
    # pain
    "leg pain", "my leg hurts", "knee pain", "foot pain", "ankle pain",
    "joint pain", "body ache", "muscle pain", "shoulder pain", "neck pain",
    "arm pain", "wrist pain", "hip pain", "back of knee hurts",
    "I have pain in my leg", "pain in legs", "leg ache", "thigh pain",
    "body pain", "general pain", "pain all over", "bone pain",
 
    # stomach
    "stomach pain", "stomach ache", "nausea", "vomiting", "diarrhea",
    "indigestion", "gastric problem", "abdominal pain", "upset stomach",
    "food poisoning", "bloating", "acidity", "stomach cramps",
 
    # cold
    "common cold", "runny nose", "nasal congestion", "I have a cold",
    "blocked nose", "sniffles", "cold symptoms", "flu like cold",
 
    # allergy
    "allergy", "allergic reaction", "skin allergy", "food allergy",
    "hives", "itching all over", "allergic to dust", "sneezing allergy",
    "swollen eyes allergy", "allergic rash",
 
    # blood pressure
    "blood pressure", "high bp", "low bp", "hypertension",
    "bp check", "blood pressure high", "blood pressure low",
    "dizziness blood pressure", "bp problem",
 
    # weight
    "weight problem", "I am overweight", "obesity", "bmi check",
    "lose weight", "weight gain", "underweight", "body weight",
 
    # sleep
    "sleep problem", "insomnia", "can't sleep", "sleep disorder",
    "sleepless nights", "waking up at night", "sleep apnea", "poor sleep",
 
    # stress
    "stress", "feeling stressed", "anxiety", "panic attack",
    "nervous", "worried all the time", "mental stress", "work stress",
 
    # exercise
    "exercise", "workout", "fitness tips", "gym advice",
    "how to stay fit", "daily exercise", "physical activity",
 
    # diet
    "diet plan", "what to eat", "healthy food", "nutrition advice",
    "meal plan", "eating habits", "food for health",
 
    # vitamin
    "vitamin deficiency", "vitamin d low", "b12 deficiency", "iron deficiency",
    "calcium low", "supplements", "which vitamin to take",
 
    # pregnancy
    "pregnancy", "I am pregnant", "prenatal care", "pregnancy symptoms",
    "baby health", "maternity advice", "morning sickness",
 
    # mental health
    "mental health", "feeling depressed", "sad all the time", "no motivation",
    "emotional health", "mental wellness", "feeling hopeless",
 
    # eye
    "eye problem", "blurry vision", "eye pain", "red eyes",
    "vision problem", "eye infection", "watery eyes", "eye strain",
 
    # ear
    "ear pain", "hearing problem", "earache", "ringing in ears",
    "ear infection", "loss of hearing", "tinnitus",
 
    # dental
    "toothache", "tooth pain", "dental problem", "gum pain",
    "cavity", "teeth sensitivity", "mouth ulcer", "dental check",
 
    # back pain
    "back pain", "lower back pain", "spine problem", "backache",
    "upper back pain", "back stiffness", "lumbar pain", "sciatica",
 
    # thyroid
    "thyroid problem", "tsh test", "hypothyroidism", "hyperthyroidism",
    "thyroid symptoms", "goiter", "thyroid check",
 
    # asthma
    "asthma", "breathing problem", "inhaler", "wheezing",
    "bronchial asthma", "breathless", "difficulty breathing",
 
    # covid
    "covid", "coronavirus", "covid symptoms", "loss of taste smell",
    "corona virus", "covid test", "quarantine",
 
    # depression
    "depression", "feeling worthless", "no energy", "hopeless",
    "suicidal thoughts", "want to give up", "empty feeling inside",
    "crying for no reason", "life feels meaningless",
 
    # cholesterol
    "cholesterol", "high cholesterol", "ldl hdl", "lipid profile",
    "triglycerides high", "cholesterol check", "fatty liver",
]
 
chat_labels = [
    # greeting (10)
    "greeting", "greeting", "greeting", "greeting", "greeting", "greeting",
    "greeting", "greeting", "greeting", "greeting",
    # headache (9)
    "headache", "headache", "headache", "headache", "headache",
    "headache", "headache", "headache", "headache",
    # fever (9)
    "fever", "fever", "fever", "fever", "fever",
    "fever", "fever", "fever", "fever",
    # diabetes (12)
    "diabetes", "diabetes", "diabetes", "diabetes", "diabetes",
    "diabetes", "diabetes", "diabetes", "diabetes",
    "diabetes", "diabetes", "diabetes",
    # heart (11)
    "heart", "heart", "heart", "heart",
    "heart", "heart", "heart", "heart",
    "heart", "heart", "heart",
    # parkinson (12)
    "parkinson", "parkinson", "parkinson", "parkinson", "parkinson",
    "parkinson", "parkinson", "parkinson", "parkinson",
    "parkinson", "parkinson", "parkinson",
    # cough (12)
    "cough", "cough", "cough", "cough", "cough",
    "cough", "cough", "cough", "cough",
    "cough", "cough", "cough",
    # kidney (12)
    "kidney", "kidney", "kidney", "kidney", "kidney",
    "kidney", "kidney", "kidney", "kidney",
    "kidney", "kidney", "kidney",
    # skin (14)
    "skin", "skin", "skin", "skin", "skin",
    "skin", "skin", "skin", "skin", "skin",
    "skin", "skin", "skin", "skin",
    # pain (22)
    "pain", "pain", "pain", "pain", "pain",
    "pain", "pain", "pain", "pain", "pain",
    "pain", "pain", "pain", "pain",
    "pain", "pain", "pain", "pain",
    "pain", "pain", "pain", "pain",
    # stomach (13)
    "stomach", "stomach", "stomach", "stomach", "stomach",
    "stomach", "stomach", "stomach", "stomach",
    "stomach", "stomach", "stomach", "stomach",
    # cold (8)
    "cold", "cold", "cold", "cold",
    "cold", "cold", "cold", "cold",
    # allergy (10)
    "allergy", "allergy", "allergy", "allergy",
    "allergy", "allergy", "allergy", "allergy",
    "allergy", "allergy",
    # blood pressure (9)
    "blood pressure", "blood pressure", "blood pressure", "blood pressure",
    "blood pressure", "blood pressure", "blood pressure",
    "blood pressure", "blood pressure",
    # weight (8)
    "weight", "weight", "weight", "weight",
    "weight", "weight", "weight", "weight",
    # sleep (8)
    "sleep", "sleep", "sleep", "sleep",
    "sleep", "sleep", "sleep", "sleep",
    # stress (8)
    "stress", "stress", "stress", "stress",
    "stress", "stress", "stress", "stress",
    # exercise (7)
    "exercise", "exercise", "exercise", "exercise",
    "exercise", "exercise", "exercise",
    # diet (7)
    "diet", "diet", "diet", "diet",
    "diet", "diet", "diet",
    # vitamin (7)
    "vitamin", "vitamin", "vitamin", "vitamin",
    "vitamin", "vitamin", "vitamin",
    # pregnancy (7)
    "pregnancy", "pregnancy", "pregnancy", "pregnancy",
    "pregnancy", "pregnancy", "pregnancy",
    # mental health (7)
    "mental health", "mental health", "mental health", "mental health",
    "mental health", "mental health", "mental health",
    # eye (8)
    "eye", "eye", "eye", "eye",
    "eye", "eye", "eye", "eye",
    # ear (7)
    "ear", "ear", "ear", "ear",
    "ear", "ear", "ear",
    # dental (8)
    "dental", "dental", "dental", "dental",
    "dental", "dental", "dental", "dental",
    # back pain (8)
    "back pain", "back pain", "back pain", "back pain",
    "back pain", "back pain", "back pain", "back pain",
    # thyroid (7)
    "thyroid", "thyroid", "thyroid", "thyroid",
    "thyroid", "thyroid", "thyroid",
    # asthma (7)
    "asthma", "asthma", "asthma", "asthma",
    "asthma", "asthma", "asthma",
    # covid (7)
    "covid", "covid", "covid", "covid",
    "covid", "covid", "covid",
    # depression (9)
    "depression", "depression", "depression", "depression",
    "depression", "depression", "depression",
    "depression", "depression",
    # cholesterol (7)
    "cholesterol", "cholesterol", "cholesterol", "cholesterol",
    "cholesterol", "cholesterol", "cholesterol",
]
 
assert len(chat_texts) == len(chat_labels), f"Mismatch! texts={len(chat_texts)}, labels={len(chat_labels)}"
 
chat_clf = make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=1000))
chat_clf.fit(chat_texts, chat_labels)
acc_chat = accuracy_score(chat_labels, chat_clf.predict(chat_texts)) * 100
joblib.dump(chat_clf, 'models/chat_model.pkl')
print(f"Chat model trained on {len(set(chat_labels))} intents, {len(chat_texts)} samples | Training Accuracy: {acc_chat:.2f}%")
 
print("\nAll datasets downloaded/generated and real models trained successfully!")
