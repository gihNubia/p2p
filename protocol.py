import json
import base64

def pack_message(msg_type, **kwargs):
    msg = {"type": msg_type}
    msg.update(kwargs)
    if "data" in msg:
        msg["data"] = base64.b64encode(msg["data"]).decode()
    return json.dumps(msg).encode()

def unpack_message(raw):
    msg = json.loads(raw.decode())
    if "data" in msg:
        msg["data"] = base64.b64decode(msg["data"])
    return msg
