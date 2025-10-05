#!/usr/bin/env python3
"""
3.FinalDecode.py - Custom base64-variant decoder

Decodes CMD2 and CMD3 using CMD1 as the charset. The malware uses a 6-bit 
encoding scheme where CMD1 (64 unique characters) defines the alphabet for
decoding the main payload (CMD2) and cleanup script (CMD3).

Algorithm matches FUN_1000008d4() in the binary:
- Each character maps to a 6-bit value (0-63)
- Bits accumulate: buffer = value | (buffer << 6)
- Extract bytes when 8+ bits available
"""

from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
RAW_DIR = SCRIPT_DIR.parent / "raw"
PLAINTEXT_DIR = RAW_DIR / "3.PlainTextCMD"
DECODED_DIR = SCRIPT_DIR.parent / "decoded"


def decode(data, charset):
    """Decode custom base64-variant using given charset"""
    decode_map = {char: idx for idx, char in enumerate(charset)}
    
    result = bytearray()
    bit_buffer = 0
    bit_count = 0
    
    for char in data:
        if char not in decode_map:
            continue
        
        value = decode_map[char]
        bit_buffer = value | (bit_buffer << 6)
        bit_count += 6
        
        while bit_count >= 8:
            bit_count -= 8
            byte_value = (bit_buffer >> bit_count) & 0xFF
            result.append(byte_value)
    
    return bytes(result)


def main():
    DECODED_DIR.mkdir(exist_ok=True)
    
    # CMD1 contains the 64-character charset
    charset = (PLAINTEXT_DIR / "cmd1_charset.txt").read_text().strip()
    print(f"[+] Using charset from CMD1 ({len(charset)} chars)")
    print(f"    {charset}\n")
    
    # Decode CMD2 (main payload)
    cmd2_data = (PLAINTEXT_DIR / "cmd2_encoded.txt").read_text().strip()
    decoded2 = decode(cmd2_data, charset)
    (DECODED_DIR / "cmd2_final.sh").write_bytes(decoded2)
    
    print(f"[+] CMD2: {len(cmd2_data)} chars → {len(decoded2)} bytes")
    if b'#!/' in decoded2[:10] or b'bash' in decoded2[:200] or b'curl' in decoded2[:200]:
        print("    ✓ Shell script detected")
        print(f"\n{decoded2[:500].decode('utf-8', errors='replace')}\n")
    else:
        print(f"    First 200 bytes:\n{decoded2[:200]}\n")
    
    # Decode CMD3 (cleanup/trigger)
    cmd3_data = (PLAINTEXT_DIR / "cmd3_encoded.txt").read_text().strip()
    decoded3 = decode(cmd3_data, charset)
    (DECODED_DIR / "cmd3_final.sh").write_bytes(decoded3)
    
    print(f"[+] CMD3: {len(cmd3_data)} chars → {len(decoded3)} bytes")
    print(f"    {decoded3.decode('utf-8', errors='replace')}")


if __name__ == "__main__":
    main()