"""
key_maker.convert
----------------------------
Module specifically designed for the place functions used to convert items are stored.
"""
from __future__ import annotations


def hex_to_ansi(hex_code: str) -> str:
    """Convert colors given as a hex code (e.g. #FFFFFF) and converting them to 
    ANSI codes. This allows for key-maker to remain vanilla, meaning no dependencies
    other than standard-library are required."""
    hex_code = hex_code.lstrip('#')     # Remove the '#' if present
    
    # Convert hex to decimal RGB values
    r = int(hex_code[0:2], 16)
    g = int(hex_code[2:4], 16)
    b = int(hex_code[4:6], 16)
    
    # Return the 24-bit ANSI escape sequence
    return f"\033[38;2;{r};{g};{b}m"