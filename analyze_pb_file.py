import zlib
import gzip
import zipfile

pb_path = r"C:\Users\abdul\.gemini\antigravity-ide\conversations\194e87e6-8bca-41b6-8201-83d651857b1f.pb"

with open(pb_path, 'rb') as f:
    data = f.read()

# Let's try raw zlib decompression (ignoring headers)
try:
    dec = zlib.decompress(data)
    print("Decompressed with zlib! New size:", len(dec))
except Exception as e:
    print("Failed raw zlib:", e)

# Let's try zlib with wbits = -15
try:
    dec = zlib.decompress(data, -15)
    print("Decompressed with zlib (wbits=-15)! New size:", len(dec))
except Exception as e:
    print("Failed zlib (wbits=-15):", e)

# Let's try zlib with wbits = 16+MAX_WBITS (gzip)
try:
    dec = zlib.decompress(data, 16 + zlib.MAX_WBITS)
    print("Decompressed with zlib (gzip)! New size:", len(dec))
except Exception as e:
    print("Failed zlib (gzip):", e)

# Let's try gzip
try:
    dec = gzip.decompress(data)
    print("Decompressed with gzip! New size:", len(dec))
except Exception as e:
    print("Failed gzip:", e)
