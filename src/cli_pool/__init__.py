"""
CLI Worker Pool module for Claude Code Data Formulator Proxy.

This module provides process pool management for Claude CLI workers,
including lifecycle management, request routing, and health monitoring.

Public API:
    from src.cli_pool import CLIProcess, ProcessStatus, CLIPoolManager
"""

from src.cli_pool.manager import CLIPoolManager
from src.cli_pool.process import CLIProcess, ProcessStatus

__all__ = [
    "CLIPoolManager",
    "CLIProcess",
    "ProcessStatus",
]
