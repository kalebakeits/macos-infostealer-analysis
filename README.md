# macOS Cryptocurrency Stealer Analysis

## Introduction

This repository contains a technical analysis of a macOS malware sample discovered through malicious advertising. The malware is a cryptocurrency-focused infostealer that targets browser wallets, desktop wallet applications, and user credentials.

The analysis documents the complete reverse engineering process:
- How the malware is delivered to victims
- The obfuscation techniques used to hide the payload
- The custom encryption scheme protecting embedded commands
- The full functionality of the decoded AppleScript payload

## Structure

### 🔗 [How to Get Infected](writeup/1.HowToGetInfected.md)

Documents the delivery mechanism: a fake software installer page served through malicious advertisements. Users are instructed to run a curl command that downloads and executes the malware binary.

**Key Points:**
- Distribution: Malicious advertisements
- Delivery: Fake "system update" installation page
- Downloads binary from `babhale.com/get13/update`
- Binary is a universal Mach-O (x86_64 + arm64)

---

### 🔗 [Reverse Engineering the Binary](writeup/2.ReverseEngineeringTheBinary.md)

Technical walkthrough of extracting and decoding three embedded commands from the binary using Ghidra. Explains the custom obfuscation scheme and the decryption process.

**Key Points:**
- Three commands embedded in the binary's data sections
- Multi-layer obfuscation: XOR encryption → hex encoding → custom base64 variant
- CMD1 contains a 64-character charset used to decode CMD2 and CMD3
- Assembly analysis required due to decompiler limitations
- Complete Python implementation of the decryption pipeline

**Process:**
1. Export encrypted data arrays from Ghidra
2. XOR decryption: `output = ((A - B) & 0xFF) ^ C`
3. Hex decode: Convert ASCII hex to binary
4. Base64-variant decode: Using CMD1 charset

---

### 🔗 [Encryption Scheme Analysis](writeup/3.EncryptionSchemeAnalysis.md)

Detailed technical breakdown of the custom obfuscation algorithm used to hide the embedded commands.

**Key Points:**
- Custom algorithm (not standard encryption)
- Data split across three arrays (A: 16-bit, B: 8-bit, C: 8-bit)
- Encryption: `A = (Plaintext ^ C) + B`
- Decryption: `Plaintext = ((A - B) & 0xFF) ^ C`
- Arrays stored directly in binary (extractable with Ghidra)
- Purpose: Obfuscation for AV evasion, not security

---

### 🔗 [Payload Analysis](writeup/4.PayloadAnalysis.md)

Complete functional analysis of the decoded AppleScript payload (CMD2), documenting what the malware does once executed.

**Targets:**
- **Browsers**: 12 Chromium-based + 3 Firefox-based browsers
- **Extensions**: 283 cryptocurrency browser extension IDs
- **Desktop Wallets**: 17 applications (Electrum, Exodus, Ledger Live, Bitcoin Core, etc.)
- **System Data**: Keychain, Apple Notes, Safari/browser cookies
- **Applications**: Telegram, OpenVPN
- **Files**: Desktop/Documents/Downloads (wallet, key, pdf, doc, json extensions)

**Functionality:**
1. Hides Terminal window
2. Prompts for user password via fake "System Preferences" dialog
3. Collects browser data, wallets, credentials, and files
4. Packages everything into a ZIP file
5. Uploads to C2 server: `http://45.94.47.143/contact`
6. Downloads and installs persistent backdoor
7. Replaces Ledger Live app with trojanised version (if installed)

**Persistence:**
- LaunchDaemon: `com.finder.helper`
- Runs at boot with KeepAlive
- Downloads backdoor from `https://halesmp.com/zxc/app`

---

## Scripts

### Ghidra Scripts

**[`ghidra_scripts/1.GetEmbededCommands.py`](ghidra_scripts/1.GetEmbededCommands.py)**

Exports the encrypted data arrays from the binary at specific addresses. Run this in Ghidra's Script Manager.

### Python Decryption Pipeline

**[`scripts/1.Decrypt.py`](scripts/1.Decrypt.py)**

XOR decryption: Implements the `(A - B) ^ C` algorithm from the binary's `entry()` function.

```bash
python3 scripts/1.Decrypt.py
```

**[`scripts/2.DecodeHexASCII.py`](scripts/2.DecodeHexASCII.py)**

Hex decoder: Converts hex ASCII strings to binary (e.g., `"3d70"` → `0x3d 0x70`).

```bash
python3 scripts/2.DecodeHexASCII.py
```

**[`scripts/3.FinalDecode.py`](scripts/3.FinalDecode.py)**

Base64-variant decoder: Uses CMD1 charset to decode CMD2 and CMD3 into executable scripts.

```bash
python3 scripts/3.FinalDecode.py
```

---

## Decoded Output

### `decoded/cmd2_final.sh`
Main payload: 23,984-byte AppleScript that steals data and installs persistence.

### `decoded/cmd3_final.sh`
Cleanup script: `disown; pkill Terminal` (hides execution).

---

## Network Infrastructure

| Type | Value |
|------|-------|
| Installer Script | `https://cogideotekblablivefox.monster/install.sh` |
| Malware Binary | `https://babhale.com/get13/update` |
| C2 Server | `45.94.47.143` |
| Upload Endpoint | `http://45.94.47.143/contact` |
| Payload Domain | `halesmp.com` |
| Backdoor Download | `https://halesmp.com/zxc/app` |
| Ledger Trojan | `https://halesmp.com/zxc/app.zip` |

---

## Key Findings

1. **Custom Obfuscation**: The malware uses a novel three-array XOR scheme combined with hex encoding and a custom base64 variant to hide its payload.

2. **Self-Contained Decryption**: CMD1 serves as the decryption key for CMD2/CMD3, meaning the charset itself is obfuscated within the binary.

3. **Cryptocurrency Focus**: Targets 300 different wallet types (283 browser extensions + 17 desktop applications), showing a clear focus on cryptocurrency theft.

4. **Social Engineering**: Uses a fake "System Preferences" password dialog to obtain user credentials, which are then used for:
   - Installing root-level persistence
   - Decrypting browser passwords
   - Accessing Keychain
   - Replacing applications with sudo

5. **Persistent Backdoor**: Installs a LaunchDaemon that runs at boot and survives across reboots, providing ongoing access to the compromised system.

6. **Application Replacement**: Specifically targets Ledger Live (hardware wallet management software) for replacement with a trojanised version.

---

## Conclusion

This malware represents a sophisticated, cryptocurrency-focused attack that combines:
- Custom obfuscation to evade static analysis
- Social engineering to obtain system credentials
- Comprehensive data collection targeting 300+ wallet types
- Persistent backdoor installation
- Application trojanisation

The multi-stage decryption process and the breadth of targeted applications demonstrate significant effort in both evasion and maximising the attack surface for cryptocurrency theft. The use of AppleScript allows the malware to leverage macOS-native functionality while maintaining a relatively simple codebase.

The analysis demonstrates that even heavily obfuscated malware can be fully decoded through systematic reverse engineering, providing insight into the threat landscape targeting cryptocurrency users on macOS.
