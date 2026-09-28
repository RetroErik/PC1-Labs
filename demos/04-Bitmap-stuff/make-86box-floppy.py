"""Build a 720 KB FAT12 data floppy for the isolated 86Box test machine."""

from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
DEST = Path(sys.argv[1])
FILES = {
    "D8C86.COM": HERE / "D8C86.COM",
    "D9B86.COM": HERE / "D9B86.COM",
    "CB86C.COM": HERE.parents[2] / "86Box-V6355D-Driver" / "tests" / "colorbar" / "CB86C.COM",
    "CB86H.COM": HERE.parents[2] / "86Box-V6355D-Driver" / "tests" / "colorbar" / "CB86H.COM",
    "BANDS.BMP": HERE / "bands.bmp",
    "ANOMALY.BMP": HERE / "Anomaly.bmp",
    "TALL_C64.BMP": HERE / "Tall images for scroll testing" / "Tall_C64.bmp",
}

# 720 KB floppy: 512-byte sectors, two sectors/cluster, two 3-sector FATs.
SECTOR = 512
CLUSTER = 1024
FAT_START = 1 * SECTOR
FAT_SIZE = 3 * SECTOR
ROOT_START = (1 + 2 * 3) * SECTOR
DATA_START = (1 + 2 * 3 + 7) * SECTOR
image = bytearray(720 * 1024)
boot = memoryview(image)[:SECTOR]
boot[:3] = b"\xEB\x3C\x90"
boot[3:11] = b"PC1LABS "
struct.pack_into("<HBHBHHBHHHII", boot, 11, 512, 2, 1, 2, 112, 1440, 0xF9, 3, 9, 2, 0, 0)
boot[510:512] = b"\x55\xAA"
fat = bytearray(FAT_SIZE)
fat[:3] = b"\xF9\xFF\xFF"
next_cluster = 2


def set_fat12(cluster: int, value: int) -> None:
    offset = cluster + cluster // 2
    if cluster & 1:
        fat[offset] = (fat[offset] & 0x0F) | ((value & 0x0F) << 4)
        fat[offset + 1] = value >> 4
    else:
        fat[offset] = value & 0xFF
        fat[offset + 1] = (fat[offset + 1] & 0xF0) | ((value >> 8) & 0x0F)


for index, (name, path) in enumerate(FILES.items()):
    data = path.read_bytes()
    count = (len(data) + CLUSTER - 1) // CLUSTER
    first = next_cluster if count else 0
    for i in range(count):
        cluster = next_cluster + i
        set_fat12(cluster, cluster + 1 if i + 1 < count else 0xFFF)
        start = DATA_START + (cluster - 2) * CLUSTER
        image[start:start + CLUSTER] = data[i * CLUSTER:(i + 1) * CLUSTER].ljust(CLUSTER, b"\0")
    next_cluster += count
    stem, suffix = name.split(".")
    entry = ROOT_START + index * 32
    image[entry:entry + 11] = stem.ljust(8).encode("ascii") + suffix.ljust(3).encode("ascii")
    image[entry + 11] = 0x20
    struct.pack_into("<HI", image, entry + 26, first, len(data))
    print(f"{name}: {len(data)} bytes, cluster {first}")

assert next_cluster < 715
image[FAT_START:FAT_START + FAT_SIZE] = fat
image[FAT_START + FAT_SIZE:FAT_START + 2 * FAT_SIZE] = fat
if DEST.exists():
    raise FileExistsError(DEST)
DEST.write_bytes(image)
print(f"Wrote {DEST} ({len(image)} bytes)")
