from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("peekpx")
except PackageNotFoundError:
    __version__ = "0.0.0"

SCHEMA_VERSION = "1"

__all__ = ["SCHEMA_VERSION", "__version__"]
