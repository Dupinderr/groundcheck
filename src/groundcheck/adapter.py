"""The adapter contract and the "module:function" loader."""

import importlib
import os
import sys
from collections.abc import Callable

from groundcheck.models import AppResponse

Adapter = Callable[[str], AppResponse]


def load_adapter(spec: str) -> Adapter:
    module_name, sep, function_name = spec.partition(":")
    if not (module_name and sep and function_name):
        raise ValueError(f"adapter must look like 'module:function', got '{spec}'")
    # Adapters live in the user's folder, not inside the installed package.
    if os.getcwd() not in sys.path:
        sys.path.insert(0, os.getcwd())
    module = importlib.import_module(module_name)
    function = getattr(module, function_name, None)
    if not callable(function):
        raise ValueError(f"'{module_name}' has no function named '{function_name}'")
    return function
