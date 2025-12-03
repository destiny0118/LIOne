import win32com.client as win32

def send_outlook_email_with_signature(to, cc=None, subject="", body="", send_immediately=True):
    """
    使用 Outlook 发送带抄送和自动签名的邮件
    :param to: 收件人（字符串或列表）
    :param cc: 抄送人（字符串或列表，可选）
    :param subject: 邮件主题
    :param body: 自定义正文内容（将插入到签名上方）
    :param send_immediately: 是否立即发送
    """
    outlook = win32.Dispatch('outlook.application')
    mail = outlook.CreateItem(0)  # 0 = MailItem

    # 设置收件人
    if isinstance(to, list):
        mail.To = '; '.join(to)
    else:
        mail.To = to

    # 设置抄送人（CC）
    if cc:
        if isinstance(cc, list):
            mail.CC = '; '.join(cc)
        else:
            mail.CC = cc

    mail.Subject = subject

    # 关键步骤：先 Display() 以加载默认签名
    mail.Display(False)  # False 表示非模态窗口（不阻塞）

    # 获取当前 HTMLBody（此时已包含签名）
    current_html = mail.HTMLBody

    # 将自定义内容插入到签名之前（签名通常在最后）
    # 注意：body 是纯文本，若要支持 HTML，请传入 HTML 格式
    new_html = f"<p>{body.replace(chr(10), '<br>')}</p>" + current_html

    mail.HTMLBody = new_html

    if send_immediately:
        mail.Send()
        print("邮件已发送！")
    else:
        # 已经 Display 过，这里只需保持窗口打开
        pass

# 示例调用
if __name__ == "__main__":
    send_outlook_email_with_signature(
        to="recipient@example.com",
        cc=["cc1@example.com", "cc2@example.com"],
        subject="带抄送和签名的测试邮件",
        body="这是邮件正文内容。\n第二行内容。",
        send_immediately=False  # 设为 True 可直接发送
    )