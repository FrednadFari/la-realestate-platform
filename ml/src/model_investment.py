"""
Investment Scorer — PyTorch Classification Neural Network
Scores each property 0-100 on investment potential and
outputs a BUY / HOLD / PASS recommendation.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F


class InvestmentScorer(nn.Module):
    """
    Classification NN for investment opportunity scoring.

    Target variable construction:
      A property is labeled 'strong investment' if it meets >= 2 of:
        (a) price/sqft below zip 40th percentile
        (b) estimated cap rate > 5.5%
        (c) zip 12-month appreciation trend > 4%
        (d) days-on-market below zip median

    Output:
      - investment_score: float 0-100 (calibrated probability * 100)
      - recommendation: BUY (>=65) / HOLD (40-64) / PASS (<40)
    """

    def __init__(self, input_dim: int = 48):
        super().__init__()

        self.feature_extractor = nn.Sequential(
            nn.Linear(input_dim, 256),
            nn.BatchNorm1d(256),
            nn.GELU(),
            nn.Dropout(0.3),
            nn.Linear(256, 128),
            nn.BatchNorm1d(128),
            nn.GELU(),
            nn.Dropout(0.2),
            nn.Linear(128, 64),
            nn.GELU(),
        )

        # Classification head
        self.classifier = nn.Linear(64, 1)

        self._init_weights()

    def _init_weights(self):
        for m in self.modules():
            if isinstance(m, nn.Linear):
                nn.init.kaiming_normal_(m.weight)
                nn.init.zeros_(m.bias)

    def forward(self, x: torch.Tensor):
        features = self.feature_extractor(x)
        logits   = self.classifier(features)
        proba    = torch.sigmoid(logits).squeeze(1)
        return proba

    @torch.no_grad()
    def predict(self, x: torch.Tensor) -> dict:
        """Inference helper — returns score and label."""
        self.eval()
        proba = self.forward(x)
        score = (proba * 100).round().int()
        labels = []
        for s in score:
            if s >= 65:
                labels.append("BUY")
            elif s >= 40:
                labels.append("HOLD")
            else:
                labels.append("PASS")
        return {"investment_score": score.tolist(), "recommendation": labels}


if __name__ == "__main__":
    model = InvestmentScorer(input_dim=48)
    x = torch.randn(16, 48)
    result = model.predict(x)
    print(result)
