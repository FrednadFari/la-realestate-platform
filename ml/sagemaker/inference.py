"""
SageMaker Inference Handler
Serves both PricePredictor and InvestmentScorer via a single endpoint.

POST /predict
{
  "apn": "5512-003-012",
  "zip_code": "90025",
  "property_type": "SFR",
  "bedrooms": 3,
  "bathrooms": 2.0,
  "sqft": 1450,
  "year_built": 1978,
  "lot_sqft": 5200,
  "prediction_type": "both"
}
"""

import os
import json
import torch
import numpy as np
from ml.src.model_price import PricePredictor, PricePredictorConfig
from ml.src.model_investment import InvestmentScorer
from ml.src.features import build_feature_vector


# ── Model loading ─────────────────────────────────────────────
def model_fn(model_dir: str):
    """Load both models from SageMaker model artifacts directory."""
    price_model = PricePredictor(PricePredictorConfig(input_dim=42))
    price_model.load_state_dict(
        torch.load(os.path.join(model_dir, "price_predictor.pt"), map_location="cpu")
    )
    price_model.eval()

    invest_model = InvestmentScorer(input_dim=48)
    invest_model.load_state_dict(
        torch.load(os.path.join(model_dir, "investment_scorer.pt"), map_location="cpu")
    )
    invest_model.eval()

    return {"price": price_model, "investment": invest_model}


# ── Input deserialization ─────────────────────────────────────
def input_fn(request_body: str, content_type: str = "application/json"):
    if content_type == "application/json":
        return json.loads(request_body)
    raise ValueError(f"Unsupported content type: {content_type}")


# ── Prediction ────────────────────────────────────────────────
def predict_fn(input_data: dict, models: dict):
    prediction_type = input_data.get("prediction_type", "both")
    result = {}

    # Build feature vector from raw property attributes
    price_features  = build_feature_vector(input_data, mode="price")    # (42,)
    invest_features = build_feature_vector(input_data, mode="investment") # (48,)

    x_price  = torch.tensor(price_features,  dtype=torch.float32).unsqueeze(0)
    x_invest = torch.tensor(invest_features, dtype=torch.float32).unsqueeze(0)

    with torch.no_grad():
        if prediction_type in ("price", "both"):
            log_price = models["price"](x_price).item()
            predicted_price = int(np.expm1(log_price))
            result["predicted_price"] = predicted_price
            result["predicted_rent"]  = int(predicted_price * 0.0036)  # ~0.36% monthly rule

        if prediction_type in ("investment", "both"):
            inv_result = models["investment"].predict(x_invest)
            result["investment_score"] = inv_result["investment_score"][0]
            result["recommendation"]   = inv_result["recommendation"][0]

    return result


# ── Output serialization ──────────────────────────────────────
def output_fn(prediction: dict, accept: str = "application/json"):
    return json.dumps(prediction), "application/json"
