import hashlib
import datetime

def sha256sum(filename):
    h = hashlib.sha256()
    with open(filename, 'rb') as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

def log(peer_id, message):
    print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] [{peer_id}] {message}")
