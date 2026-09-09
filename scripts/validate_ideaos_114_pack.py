#!/usr/bin/env python3
"""Compatibility front door. IdeaOS 12 supersedes the 11.4 pack validator."""
from __future__ import annotations
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name('validate_ideaos_120_pack.py')),run_name='__main__')
