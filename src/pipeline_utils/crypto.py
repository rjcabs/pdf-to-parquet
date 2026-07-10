import hashlib

def get_md5_hash(pdf_file):
    """Calculates the MD5 hash of a file in 4KB chunks."""
    md5_hash = hashlib.md5()
    with open(pdf_file, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            md5_hash.update(byte_block)
    return md5_hash.hexdigest()
