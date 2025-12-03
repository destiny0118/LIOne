import secsgem
from secsgem.hsms import HsmsMessage, HsmsHeader
import secsgem.hsms
from secsgem.secs.functions import SecsS02F13


def on_connect( data):
    print("Connected")


if __name__ == "__main__":

    settings = secsgem.hsms.HsmsSettings(
        address="127.0.0.1",
        port=5021
    )
    client = secsgem.hsms.HsmsProtocol(settings)
    client.events.connected += on_connect
    client.enable()
    f = SecsS02F13()
    # client.send_message(f.encode())
    client.send_select_req()
    
    # client.send_linktest_req()

    # message=secsgem.hsms.HsmsStreamFunctionHeader(22, 2, 13, True, 1)

    client.send_and_waitfor_response(f)

    # client.send_message(message)
    # client.protocol.send_linktest_req()
    # HsmsMessage({'header': HsmsHeader({session_id:0xffff, stream:00, function:00, p_type:0x00, s_type:0x06, system:0x75b78c48, require_response:False}), 'data': ''})
    client.disable()