#!/usr/bin/env python3
"""
1.Decrypt.py - XOR decryption of obfuscated commands

Implements the XOR decryption algorithm from entry() in the malware binary.
Decrypts three embedded commands using mixed 16-bit/8-bit data arrays.

Algorithm (matches assembly in entry()):
  For each byte i:
    val16 = (A[i] - B[i]) & 0xFFFF  // 16-bit subtraction
    output[i] = (val16 & 0xFF) ^ C[i]  // XOR with mask

Input: Binary data exported from Ghidra (DAT_* addresses)
These addresses can be found in project/ghidra_scripts/1.GetEmbededCommands.py
Output: Hex-encoded ASCII strings ready for further decoding
"""

import struct
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
RAW_DIR = SCRIPT_DIR.parent / "raw"
EXPORTS_DIR = RAW_DIR / "1.GhidraCMDExports"
DECODED_DIR = RAW_DIR / "2.DecodedHexASCII"


def decrypt_xor(a16_path: Path, b8_path: Path, c8_path: Path, 
                out_path: Path, out_len: int):
    """
    Decrypt using XOR algorithm from malware's entry() function
    
    Args:
        a16_path: 16-bit little-endian array (A)
        b8_path: 8-bit byte array (B)
        c8_path: 8-bit byte array (C)
        out_path: Output file path
        out_len: Expected output length in bytes
    """
    a_bytes = a16_path.read_bytes()
    b = b8_path.read_bytes()
    c = c8_path.read_bytes()
    
    # Unpack A as 16-bit little-endian values
    arr_a = struct.unpack("<%dH" % (len(a_bytes)//2), a_bytes)
    
    out = bytearray()
    for i in range(out_len):
        val16 = (arr_a[i] - b[i]) & 0xFFFF
        out.append((val16 & 0xFF) ^ c[i])
    
    out_path.write_bytes(bytes(out))
    print(f"[+] Wrote {out_path.name} ({len(out)} bytes)")


def preview_hex_ascii(p: Path, n=256):
    """Display hex dump and ASCII preview of decrypted data"""
    data = p.read_bytes()[:n]
    hex_lines = []
    
    for i in range(0, len(data), 16):
        blk = data[i:i+16]
        hex_str = " ".join(f"{x:02x}" for x in blk)
        ascii_str = "".join(chr(x) if 32 <= x < 127 else "." for x in blk)
        hex_lines.append(f"{i:04x}  {hex_str:<48}  {ascii_str}")
    
    print("\n".join(hex_lines))
    
    # ASCII preview
    sample = "".join(chr(x) if 32 <= x < 127 else f"[{x:02x}]" 
                     for x in data[:200])
    print(f"\nASCII preview:\n{sample}")


def main():
    DECODED_DIR.mkdir(exist_ok=True)
    
    # CMD1 - VM detection (128 bytes)
    decrypt_xor(
        EXPORTS_DIR / "dat1_1_16bit.bin",
        EXPORTS_DIR / "dat1_2.bin",
        EXPORTS_DIR / "dat1_3.bin",
        DECODED_DIR / "cmd1_hex.txt",
        128
    )
    print("\nCMD1 preview:")
    preview_hex_ascii(DECODED_DIR / "cmd1_hex.txt", 256)
    
    # CMD2 - Main payload (63,958 bytes)
    decrypt_xor(
        EXPORTS_DIR / "dat2_1_16bit.bin",
        EXPORTS_DIR / "dat2_2.bin",
        EXPORTS_DIR / "dat2_3.bin",
        DECODED_DIR / "cmd2_hex.txt",
        63958
    )
    print("\nCMD2 preview (first 256 bytes):")
    preview_hex_ascii(DECODED_DIR / "cmd2_hex.txt", 256)
    
    # CMD3 - Cleanup/trigger (60 bytes)
    decrypt_xor(
        EXPORTS_DIR / "dat3_1_16bit.bin",
        EXPORTS_DIR / "dat3_2.bin",
        EXPORTS_DIR / "dat3_3.bin",
        DECODED_DIR / "cmd3_hex.txt",
        60
    )
    print("\nCMD3 preview:")
    preview_hex_ascii(DECODED_DIR / "cmd3_hex.txt", 256)


if __name__ == "__main__":
    main()