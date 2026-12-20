"""Hardware-in-the-loop test fixture interface for Bpod."""

from importlib.metadata import version

__version__: str = version("bpod-hardware-testing")

__all__ = ["__version__"]
