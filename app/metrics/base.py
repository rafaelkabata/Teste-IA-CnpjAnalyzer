"""
Base class for risk metrics
"""
from abc import ABC, abstractmethod
from typing import Any


class BaseMetric(ABC):
    """
    Abstract base class for risk metrics.

    All metric calculators must inherit from this class and implement:
    - weight property
    - calculate method
    """

    @property
    @abstractmethod
    def weight(self) -> int:
        """
        Weight of this metric (0-100).

        Returns:
            Integer weight value
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Metric name.

        Returns:
            String metric name
        """
        pass

    @abstractmethod
    def calculate(
        self, cnpj_data: dict[str, Any], emec_data: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """
        Calculate metric score.

        Args:
            cnpj_data: Company data from API CNPJ
            emec_data: Educational credentials from e-MEC (optional)

        Returns:
            Dictionary with:
            - score: Raw score for this metric
            - weight: Weight of this metric
            - weighted_score: score (constrained by weight)
            - justification: Human-readable explanation

        Example:
            {
                "score": 25,
                "weight": 25,
                "weighted_score": 25,
                "justification": "CNPJ com situação cadastral ATIVA"
            }
        """
        pass

    def _constrain_score(self, score: float) -> float:
        """
        Constrain score to metric's weight range.

        Args:
            score: Raw calculated score

        Returns:
            Score constrained to [0, weight]
        """
        return max(0, min(score, self.weight))
