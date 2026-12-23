"""Small Bayesian linear surrogate for partial bundle valuations."""

from __future__ import annotations

import math
from dataclasses import dataclass

from .config import N_GOODS, OBSERVATION_SD, PRIOR_ITEM_SD


def features(mask: int) -> list[float]:
    return [1.0 if mask & (1 << i) else 0.0 for i in range(N_GOODS)]


def invert_3x3(matrix: list[list[float]]) -> list[list[float]]:
    """Gauss-Jordan inverse for a 3x3 matrix with partial pivoting."""
    n = 3
    a = [row[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(a[r][col]))
        if abs(a[pivot][col]) < 1e-12:
            raise ValueError("Singular matrix")
        if pivot != col:
            a[col], a[pivot] = a[pivot], a[col]
        scale = a[col][col]
        a[col] = [value / scale for value in a[col]]
        for row in range(n):
            if row == col:
                continue
            factor = a[row][col]
            if factor == 0.0:
                continue
            a[row] = [a[row][j] - factor * a[col][j] for j in range(2 * n)]
    return [row[n:] for row in a]


@dataclass
class BayesianLinear:
    observations: list[tuple[int, float]]

    def __init__(self) -> None:
        self.observations = []

    def add(self, mask: int, value: float) -> None:
        self.observations.append((mask, float(value)))

    def posterior(self) -> tuple[list[float], list[list[float]]]:
        prior_precision = 1.0 / (PRIOR_ITEM_SD * PRIOR_ITEM_SD)
        obs_precision = 1.0 / (OBSERVATION_SD * OBSERVATION_SD)
        precision = [[prior_precision if i == j else 0.0 for j in range(N_GOODS)] for i in range(N_GOODS)]
        rhs = [0.0] * N_GOODS
        for mask, value in self.observations:
            x = features(mask)
            for i in range(N_GOODS):
                rhs[i] += obs_precision * x[i] * value
                for j in range(N_GOODS):
                    precision[i][j] += obs_precision * x[i] * x[j]
        covariance = invert_3x3(precision)
        mean = [sum(covariance[i][j] * rhs[j] for j in range(N_GOODS)) for i in range(N_GOODS)]
        return mean, covariance

    def predict(self, mask: int) -> tuple[float, float]:
        mean, covariance = self.posterior()
        x = features(mask)
        value = sum(x[i] * mean[i] for i in range(N_GOODS))
        variance = OBSERVATION_SD * OBSERVATION_SD + sum(
            x[i] * covariance[i][j] * x[j] for i in range(N_GOODS) for j in range(N_GOODS)
        )
        return value, math.sqrt(max(0.0, variance))
