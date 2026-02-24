"""
Reusable Explainable AI (XAI) package.
Exposes explain_decision for consistent explanations across crowd, price, hotel, and other models.
"""
from .explain import explain_decision

__all__ = ["explain_decision"]
