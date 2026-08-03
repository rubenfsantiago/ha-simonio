"""Import every Home Assistant integration module as a compatibility smoke test."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

MODULES = (
    "custom_components.simon_io",
    "custom_components.simon_io.api",
    "custom_components.simon_io.config_flow",
    "custom_components.simon_io.const",
    "custom_components.simon_io.coordinator",
    "custom_components.simon_io.cover",
    "custom_components.simon_io.diagnostics",
    "custom_components.simon_io.entity",
    "custom_components.simon_io.light",
    "custom_components.simon_io.sensor",
)

for module in MODULES:
    importlib.import_module(module)
