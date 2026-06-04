================================================================
  Task1 TCP Reverse — 程序运行说明文档
================================================================

1. 运行环境
-----------
- Python 3.8+
- 操作系统: Windows 11 (Host OS, 运行 Client) + WSL2 Ubuntu (Guest OS, 运行 Server)
- 无第三方依赖，仅使用 Python 标准库 (socket, struct, threading, random, datetime)

2. 文件清单
-----------
  protocol.py           — 共享协议模块（4种报文的封装/解析 + 日志）
  reversetcpserver.py 或 server.py   — TCP Server 端程序
  reversetcpclient.py 或 client.py   — TCP Client 端程序
  test_input.txt        — 测试用英文 ASCII 输入文件

3. 启动方式
-----------

  Step 1: Guest OS (WSL Ubuntu) 启动 Server
  -------------------------------------------
  cd 到项目目录
  python3 server.py

  Server 默认监听 0.0.0.0:6666，如需修改端口请编辑 server.py 中的 bind 行。

  Step 2: Host OS (Windows) 启动 Client
  -----------------------------------------
  cd 到项目目录
  py client.py <serverIP> <serverPort> <Lmin> <Lmax> <chunk_seed> <input_file>

  示例:
    py client.py 127.0.0.1 6666 50 200 42 test_input.txt

  参数说明:
    serverIP    — server 的 IP 地址（WSL 环境下可用 127.0.0.1）
    serverPort  — server 的监听端口
    Lmin        — 每块最小字节数
    Lmax        — 每块最大字节数
    chunk_seed  — 随机分块种子（保证可复现）
    input_file  — 待反转的文本文件路径

4. 输出文件
-----------
  run_log.txt        — 运行日志（含每次收发的精确时间戳，与 Wireshark 对照）
  reversed_output.txt — 完整反转后的输出文件

5. 自定义协议说明
-----------------
  4 种报文类型（TLV 格式，Type-Length-Value）:

    Type=0x01 Initialization:  [Type:1B][N:4B]
      client -> server，告知要反转的总块数 N

    Type=0x02 agree:           [Type:1B][0:4B]
      server -> client，确认就绪

    Type=0x03 reverseRequest:  [Type:1B][Length:4B][Data:LengthB]
      client -> server，包含一段待反转的数据

    Type=0x04 reverseAnswer:   [Type:1B][Length:4B][reverseData:LengthB]
      server -> client，包含反转后的数据

6. 分块算法说明
---------------
  分块函数位于 client.py 的 generate_chunks()。
  算法: 用 chunk_seed 初始化 random，在 [Lmin, Lmax] 内随机取整数值作为
  各块长度，直到剩余字节数 <= Lmax，最后一块取剩余全部。

  验收手算示例:
    文件 520B, Lmin=50, Lmax=100, seed=42
    random.seed(42) 后依次 random.randint(50,100):
      90, 57, 51, 97, 67, 65, 93
      累积: 90+57+51+97+67+65 = 427, 剩余 93 (在[50,100]内)
      N = 7

7. 多 Client 并发
-----------------
  Server 使用 threading.Thread 为每个连接创建独立线程，
  通过 daemon=True 确保主程序退出时子线程自动回收。
  使用 setsockopt(SO_REUSEADDR) 避免端口占用问题。

8. Wireshark 抓包要点
----------------------
  - 过滤表达式: tcp.port == 6666
  - 选择 Adapter for loopback（127.0.0.1 通信）或 WSL 虚拟网卡
  - 四种报文通过 payload 首字节区分：01/02/03/04
  - 截图时间戳与 run_log.txt 中的时间戳相互对照
