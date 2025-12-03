import win32com.client as win32

def send_outlook_email_with_mentions(
    to,
    cc=None,
    subject="",
    body_prefix="",
    mentions=None,  # 格式: [{"email": "chaobo.xue", "name": "薛朝波"}, ...]
    send_immediately=False
):
    """
    发送带蓝色中文名提及、抄送、签名的 Outlook 邮件
    """
    outlook = win32.Dispatch('outlook.application')
    mail = outlook.CreateItem(0)

    # 收件人 & 抄送
    mail.To = '; '.join(to) if isinstance(to, list) else to
    if cc:
        mail.CC = '; '.join(cc) if isinstance(cc, list) else cc

    mail.Subject = subject

    # 先 Display() 以加载默认签名（关键！）
    mail.Display(False)

    # 构建提及部分（HTML）
    mention_html = ""
    if mentions:
        parts = []
        for person in mentions:
            email = person["email"]
            name = person["name"]
            # @email <span style="color:blue;">姓名</span>
            parts.append(f'<span style="color: blue;">@{email} {name}</span>')
        mention_html = " ".join(parts) + "<br><br>"

    # 用户自定义正文（转为 HTML 段落）
    user_body = body_prefix.replace("\n", "<br>") if body_prefix else ""

    # 最终正文 = 提及 + 用户内容 + 签名（签名已在 mail.HTMLBody 中）
    full_html = mention_html + user_body

    # 将自定义内容插入到签名之前
    mail.HTMLBody = full_html + mail.HTMLBody

    if send_immediately:
        mail.Send()
        print("✅ 邮件已发送！")
    else:
        print("📧 邮件窗口已打开，请检查后手动发送。")

# ================== 使用示例 ==================
if __name__ == "__main__":
    # 动态输入的人员列表
    pts_mentions = [
        {"email": "chaobo.xue", "name": "薛朝波"},
        {"email": "leiyang.hua", "name": "滑蕾阳"}
    ]
    pengfei_mention = [
        {"email": "pengfei.liu", "name": "刘朋飞"}
    ]

    # 构建正文内容
    body_text = (
        "请PTS同事仔细查看测试报告，根据实际情况提供测试结果，并评估客户端是否可以更新\n"
        "\n"
        "请按照PTS同事的答复评估是否申请PCN/上传报告"
    )

    # 合并所有提及（PTS + 刘朋飞）
    all_mentions = pts_mentions + pengfei_mention

    send_outlook_email_with_mentions(
        to=["team@example.com"],                     # 主收件人
        cc=["manager@example.com"],                  # 抄送
        subject="【请反馈】客户端更新测试结果确认",
        body_prefix=body_text,
        mentions=all_mentions,
        send_immediately=False  # 设为 True 可自动发送
    )