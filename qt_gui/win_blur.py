"""Optional Windows 10/11 DWM Acrylic / Blur-Behind helper.

Uses ctypes safely wrapped in try/except so it gracefully degrades to a no-op
returning False on Linux, macOS, unsupported Windows builds, or when disabled.
"""
from __future__ import annotations

import os
import sys


def _is_windows() -> bool:
    return os.name == "nt" and sys.platform == "win32"


def apply_windows_blur(hwnd: int, *, acrylic: bool = True, tint_argb: int = 0x9912142E) -> bool:
    """Apply Acrylic (with BlurBehind fallback) on Windows 10/11 top-level windows.

    Parameters
    ----------
    hwnd:
        Native window handle (`int(window.winId())`).
    acrylic:
        When True, try ACCENT_ENABLE_ACRYLICBLURBEHIND (Win10 1803+) first,
        then fall back to ACCENT_ENABLE_BLURBEHIND.
    tint_argb:
        0xAABBGGRR color expected by SetWindowCompositionAttribute.
    """
    if not _is_windows() or not hwnd:
        return False

    try:
        import ctypes
        from ctypes import Structure, byref, c_int, c_uint, pointer, sizeof, wintypes

        class ACCENT_POLICY(Structure):
            _fields_ = [
                ("AccentState", c_int),
                ("AccentFlags", c_int),
                ("GradientColor", c_uint),
                ("AnimationId", c_int),
            ]

        class WINDOWCOMPOSITIONATTRIBDATA(Structure):
            _fields_ = [
                ("Attribute", c_int),
                ("Data", ctypes.POINTER(ACCENT_POLICY)),
                ("SizeOfData", c_int),
            ]

        user32 = ctypes.windll.user32
        set_attr = getattr(user32, "SetWindowCompositionAttribute", None)
        if set_attr is None:
            return False

        # Windows 10/11 attribute 19 = WCA_ACCENT_POLICY
        wca_accent_policy = 19
        accent_acrylic = 4
        accent_blur_behind = 3

        states = (accent_acrylic, accent_blur_behind) if acrylic else (accent_blur_behind,)
        for state in states:
            policy = ACCENT_POLICY()
            policy.AccentState = state
            policy.AccentFlags = 2  # draw borders smoothly on Win10
            policy.GradientColor = c_uint(tint_argb & 0xFFFFFFFF)
            policy.AnimationId = 0

            data = WINDOWCOMPOSITIONATTRIBDATA()
            data.Attribute = wca_accent_policy
            data.Data = pointer(policy)
            data.SizeOfData = sizeof(policy)

            res = set_attr(wintypes.HWND(hwnd), byref(data))
            if res:
                return True
    except Exception:
        return False

    return False


def clear_windows_blur(hwnd: int) -> bool:
    """Disable DWM composition blur and return to pure painted glass gradient."""
    if not _is_windows() or not hwnd:
        return False

    try:
        import ctypes
        from ctypes import Structure, byref, c_int, c_uint, pointer, sizeof, wintypes

        class ACCENT_POLICY(Structure):
            _fields_ = [
                ("AccentState", c_int),
                ("AccentFlags", c_int),
                ("GradientColor", c_uint),
                ("AnimationId", c_int),
            ]

        class WINDOWCOMPOSITIONATTRIBDATA(Structure):
            _fields_ = [
                ("Attribute", c_int),
                ("Data", ctypes.POINTER(ACCENT_POLICY)),
                ("SizeOfData", c_int),
            ]

        user32 = ctypes.windll.user32
        set_attr = getattr(user32, "SetWindowCompositionAttribute", None)
        if set_attr is None:
            return False

        policy = ACCENT_POLICY(0, 0, 0, 0)  # ACCENT_DISABLED
        data = WINDOWCOMPOSITIONATTRIBDATA(19, pointer(policy), sizeof(policy))
        return bool(set_attr(wintypes.HWND(hwnd), byref(data)))
    except Exception:
        return False


def argb_to_abgr_tint(hex_rgb: str, alpha_0_1: float = 0.58) -> int:
    """Convert #RRGGBB + opacity into Windows ACCENT_POLICY GradientColor (0xAABBGGRR)."""
    h = (hex_rgb or "#12142E").strip().lstrip("#")
    if len(h) != 6:
        h = "12142E"
    try:
        r = int(h[0:2], 16)
        g = int(h[2:4], 16)
        b = int(h[4:6], 16)
    except ValueError:
        r, g, b = 18, 20, 46
    a = max(0, min(255, int(round(alpha_0_1 * 255))))
    return (a << 24) | (b << 16) | (g << 8) | r
