from fastapi import FastAPI
import joblib

app = FastAPI()
model = joblib.load("model.pkl")

@app.get("/predict")
def predict(cpu: float, memory: float, hour: int):
    pred = model.predict([[cpu, memory, hour]])
    return {"anomaly": int(pred[0])}