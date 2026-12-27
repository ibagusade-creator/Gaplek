import struct

ISO = "/storage/emulated/0/MostWanted/NFSBLACKp.iso"

with open(ISO, "rb") as f:
    f.seek(0x10000)
    sig = f.read(20)
    if sig != b"MICROSOFT*XBOX*MEDIA":
        raise SystemExit("Bukan XDVDFS yang dikenali")

    f.seek(0x10014)
    root_sector, root_size = struct.unpack("<II", f.read(8))

    print("XDVDFS:", sig.decode())
    print("Root sector:", hex(root_sector))
    print("Root size:", root_size)

    def walk(sector, size, path=""):
        f.seek(sector * 2048)
        data = f.read(size)
        pos = 0

        while pos + 14 <= len(data):
            left, right, start, length = struct.unpack_from("<IIII", data, pos)
            name_len = data[pos + 12]
            flags = data[pos + 13]
            end = pos + 14 + name_len

            if name_len == 0 or end > len(data):
                break

            name = data[pos + 14:end].decode("ascii", "replace")
            full = path + name
            is_dir = bool(flags & 0x10)

            print(("DIR  " if is_dir else "FILE "), full,
                  "sector=", hex(start), "size=", length)

            if is_dir and length:
                walk(start, length, full + "/")

            pos = (end + 3) & ~3

    walk(root_sector, root_size)
