"""Small deterministic return regressors. All fitted preprocessing is training-only."""
from dataclasses import dataclass
import numpy as np


SUPPORTED = ("no_change", "ols", "ridge")


@dataclass
class ReturnModel:
    name: str
    alpha: float = 1.0

    def fit(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        if self.name not in SUPPORTED:
            raise ValueError(f"Unsupported model: {self.name}")
        if x.ndim != 2 or len(x) != len(y) or len(y) == 0:
            raise ValueError("Nonempty aligned 2D training features required")
        if not np.isfinite(x).all() or not np.isfinite(y).all():
            raise ValueError("No implicit imputation: training arrays must be finite")
        if not np.isfinite(self.alpha) or self.alpha < 0:
            raise ValueError("Ridge alpha must be finite and nonnegative")
        self.mean_ = x.mean(axis=0)
        self.scale_ = x.std(axis=0)
        self.scale_[self.scale_ == 0] = 1.0
        self.intercept_ = float(y.mean())
        self.coef_ = np.zeros(x.shape[1])
        self.rank_ = 0
        if self.name == "no_change":
            self.intercept_ = 0.0
            return self
        z = (x - self.mean_) / self.scale_
        self.rank_ = int(np.linalg.matrix_rank(z))
        if self.name == "ols" or self.alpha == 0:
            self.coef_ = np.linalg.lstsq(z, y - self.intercept_, rcond=None)[0]
        else:
            # sum of squared residuals + alpha * sum(beta**2); intercept unpenalised.
            self.coef_ = np.linalg.solve(z.T @ z + self.alpha * np.eye(z.shape[1]),
                                        z.T @ (y - self.intercept_))
        return self

    def predict(self, x):
        x = np.asarray(x, float)
        if not np.isfinite(x).all():
            raise ValueError("Prediction features must be finite")
        return self.intercept_ + ((x - self.mean_) / self.scale_) @ self.coef_

    def state(self):
        return {"model": self.name, "alpha": self.alpha, "mean": self.mean_.tolist(),
                "scale": self.scale_.tolist(), "coefficients": self.coef_.tolist(),
                "intercept": self.intercept_, "rank": self.rank_}
