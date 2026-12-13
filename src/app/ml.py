import csv
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
class ProblemClassifier:
    def __init__(self,path):
        texts=[]; labels=[]
        with open(path,encoding="utf-8-sig",newline="") as f:
            for row in csv.DictReader(f):
                text=(row.get("description") or row.get("text") or "").strip(); label=(row.get("category") or "").strip()
                if text and label:texts.append(text); labels.append(label)
        if len(set(labels))<2: raise ValueError("Training data must contain at least two categories")
        self.vectorizer=TfidfVectorizer(ngram_range=(1,2),stop_words="english",sublinear_tf=True)
        x=self.vectorizer.fit_transform(texts); self.model=LogisticRegression(max_iter=1000,class_weight="balanced"); self.model.fit(x,labels)
    def predict(self,text):
        features=self.vectorizer.transform([text])
        if not features.nnz: return "Uncertain",0.0
        probs=self.model.predict_proba(features)[0]; idx=probs.argmax()
        return self.model.classes_[idx],float(probs[idx])
