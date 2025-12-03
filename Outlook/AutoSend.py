import win32com.client as win32

def send_email_by_display_name(
    to_names,
    cc_names=None,
    subject="",
    body_text="",
    mentions=None,  # 用于蓝色高亮，仍需 email + name
    send_immediately=False
):
    """
    支持通过显示名（如 "薛朝波"）自动解析邮箱发送邮件
    :param to_names: 主收件人姓名列表（字符串或列表），如 ["薛朝波", "滑蕾阳"]
    :param cc_names: 抄送人姓名列表
    :param subject: 邮件主题
    :param body_text: 邮件正文（纯文本）
    :param mentions: 用于 @ 提及和蓝色高亮（此处仍需提供 email，见说明）
    """
    outlook = win32.Dispatch('outlook.application')
    mail = outlook.CreateItem(0)

    # 设置主收件人（仅名字）
    if isinstance(to_names, str):
        to_names = [to_names]
    for name in to_names:
        mail.Recipients.Add(name)

    # 设置抄送人（仅名字）
    if cc_names:
        if isinstance(cc_names, str):
            cc_names = [cc_names]
        for name in cc_names:
            recipient = mail.Recipients.Add(name)
            recipient.Type = 2  # 2 = cc, 1 = to (default)

    # 尝试解析所有收件人
    if not mail.Recipients.ResolveAll():
        unresolved = []
        for r in mail.Recipients:
            if not r.Resolved:
                unresolved.append(r.Name)
        raise RuntimeError(f"以下收件人无法解析，请检查名称或联系人是否存在：{unresolved}")

    mail.Subject = subject

    # 触发签名（必须在设置 HTMLBody 前）
    mail.Display(False)

    # 构建正文（处理换行）
    body_html = body_text.replace('\n', '<br>') if body_text else ""

    # 如果需要 @ 提及并高亮中文名（如 @chaobo.xue 薛朝波 → 薛朝波 蓝色）
    # 注意：这里 mentions 仍需提供 email，因为 @ 后通常写邮箱
    mention_html = ""
    if mentions:
        parts = []
        for p in mentions:
            # 显示为：@email <span style="color:blue;">中文名</span>
            parts.append(f'@{p["email"]} <span style="color: blue;">{p["name"]}</span>')
        mention_html = " ".join(parts) + "<br><br>"

    # 拼接内容到签名上方
    mail.HTMLBody = mention_html + body_html + mail.HTMLBody

    if send_immediately:
        mail.Send()
        print("✅ 邮件已成功发送！")
    else:
        print("📧 邮件窗口已打开，请确认收件人后发送。")

# ================== 使用示例 ==================
if __name__ == "__main__":
    try:
        send_email_by_display_name(
            to_names=["薛朝波", "滑蕾阳"],          # 仅名字，自动查邮箱
            cc_names=["刘朋飞"],                   # 抄送也支持名字
            subject="【请反馈】客户端更新测试结果确认",
            body_text=(
                "请PTS同事仔细查看测试报告，根据实际情况提供测试结果，并评估客户端是否可以更新。\n"
                "\n"
                "请按照PTS同事的答复评估是否申请PCN/上传报告。"
            ),
            mentions=[
                {"email": "chaobo.xue", "name": "薛朝波"},
                {"email": "leiyang.hua", "name": "滑蕾阳"},
                {"email": "pengfei.liu", "name": "刘朋飞"}
            ],
            send_immediately=False
        )
    except Exception as e:
        print("❌ 发送失败:", e)