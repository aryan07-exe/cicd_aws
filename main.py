from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import numpy as np
from pathlib import Path

# ----------- Load Model ------------
MODEL_PATH = Path(__file__).parent / "placement_model.pkl"
try:
    model = joblib.load(MODEL_PATH)
except Exception as e:
    raise RuntimeError(f"Error loading model: {e}")

# ----------- Define Input Schema ------------
class PlacementRequest(BaseModel):
    iq: float
    cgpa: float
    internships: int

# ----------- FastAPI App ------------
app = FastAPI(title="Placement Prediction API")

@app.get("/health")
def health():
    return {"status": "ok", "message": "API is running"}

@app.post("/predict")
def predict(request: PlacementRequest):
    try:
        # Convert input to numpy array
        features = np.array([[request.iq, request.cgpa, request.internships]])
        prediction = int(model.predict(features)[0])

        # (Optional) If you want probabilities
        probabilities = (
            model.predict_proba(features)[0].tolist()
            if hasattr(model, "predict_proba")
            else []
        )

        # Map prediction to label
        label = "Placed" if prediction == 1 else "Not Placed"

        return {
            "iq": request.iq,
            "cgpa": request.cgpa,
            "internships": request.internships,
            "prediction": label,
            "probabilities": probabilities,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
