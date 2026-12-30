from __future__ import annotations


class PromptTooLarge(Exception):
    pass


class InvalidSelection(Exception):
    """Requested workflow or scope is not in the development catalog."""
