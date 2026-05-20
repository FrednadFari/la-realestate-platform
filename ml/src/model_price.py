"""
Price Predictor — PyTorch Feedforward Neural Network
Predicts property sale price and monthly rental value
for LA County residential and commercial properties.
"""

import torch
import torch.nn as nn
from dataclasses import dataclass


@dataclass
class PricePredictorConfig:
    input_dim: int = 42
    hidden_dims: list = None
    dropout_rate: float = 0.3
    output_dim: int = 1  # predicted price (log-scaled)

    def __post_init__(self):
        if self.hidden_dims is None:
            self.hidden_dims = [256, 128, 64]


class PricePredictor(nn.Module):
    """
    Feedforward NN for property price regression.

    Input features (42 total):
      - Property attributes: bedrooms, bathrooms, sqft, lot_sqft,
        year_built, property_type (one-hot), bedroom_ratio, property_age
      - Location: zip_code (embedding), latitude, longitude,
        school_district_rating, walk_score, crime_index
      - Market context: zip_median_price, price_vs_zip_median,
        zip_inventory_count, zip_price_trend_6m, days_on_market_avg
      - Temporal: month_sin, month_cos, years_since_last_sale

    Output:
      - Log-scaled price (exponentiate for actual USD value)
    """

    def __init__(self, config: PricePredictorConfig = None):
        super().__init__()
        cfg = config or PricePredictorConfig()

        layers = []
        in_dim = cfg.input_dim
        for i, h_dim in enumerate(cfg.hidden_dims):
            layers += [
                nn.Linear(in_dim, h_dim),
                nn.BatchNorm1d(h_dim),
                nn.ReLU(),
                nn.Dropout(cfg.dropout_rate if i < len(cfg.hidden_dims) - 1 else 0.1),
            ]
            in_dim = h_dim
        layers.append(nn.Linear(in_dim, cfg.output_dim))

        self.net = nn.Sequential(*layers)
        self._init_weights()

    def _init_weights(self):
        for m in self.modules():
            if isinstance(m, nn.Linear):
                nn.init.kaiming_normal_(m.weight, nonlinearity='relu')
                nn.init.zeros_(m.bias)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


class PricePredictorLoss(nn.Module):
    """Huber loss — robust to outlier luxury/distressed transactions."""
    def __init__(self, delta: float = 0.5):
        super().__init__()
        self.huber = nn.HuberLoss(delta=delta)

    def forward(self, pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        return self.huber(pred.squeeze(), target)


if __name__ == "__main__":
    cfg = PricePredictorConfig(input_dim=42)
    model = PricePredictor(cfg)
    print(model)
    x = torch.randn(32, 42)
    out = model(x)
    print(f"Output shape: {out.shape}")   # (32, 1)
    total_params = sum(p.numel() for p in model.parameters())
    print(f"Total parameters: {total_params:,}")
