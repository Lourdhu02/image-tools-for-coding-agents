from __future__ import annotations

import os
import sys

from peekpx.core.errors import ErrorCode, PeekpxError

BYTES_PER_DECODED_PIXEL = 4
FALLBACK_MEMORY_BUDGET = 4 * 1024**3


def physical_memory_bytes() -> int | None:
    if sys.platform == "win32":
        import ctypes

        class MemoryStatus(ctypes.Structure):
            _fields_ = [
                ("length", ctypes.c_ulong),
                ("memory_load", ctypes.c_ulong),
                ("total_physical", ctypes.c_ulonglong),
                ("available_physical", ctypes.c_ulonglong),
                ("total_page_file", ctypes.c_ulonglong),
                ("available_page_file", ctypes.c_ulonglong),
                ("total_virtual", ctypes.c_ulonglong),
                ("available_virtual", ctypes.c_ulonglong),
                ("available_extended_virtual", ctypes.c_ulonglong),
            ]

        status = MemoryStatus()
        status.length = ctypes.sizeof(MemoryStatus)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            return int(status.total_physical)
        return None
    else:
        try:
            page_size = os.sysconf("SC_PAGE_SIZE")
            page_count = os.sysconf("SC_PHYS_PAGES")
        except (AttributeError, ValueError, OSError):
            return None
        if page_size <= 0 or page_count <= 0:
            return None
        return page_size * page_count


def default_memory_budget() -> int:
    physical = physical_memory_bytes()
    if physical is None:
        return FALLBACK_MEMORY_BUDGET
    return physical // 2


def estimate_decoded_bytes(width: int, height: int, copies: int = 1) -> int:
    return width * height * BYTES_PER_DECODED_PIXEL * copies


def require_memory(required_bytes: int, budget_bytes: int, what: str) -> None:
    if required_bytes > budget_bytes:
        raise PeekpxError(
            ErrorCode.MEMORY_LIMIT_EXCEEDED,
            f"{what} needs about {required_bytes:,} bytes of memory, over the budget of "
            f"{budget_bytes:,} bytes",
            {"required_bytes": required_bytes, "budget_bytes": budget_bytes},
        )
