import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib

df = pd.read_csv("metrics.csv")

# Feature engineering
df['hour'] = pd.to_datetime(df['time']).dt.hour

model = IsolationForest(contamination=0.1)
model.fit(df[['cpu','memory','hour']])

joblib.dump(model, "model.pkl")
print("Model trained")