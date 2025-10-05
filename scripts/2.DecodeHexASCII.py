#!/usr/bin/env python3
"""
2.DecodeHexASCII.py - Hex ASCII to binary decoder

Converts hex-encoded ASCII strings to binary plaintext. Implements the lookup
table decoding logic from FUN_100000a98() in the malware binary.

The malware stores data as hex ASCII (e.g., "3d70" → 0x3d, 0x70) which is then
decoded using a 256-byte lookup table where valid hex characters (0-9, A-F, a-f)
map to their nibble values.
"""

from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
RAW_DIR = SCRIPT_DIR.parent / "raw"
DECODED_HEX = RAW_DIR / "2.DecodedHexASCII"
PLAINTEXT_DIR = RAW_DIR / "3.PlainTextCMD"


# Build hex lookup table (matches FUN_100000c0c/DAT_100048080 in Ghidra)
def build_lookup_table():
    """Create 256-byte lookup table for hex decoding"""
    table = [0xFF] * 256  # Invalid marker
    for i in range(0x30, 0x3A): table[i] = i - 0x30       # '0'-'9' → 0-9
    for i in range(0x41, 0x47): table[i] = i - 0x41 + 10  # 'A'-'F' → 10-15
    for i in range(0x61, 0x67): table[i] = i - 0x61 + 10  # 'a'-'f' → 10-15
    return table


TABLE = build_lookup_table()


def hex_decode(hex_bytes):
    """Decode hex ASCII bytes to binary using lookup table"""
    result = []
    for i in range(0, len(hex_bytes), 2):
        high = TABLE[hex_bytes[i]]
        low = TABLE[hex_bytes[i+1]]
        if high == 0xFF or low == 0xFF:
            raise ValueError(f"Invalid hex character at position {i}")
        result.append((high << 4) | low)
    return bytes(result)


def main():
    PLAINTEXT_DIR.mkdir(exist_ok=True)
    
    for cmd in ['cmd1', 'cmd2', 'cmd3']:
        input_file = DECODED_HEX / f"{cmd}_hex.txt"
        name = f"{cmd}_encoded.txt"
        if (cmd == 'cmd1'):
            name = 'cmd1_charset.txt'
        output_file = PLAINTEXT_DIR / name
        
        hex_data = input_file.read_bytes()
        plaintext = hex_decode(hex_data)
        output_file.write_bytes(plaintext)
        
        print(f"[+] {cmd}: {len(hex_data)} hex bytes → {len(plaintext)} chars")
        print(f"    First 80 chars: {plaintext[:80]}")


if __name__ == "__main__":
    main()