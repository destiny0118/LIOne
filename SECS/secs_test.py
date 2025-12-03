import time
import secsgem.hsms
from secsgem.hsms import HsmsConnectMode
from secsgem.secs.functions import SecsS02F13, SecsS02F14

# 全局变量：用于判断是否已连接并选中
selected = False
connect =False
def on_connect(data):
    global connect
    if not connect:
        connect = True
        print("Connected, sending Select.req...")
        client.send_select_req()

def on_select_rsp(header, data):
    global selected
    if header.s_type == secsgem.hsms.HsmsSType.SELECT_RSP:
        print("Received Select.rsp - session activated!")
        selected = True

def on_message_received(event):  # ✅ 接收一个 event 字典
    header = event["message"].header
    data = event["message"].data
    print(f"Received S{header.stream}F{header.function}")
    # 这里可以处理 S2F14 等响应

if __name__ == "__main__":
    settings = secsgem.hsms.HsmsSettings(
        address="127.0.0.1",
        port=5021,
        connect_mode=HsmsConnectMode.ACTIVE,
        session_id=123
    )
    client = secsgem.hsms.HsmsProtocol(settings)

    # 注册事件回调
    client.events.connected += on_connect
    client.events.message_received += on_message_received
    client.events.select_rsp_received += on_select_rsp  # 关键：监听 Select.rsp

    client.enable()  # 启动连接

    # 等待连接并完成 Select 握手
    timeout = 15.0
    start = time.time()
    while not selected:
        if time.time() - start > timeout:
            print("Timeout: Failed to complete Select handshake")
            client.disable()
            exit(1)
        time.sleep(0.1)

    # 现在可以安全发送 S2F13
    f = SecsS02F13()
    print("Sending S2F13...")
    response = client.send_and_waitfor_response(f, timeout=3.0)

    if response:
        print(f"Received response: S{response.header.stream}F{response.header.function}")
    else:
        print("No response received")

    client.disable()