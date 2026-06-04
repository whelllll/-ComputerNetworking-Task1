import struct
from datetime import datetime

TYPE_INIT = 0x01
TYPE_AGREE = 0x02
TYPE_REQUEST = 0x03
TYPE_ANSWER = 0x04

HEADER_FMT = '!BI'
HEADER_SIZE = 5

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]   # 精确到毫秒
    line = f"[{ts}] {msg}"
    with open("run_log.txt", "a", encoding="utf-8") as f:       # "a"=追加，不覆盖
        f.write(line + "\n")
    print(line) 

def pack_initialization(n):
    return struct.pack(HEADER_FMT, TYPE_INIT, n)

def pack_agree():
    return struct.pack(HEADER_FMT, TYPE_AGREE, 0)

def pack_reverse_request(data):
    return struct.pack(HEADER_FMT, TYPE_REQUEST, len(data)) + data

def pack_reverse_answer(data):
    return struct.pack(HEADER_FMT, TYPE_ANSWER, len(data)) + data

def unpack_initialization(data):
    typ, n = struct.unpack(HEADER_FMT, data[:HEADER_SIZE])
    return n

def is_agree(data):
    return data[0] == TYPE_AGREE

def unpack_reverse_request(data):
    typ, length = struct.unpack(HEADER_FMT, data[:HEADER_SIZE])
    return data[HEADER_SIZE:HEADER_SIZE + length]

def unpack_reverse_answer(data):
    typ, length = struct.unpack(HEADER_FMT, data[:HEADER_SIZE])
    return data[HEADER_SIZE:HEADER_SIZE + length]

def recv_exact(sock,n):
    buf = b""#空字节
    while len(buf)<n:
        chunk = sock.recv(n-len(buf))
        if not chunk:#如果空了，说明链接断了
            raise ConnectionError("链接断了")
        buf += chunk
    return buf