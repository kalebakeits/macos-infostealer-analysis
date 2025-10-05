# Ghidra export script - extracts encrypted command arrays from binary
# Set OUTPUT_DIR to your local path before running
from java.io import FileOutputStream

OUTPUT_DIR = None  # UPDATE THIS: e.g., "/path/to/your/project/raw/1.GhidraCMDExports/"

if OUTPUT_DIR is None:
    raise Exception("OUTPUT_DIR must be set! Update with your local path.")

def export_bytes(addr_str, length, filename):
    addr = toAddr(addr_str)
    bytes_data = getBytes(addr, length)
    outpath = OUTPUT_DIR + filename
    fos = FileOutputStream(outpath)
    fos.write(bytes_data)
    fos.close()
    print("Exported {} bytes to {}".format(len(bytes_data), outpath))

# CMD1: A is 16-bit (256 bytes), B and C are 8-bit (128 bytes each)
export_bytes("0x100040168", 256, "dat1_1_16bit.bin")  # A: 16-bit
export_bytes("0x1000402e8", 128, "dat1_2.bin")        # B: 8-bit
export_bytes("0x100040268", 128, "dat1_3.bin")        # C: 8-bit

# CMD2: A is 16-bit (127916 bytes), B and C are 8-bit (63958 bytes each)
export_bytes("0x100001a10", 127916, "dat2_1_16bit.bin")  # A: 16-bit (63958*2)
export_bytes("0x100030792", 63958, "dat2_2.bin")          # B: 8-bit
export_bytes("0x100020dbc", 63958, "dat2_3.bin")          # C: 8-bit

# CMD3: A is 16-bit (120 bytes), B and C are 8-bit (60 bytes each)
export_bytes("0x100040368", 120, "dat3_1_16bit.bin")  # A: 16-bit (60*2)
export_bytes("0x10004041c", 60, "dat3_2.bin")          # B: 8-bit
export_bytes("0x1000403e0", 60, "dat3_3.bin")          # C: 8-bit