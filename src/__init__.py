"""
SRC ROOT PACKAGE

This package intentionally contains NO runtime imports.

⚠️ DO NOT import heavy modules here.
⚠️ DO NOT re-export classes from submodules.
⚠️ DO NOT add lazy loaders.

Reason:
Prevents circular import issues and partial initialization errors.

All modules must be imported using full paths:
Example:
from src.ai.algorithms.deepseek.deepseek_algorithms import DeepSeekTechnicalAnalyzer
"""
