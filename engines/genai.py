import re
from abc import ABC, abstractmethod

from .base import Base


class GenAI(Base, ABC):
    """Each GenAI model should inherit this class to use specific methods."""

    prompt: str
    models: list[str]
    model: str | None
    samplings: list
    sampling: str
    temperature: float
    top_p: float
    top_k: int
    # The reasoning effort levels offered by the engine; empty when the
    # engine has no reasoning effort option.
    reasoning_efforts: list[str] = []
    reasoning_effort: str | None = None
    # The reasoning efforts allowed by each model, matched against the model
    # id with a pattern; the first match wins.
    model_efforts: dict[str, list[str]] = {}

    @abstractmethod
    def get_models(self) -> list[str]:
        """Automatically get the models for the engine."""

    @classmethod
    def get_reasoning_efforts(cls, model=None) -> list[str]:
        """Get the reasoning efforts allowed by the given model."""
        for pattern, efforts in cls.model_efforts.items():
            if re.search(pattern, model or cls.model or ''):
                return efforts
        return cls.reasoning_efforts
