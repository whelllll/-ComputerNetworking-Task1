import socket
import struct
import threading
import time
from protocol import recv_exact, HEADER_SIZE, pack_agree, pack_reverse_answer, log
HEADER_FMT = "!BI"  # type and length
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(('0.0.0.0',6666))

def handle_client(conn, addr):
    tid = threading.current_thread().name  # 当前线程名，用于区分不同客户端
    log(f"[{tid}] 有人连上了！来自{addr}")


    header = recv_exact(conn, HEADER_SIZE)
    typ,n = struct.unpack(HEADER_FMT, header)
    log(f"[{tid}] 收到初始化请求，n={n}")

    conn.sendall(pack_agree())
    log(f"[{tid}] 同意了初始化！")

    for i in range(n):
        header = recv_exact(conn, HEADER_SIZE)
        typ, length = struct.unpack(HEADER_FMT, header)
        data = recv_exact(conn, length)
        log(f"[{tid}] 收到第{i+1}块: {data.decode('utf-8')}")

        reversed_data = data[::-1]
        time.sleep(0.3)  # 模拟处理耗时，让多线程并发效果在日志里更明显
        conn.sendall(pack_reverse_answer(reversed_data))
        log(f"[{tid}] 已发回第{i+1}块")

    log(f"[{tid}] 完成，共处理{n}块")
    conn.close()


#主程序
server.listen(10)
#允许10个连接排队
log("服务器已启动，等client连入")

#主线程死循环，一直在门口等
while True: 

    conn,addr = server.accept()
    t = threading.Thread(#分配独立线程
        target=handle_client, 
        args=(conn, addr),
        daemon=True#主程序退出时，所有服务员线程自动解散，守护线程
    )
    t.start()#线程启动，主线程立刻回到accept()