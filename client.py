import socket
import random, sys, os
from protocol import (pack_initialization, pack_reverse_request, recv_exact,
                      HEADER_SIZE, is_agree, log, unpack_header, TYPE_ANSWER)

def generate_chunks(file_size, lmin, lmax, seed):
    random.seed(seed)
    chunks = []
    remaining = file_size
    while remaining > lmax:
        chunk_len = random.randint(lmin, lmax)
        chunks.append(chunk_len)
        remaining -= chunk_len
    if remaining > 0:
        chunks.append(remaining)
    return chunks

# ===== 参数解析与校验 =====
if len(sys.argv) != 7:
    print("用法: py client.py <serverIP> <serverPort> <Lmin> <Lmax> <chunk_seed> <input_file>")
    sys.exit(1)

server_ip = sys.argv[1]
try:
    server_port = int(sys.argv[2])
    lmin = int(sys.argv[3])
    lmax = int(sys.argv[4])
    seed = int(sys.argv[5])
except ValueError:
    print("错误：端口、Lmin、Lmax、seed 必须是整数")
    sys.exit(1)
input_file = sys.argv[6]

if lmin <= 0 or lmax <= 0 or lmin > lmax:
    print("错误：Lmin、Lmax 必须 > 0，且 Lmin <= Lmax")
    sys.exit(1)
if not os.path.isfile(input_file):
    print(f"错误：文件不存在 —— {input_file}")
    sys.exit(1)

# ===== 读取文件，随机分块 =====
with open(input_file, "rb") as f:
    file_data = f.read()

file_size = len(file_data)
if file_size == 0:
    print("警告：文件为空，无数据需要传输")
    sys.exit(0)

chunks = generate_chunks(file_size, lmin, lmax, seed)
n = len(chunks)
print(f"文件：{file_size} 字节，分成 {n} 块，块大小分别为：{chunks}")

# ===== 连接服务器 =====
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
try:
    client.connect((server_ip, server_port))
    print("连接服务器成功！")
except Exception as e:
    print(f"连接失败：{e}，请确认服务器已启动")
    sys.exit(1)

# ===== 握手 =====
log(f"发送 Initialization: N={n}")
client.sendall(pack_initialization(n))

agree = recv_exact(client, HEADER_SIZE)
if not is_agree(agree):
    log("错误：未收到有效 Agree 报文，退出")
    client.close()
    sys.exit(1)
log("收到 Agree，开始发送数据块")

# ===== 逐块收发 =====
offset = 0
reversed_parts = []
for i, chunk_len in enumerate(chunks):
    chunk_data = file_data[offset:offset + chunk_len]
    offset += chunk_len

    log(f"发送 Request: 块 {i + 1}，长度={chunk_len}")
    client.sendall(pack_reverse_request(chunk_data))

    header = recv_exact(client, HEADER_SIZE)
    typ, length = unpack_header(header)
    if typ != TYPE_ANSWER:
        log(f"错误：期望 reverseAnswer(0x04)，收到 0x{typ:02x}")
        client.close()
        sys.exit(1)
    reply = recv_exact(client, length)
    reversed_parts.append(reply)
    log(f"收到第 {i + 1} 块: {reply.decode()}")

# ===== 按块逆序拼接 = 完整反转 =====
full_reversed = b"".join(reversed(reversed_parts))
out_name = os.path.splitext(input_file)[0] + "_reversed.txt"
with open(out_name, "wb") as f:
    f.write(full_reversed)
log(f"反转文件已输出 -> {out_name}")

client.close()
