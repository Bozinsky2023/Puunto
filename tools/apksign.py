#!/usr/bin/env python3
"""
APK Signature Scheme v2 signer (RSA-2048, SHA-256) + verifier.

  python3 tools/apksign.py sign   in.apk out.apk keystore.p12 alias
  python3 tools/apksign.py verify out.apk

The keystore password is read from the env var PUUNTO_KEYSTORE_PASSWORD.
"""
import hashlib, os, struct, sys
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography import x509

V2_ID = 0x7109871A
ALGO_RSA_PKCS1_SHA256 = 0x0103
MAGIC = b"APK Sig Block 42"
CHUNK = 1024 * 1024

def lp(b):
    return struct.pack("<I", len(b)) + b

def find_eocd(data):
    i = data.rfind(b"PK\x05\x06")
    if i < 0:
        raise ValueError("EOCD not found")
    cd_size, cd_off = struct.unpack_from("<II", data, i + 12)
    return i, cd_off, cd_size

def chunked_digest(sections):
    digests = []
    for s in sections:
        for o in range(0, len(s), CHUNK):
            c = s[o:o + CHUNK]
            digests.append(hashlib.sha256(b"\xa5" + struct.pack("<I", len(c)) + c).digest())
    return hashlib.sha256(b"\x5a" + struct.pack("<I", len(digests)) + b"".join(digests)).digest()

def sign(inp, out, ks, alias):
    pw = os.environ["PUUNTO_KEYSTORE_PASSWORD"].encode()
    key, cert, _ = pkcs12.load_key_and_certificates(open(ks, "rb").read(), pw)
    data = open(inp, "rb").read()
    eocd, cd_off, cd_size = find_eocd(data)
    contents, cd, eocd_b = data[:cd_off], data[cd_off:eocd], bytearray(data[eocd:])
    # EOCD's CD offset must point to the signing block start for digesting
    struct.pack_into("<I", eocd_b, 16, cd_off)
    digest = chunked_digest([contents, cd, bytes(eocd_b)])
    cert_der = cert.public_bytes(serialization.Encoding.DER)
    signed_data = lp(lp(struct.pack("<I", ALGO_RSA_PKCS1_SHA256) + lp(digest))) + lp(lp(cert_der)) + lp(b"")
    sig = key.sign(signed_data, padding.PKCS1v15(), hashes.SHA256())
    pub = key.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    signer = lp(signed_data) + lp(lp(struct.pack("<I", ALGO_RSA_PKCS1_SHA256) + lp(sig))) + lp(pub)
    value = lp(lp(signer))
    pair = struct.pack("<Q", 4 + len(value)) + struct.pack("<I", V2_ID) + value
    size = len(pair) + 8 + 16
    block = struct.pack("<Q", size) + pair + struct.pack("<Q", size) + MAGIC
    new_eocd = bytearray(data[eocd:])
    struct.pack_into("<I", new_eocd, 16, cd_off + len(block))
    open(out, "wb").write(contents + block + cd + bytes(new_eocd))
    fp = hashlib.sha256(cert_der).hexdigest()
    print("signed", out, "cert SHA-256", ":".join(fp[i:i+2] for i in range(0, 64, 2)).upper())

def rd(b, o):
    n = struct.unpack_from("<I", b, o)[0]
    return b[o + 4:o + 4 + n], o + 4 + n

def verify(path):
    data = open(path, "rb").read()
    eocd, cd_off, cd_size = find_eocd(data)
    assert data[cd_off - 16:cd_off] == MAGIC, "no APK Signing Block"
    size = struct.unpack_from("<Q", data, cd_off - 24)[0]
    bstart = cd_off - size - 8
    assert struct.unpack_from("<Q", data, bstart)[0] == size
    o, v2 = bstart + 8, None
    while o < cd_off - 24:
        ln, pid = struct.unpack_from("<QI", data, o)
        if pid == V2_ID:
            v2 = data[o + 12:o + 8 + ln]
        o += 8 + ln
    assert v2, "no v2 block"
    signers, _ = rd(v2, 0)
    signer, _ = rd(signers, 0)
    sd, p = rd(signer, 0)
    sigs, p = rd(signer, p)
    pub, p = rd(signer, p)
    s0, _ = rd(sigs, 0)
    algo = struct.unpack_from("<I", s0)[0]
    sig, _ = rd(s0, 4)
    pk = serialization.load_der_public_key(pub)
    pk.verify(sig, sd, padding.PKCS1v15(), hashes.SHA256())
    digs, q = rd(sd, 0)
    certs, q = rd(sd, q)
    d0, _ = rd(digs, 0)
    dg, _ = rd(d0, 4)
    eocd_b = bytearray(data[eocd:])
    struct.pack_into("<I", eocd_b, 16, bstart)
    calc = chunked_digest([data[:bstart], data[cd_off:eocd], bytes(eocd_b)])
    assert calc == dg, "digest mismatch"
    c0, _ = rd(certs, 0)
    cert = x509.load_der_x509_certificate(rd(c0, 0)[0] if False else c0)
    assert cert.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo) == pub
    print("v2 signature OK:", cert.subject.rfc4514_string(), "algo 0x%04x" % algo)

if __name__ == "__main__":
    if sys.argv[1] == "sign":
        sign(*sys.argv[2:6])
    else:
        verify(sys.argv[2])
