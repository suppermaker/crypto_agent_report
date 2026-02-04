from __future__ import annotations

import re

# Common regex patterns for markdown processing

# Matches fenced code block opening lines (``` or ~~~)
FENCE_OPEN_RE = re.compile(r"^\s*(```+|~~~+)\s*([A-Za-z0-9_-]+)?\s*$")
