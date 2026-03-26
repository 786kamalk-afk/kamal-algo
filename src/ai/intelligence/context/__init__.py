# ai/intelligence/context/__init__.py

from .context_builder import ContextBuilder, build_context, build_index_context, detect_segment

__all__ = [
    'ContextBuilder',
    'build_context',
    'build_index_context', 
    'detect_segment'
]
