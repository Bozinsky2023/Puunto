#!/usr/bin/env python3
"""
Puunto - minimal, dependency-free APK builder for resource-only
Watch Face Format (WFF) apps.  It replaces aapt2 + zipalign for this
project when the Android SDK is not available.

  python3 tools/apkbuild.py app/src/main out/puunto-unsigned.apk

Produces: binary AndroidManifest.xml, resources.arsc, compiled res/xml,
raw/font/drawable files, 4-byte aligned, all entries STORED.
(Official build path: Gradle + Android SDK, see README.)
"""
import os, re, struct, sys, zlib
import xml.etree.ElementTree as ET

PACKAGE = "com.puunto.watchface"
VERSION_CODE = 14
VERSION_NAME = "1.0.13"
MIN_SDK = 33
TARGET_SDK = 33
ANDROID_NS = "http://schemas.android.com/apk/res/android"

# android framework attribute ids
ATTR_IDS = {
    "label": 0x01010001, "icon": 0x01010002, "name": 0x01010003,
    "hasCode": 0x0101000c, "value": 0x01010024, "required": 0x0101028e,
    "minSdkVersion": 0x0101020c, "targetSdkVersion": 0x01010270,
    "versionCode": 0x0101021b, "versionName": 0x0101021c,
    "compileSdkVersion": 0x01010572, "compileSdkVersionCodename": 0x01010573,
}

T_REF, T_STRING, T_INT_DEC, T_BOOL = 0x01, 0x03, 0x10, 0x12

# ------------------------------------------------------------------ pools
def u8len(n):
    return bytes([n]) if n < 0x80 else bytes([0x80 | (n >> 8), n & 0xFF])

def string_pool(strings):
    offs, data = [], b""
    for s in strings:
        b = s.encode("utf-8")
        offs.append(len(data))
        data += u8len(len(s)) + u8len(len(b)) + b + b"\x00"
    while len(data) % 4:
        data += b"\x00"
    hsize = 28
    strings_start = hsize + 4 * len(strings)
    size = strings_start + len(data)
    hdr = struct.pack("<HHIIIIII", 0x0001, hsize, size, len(strings), 0, 0x100, strings_start, 0)
    return hdr + b"".join(struct.pack("<I", o) for o in offs) + data

class Pool:
    def __init__(self):
        self.items, self.idx = [], {}
    def add(self, s):
        if s not in self.idx:
            self.idx[s] = len(self.items); self.items.append(s)
        return self.idx[s]

# ------------------------------------------------------------------ resources
TYPE_DIRS = {"drawable": "drawable", "font": "font", "raw": "raw", "xml": "xml"}

class Resources:
    def __init__(self, resdir):
        self.resdir = resdir
        self.types = {}  # type -> {name: (kind, value)}
        self.files = []  # (zip path, local path, type)
        for d in sorted(os.listdir(resdir)):
            full = os.path.join(resdir, d)
            base = d.split("-")[0]
            if base == "values":
                for f in sorted(os.listdir(full)):
                    root = ET.parse(os.path.join(full, f)).getroot()
                    for el in root:
                        t = el.tag
                        val = "".join(el.itertext()).strip()
                        self.types.setdefault(t, {})[el.get("name")] = val
            elif base in TYPE_DIRS:
                for f in sorted(os.listdir(full)):
                    name = os.path.splitext(f)[0]
                    zpath = f"res/{d}/{f}"
                    self.types.setdefault(base, {})[name] = ("file", zpath, d)
                    self.files.append((zpath, os.path.join(full, f), base))
        self.type_names = sorted(self.types)
        self.ids = {}
        for ti, t in enumerate(self.type_names):
            for ei, n in enumerate(sorted(self.types[t])):
                self.ids[(t, n)] = 0x7F000000 | ((ti + 1) << 16) | ei

    def ref(self, s):
        m = re.fullmatch(r"@(\w+)/(\w+)", s)
        if not m or (m.group(1), m.group(2)) not in self.ids:
            raise ValueError("unresolved reference " + s)
        return self.ids[(m.group(1), m.group(2))]

    def arsc(self):
        gpool = Pool()
        values = {}
        for t in self.type_names:
            for n in sorted(self.types[t]):
                v = self.types[t][n]
                if isinstance(v, tuple):
                    values[(t, n)] = (T_STRING, gpool.add(v[1]))
                elif t == "integer":
                    values[(t, n)] = (T_INT_DEC, int(v))
                elif t == "bool":
                    values[(t, n)] = (T_BOOL, 0xFFFFFFFF if v == "true" else 0)
                else:
                    values[(t, n)] = (T_STRING, gpool.add(v))
        keys = Pool()
        chunks = b""
        for ti, t in enumerate(self.type_names):
            names = sorted(self.types[t])
            for n in names:
                keys.add(n)
            tid = ti + 1
            spec = struct.pack("<HHIBBHI", 0x0202, 16, 16 + 4 * len(names), tid, 0, 0, len(names))
            spec += b"\x00\x00\x00\x00" * len(names)
            config = bytearray(64)
            struct.pack_into("<I", config, 0, 64)
            dirs = {v[2] for v in self.types[t].values() if isinstance(v, tuple)}
            if any(d.endswith("-nodpi") for d in dirs):
                struct.pack_into("<H", config, 14, 0xFFFF)  # density = nodpi
            entries, offs = b"", []
            for n in names:
                offs.append(len(entries))
                typ, data = values[(t, n)]
                entries += struct.pack("<HHI", 8, 0, keys.idx[n]) + struct.pack("<HBBI", 8, 0, typ, data)
            hsize = 20 + 64
            start = hsize + 4 * len(names)
            body = struct.pack("<BBHII", tid, 0, 0, len(names), start) + bytes(config)
            typ_chunk = struct.pack("<HHI", 0x0201, hsize, start + len(entries)) + body
            typ_chunk += b"".join(struct.pack("<I", o) for o in offs) + entries
            chunks += spec + typ_chunk
        tpool = string_pool(self.type_names)
        kpool = string_pool(keys.items)
        name16 = PACKAGE.encode("utf-16-le").ljust(256, b"\x00")
        phsize = 288
        pkg_body = struct.pack("<I", 0x7F) + name16 + struct.pack(
            "<IIIII", phsize, len(self.type_names), phsize + len(tpool), len(keys.items), 0)
        pkg = struct.pack("<HHI", 0x0200, phsize, phsize + len(tpool) + len(kpool) + len(chunks))
        pkg += pkg_body + tpool + kpool + chunks
        g = string_pool(gpool.items)
        return struct.pack("<HHII", 0x0002, 12, 12 + len(g) + len(pkg), 1) + g + pkg

# ------------------------------------------------------------------ binary XML
BOOL_ATTRS = {"hasCode", "required"}
INT_ATTRS = {"minSdkVersion", "targetSdkVersion", "versionCode", "compileSdkVersion"}

def compile_xml(root, res):
    """root: ElementTree element. Returns AXML bytes."""
    # collect strings: android attribute names first (resource map)
    attr_names = []
    def walk(e):
        for k in e.attrib:
            if k.startswith("{" + ANDROID_NS + "}"):
                n = k.split("}")[1]
                if n not in attr_names:
                    attr_names.append(n)
        for c in e:
            walk(c)
    walk(root)
    attr_names.sort(key=lambda n: ATTR_IDS[n])
    pool = Pool()
    for n in attr_names:
        pool.add(n)
    uses_android = bool(attr_names)
    if uses_android:
        p_prefix, p_uri = pool.add("android"), pool.add(ANDROID_NS)
    nodes = b""
    line = [1]

    def attr_value(name, val, is_android):
        if val.startswith("@"):
            return 0xFFFFFFFF, T_REF, res.ref(val)
        if is_android and name in BOOL_ATTRS:
            return 0xFFFFFFFF, T_BOOL, 0xFFFFFFFF if val == "true" else 0
        if is_android and (name in INT_ATTRS or (name == "value" and re.fullmatch(r"-?\d+", val))):
            return 0xFFFFFFFF, T_INT_DEC, int(val) & 0xFFFFFFFF
        if is_android and name == "value" and val in ("true", "false"):
            return 0xFFFFFFFF, T_BOOL, 0xFFFFFFFF if val == "true" else 0
        i = pool.add(val)
        return i, T_STRING, i

    def emit(e):
        nonlocal nodes
        attrs = []
        for k, v in e.attrib.items():
            if k.startswith("{" + ANDROID_NS + "}"):
                n = k.split("}")[1]
                raw, typ, data = attr_value(n, v, True)
                attrs.append((ATTR_IDS[n], p_uri, pool.add(n), raw, typ, data))
            else:
                raw, typ, data = attr_value(k, v, False)
                attrs.append((0xFFFFFFFF + 1, 0xFFFFFFFF, pool.add(k), raw, typ, data))
        attrs.sort(key=lambda a: (a[0], a[2]))
        name = pool.add(e.tag)
        body = struct.pack("<IIHHHHHH", 0xFFFFFFFF, name, 20, 20, len(attrs), 0, 0, 0)
        for _, ns, nm, raw, typ, data in attrs:
            body += struct.pack("<IIIHBBI", ns, nm, raw, 8, 0, typ, data)
        nodes += struct.pack("<HHIII", 0x0102, 16, 16 + len(body), line[0], 0xFFFFFFFF) + body
        line[0] += 1
        for c in e:
            emit(c)
        nodes += struct.pack("<HHIIIII", 0x0103, 16, 24, line[0], 0xFFFFFFFF, 0xFFFFFFFF, name)
        line[0] += 1

    emit(root)
    if uses_android:
        ns_start = struct.pack("<HHIIIII", 0x0100, 16, 24, 1, 0xFFFFFFFF, p_prefix, p_uri)
        ns_end = struct.pack("<HHIIIII", 0x0101, 16, 24, line[0], 0xFFFFFFFF, p_prefix, p_uri)
        nodes = ns_start + nodes + ns_end
    sp = string_pool(pool.items)
    rmap = struct.pack("<HHI", 0x0180, 8, 8 + 4 * len(attr_names)) + b"".join(
        struct.pack("<I", ATTR_IDS[n]) for n in attr_names)
    body = sp + rmap + nodes
    return struct.pack("<HHI", 0x0003, 8, 8 + len(body)) + body

def build_manifest(path, res):
    ET.register_namespace("android", ANDROID_NS)
    root = ET.parse(path).getroot()
    A = "{%s}" % ANDROID_NS
    root.set(A + "versionCode", str(VERSION_CODE))
    root.set(A + "versionName", VERSION_NAME)
    root.set(A + "compileSdkVersion", "34")
    root.set("package", PACKAGE)
    root.set("platformBuildVersionCode", "34")
    root.set("platformBuildVersionName", "14")
    sdk = ET.Element("uses-sdk", {A + "minSdkVersion": str(MIN_SDK), A + "targetSdkVersion": str(TARGET_SDK)})
    root.insert(0, sdk)
    # Resolve the integer reference used in the Gradle manifest into a literal.
    for el in root.iter("property"):
        v = el.get(A + "value")
        if v and v.startswith("@integer/"):
            el.set(A + "value", res.types["integer"][v.split("/")[1]])
    return compile_xml(root, res)

# ------------------------------------------------------------------ zip
def write_zip(out, entries, align=4):
    """entries: list of (name, bytes). All STORED, data 4-byte aligned."""
    buf, central = bytearray(), bytearray()
    for name, data in entries:
        nb = name.encode()
        crc = zlib.crc32(data) & 0xFFFFFFFF
        off = len(buf)
        pad = (align - (off + 30 + len(nb)) % align) % align
        extra = b"\x00" * pad
        buf += struct.pack("<IHHHHHIIIHH", 0x04034B50, 10, 0, 0, 0, 0x21, crc, len(data), len(data), len(nb), len(extra))
        buf += nb + extra + data
        central += struct.pack("<IHHHHHHIIIHHHHHII", 0x02014B50, 10, 10, 0, 0, 0, 0x21, crc, len(data), len(data),
                               len(nb), 0, 0, 0, 0, 0, off) + nb
    cd_off = len(buf)
    buf += central
    buf += struct.pack("<IHHHHIIH", 0x06054B50, 0, 0, len(entries), len(entries), len(central), cd_off, 0)
    with open(out, "wb") as f:
        f.write(buf)

def main(src, out):
    res = Resources(os.path.join(src, "res"))
    entries = [("AndroidManifest.xml", build_manifest(os.path.join(src, "AndroidManifest.xml"), res)),
               ("resources.arsc", res.arsc())]
    for zpath, local, t in res.files:
        data = open(local, "rb").read()
        if t == "xml":
            data = compile_xml(ET.fromstring(data), res)
        entries.append((zpath, data))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    write_zip(out, entries)
    for (t, n), i in sorted(res.ids.items(), key=lambda x: x[1]):
        print(f"0x{i:08x} {t}/{n}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
