import socket
import threading
from protocol import (recv_exact, HEADER_SIZE, pack_agree, pack_reverse_answer,
                      log, unpack_header, TYPE_INIT, TYPE_REQUEST)
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(('0.0.0.0', 6666))

def handle_client(conn, addr):
    tid = threading.current_thread().name
    log(f"[{tid}] 来自 {addr} 已连接")

    try:
        header = recv_exact(conn, HEADER_SIZE)
        typ, n = unpack_header(header)
        if typ != TYPE_INIT:
            log(f"[{tid}] 错误：首报文类型应为 0x01，收到 0x{typ:02x}")
            conn.close()
            return
        log(f"[{tid}] 收到初始化请求，n={n}")

        conn.sendall(pack_agree())
        log(f"[{tid}] 已发送 Agree")

        for i in range(n):
            header = recv_exact(conn, HEADER_SIZE)
            typ, length = unpack_header(header)
            if typ != TYPE_REQUEST:
                log(f"[{tid}] 错误：期望 reverseRequest(0x03)，收到 0x{typ:02x}")
                conn.close()
                return
            if length > 10 * 1024 * 1024:  # 拒绝超过 10MB 的声明长度
                log(f"[{tid}] 错误：声明的数据块长度 {length} 超过上限 10MB，断开")
                conn.close()
                return
            data = recv_exact(conn, length)
            log(f"[{tid}] 收到第 {i + 1} 块: {data.decode()}")

            reversed_data = data[::-1]
            conn.sendall(pack_reverse_answer(reversed_data))
            log(f"[{tid}] 已发回第 {i + 1} 块")

        log(f"[{tid}] 完成，共处理 {n} 块")
    except (ConnectionError, OSError) as e:
        log(f"[{tid}] 连接异常断开: {e}")
    finally:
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