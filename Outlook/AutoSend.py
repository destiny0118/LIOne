import win32com.client as win32

def send_outlook_email(to, subject, body, send_immediately=True):
    """
    使用 Outlook 自动发送邮件
    :param to: 收件人邮箱，字符串或列表（多个收件人）
    :param subject: 邮件主题
    :type subject: str
    :param body: 邮件正文
    :type body: str
    :param send_immediately: 是否立即发送；若为 False，则只显示编辑窗口
    :type send_immediately: bool
    """
    outlook = win32.Dispatch('outlook.application')
    mail = outlook.CreateItem(0)  # 0 表示 MailItem

    # 处理多个收件人
    if isinstance(to, list):
        mail.To = '; '.join(to)
    else:
        mail.To = to

    mail.Subject = subject
    mail.Body = body  # 或使用 mail.HTMLBody = "<p>HTML 内容</p>" 发送 HTML 邮件

    if send_immediately:
        mail.Send()
        print("邮件已发送！")
    else:
        mail.Display(True)  # 显示邮件窗口（True 表示模态窗口）

# 示例调用
if __name__ == "__main__":
    send_outlook_email(
        to=["recipient1@example.com", "recipient2@example.com"],
        subject="自动发送的测试邮件",
        body="这是一封由 Python 脚本自动发送的 Outlook 邮件。\n\n祝好！",
        send_immediately=False  # 改为 True 可直接发送
    )