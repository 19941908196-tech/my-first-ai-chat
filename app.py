import os
import requests
import streamlit as st

# ===========================
# 基本配置（Kimi / Moonshot）
# ===========================

# 从环境变量中读取 Kimi（Moonshot） 的配置
# 你在终端里需要设置：
#   - KIMI_API_KEY ：Kimi 提供的 API 密钥（在月之暗面控制台里可以看到）
KIMI_API_KEY = os.getenv("KIMI_API_KEY")

if KIMI_API_KEY is None or KIMI_API_KEY.strip() == "":
    st.error("未检测到 KIMI_API_KEY 环境变量，请先在终端中设置后再运行。")
    st.stop()

from typing import List, Dict

# ===========================
# 页面外观设置（包含浏览器 tab 标题）
# ===========================

# 这里把页面标题改成你想要的文字
# 会同时影响浏览器 tab 上的标题
st.set_page_config(
    page_title="谢圣来陪你聊聊天 💕",  # ✅ 自定义：浏览器 tab 标题
    page_icon="🤖",
)

# 页面最上方的大标题（字体最大）
# ✅ 自定义：给谢圣来专属的标题
st.title("谢圣来陪你聊聊天 💕")

# 顶部说明文字
# 增加了一句“这是专属于谢圣来的 AI 小助手～”
st.markdown(
    """
这是一个 **最简单的 AI 聊天 Demo**，技术栈是：

- Python
- Streamlit
- Kimi（Moonshot 大模型）

这是专属于 **谢圣来** 的 AI 小助手～  
你可以在下方输入内容，AI 会陪你聊天，并保留历史对话记录。
    """
)

# ===========================
# 会话状态初始化（用于保存聊天记录）
# ===========================

# Streamlit 是“每次刷新页面都会重新运行脚本”的模式
# 所以我们要用 st.session_state 来保存“聊天历史”
if "messages" not in st.session_state:
    # messages 列表中，每一项是一个字典：
    # {"role": "user" 或 "assistant", "content": "对话内容"}
    st.session_state.messages = []

# ===========================
# 顶部操作栏（清空对话按钮）
# ===========================

# 创建两列：左边显示提示，右边放按钮
col_left, col_right = st.columns([3, 1])

with col_left:
    # 这里可以给谢圣来一个小贴士
    st.caption("💬 小贴士：右边按钮可以清空整个聊天记录，让你和 AI 重新开始对话。")

with col_right:
    # “Clear Chat” 清空对话按钮
    # use_container_width=True 让按钮占满这一列
    if st.button("🧹 Clear Chat", use_container_width=True):
        # 清空聊天历史
        st.session_state.messages = []
        # 重新运行一次脚本，让界面立刻刷新
        st.rerun()

# ===========================
# 显示历史对话（支持上下滚动）
# ===========================

# Streamlit 提供了 st.chat_message 来显示气泡式对话
# role 通常是 "user" 或 "assistant"
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ===========================
# 构造发给 Kimi 的 messages
# ===========================

def build_kimi_messages() -> List[Dict[str, str]]:
    """
    将 st.session_state.messages 转换为 Kimi（OpenAI 风格）需要的 messages 格式。

    结构示例：
    [
        {"role": "system", "content": "系统提示"},
        {"role": "user", "content": "用户问题"},
        {"role": "assistant", "content": "模型回答"},
        ...
    ]
    """
    messages: List[Dict[str, str]] = []

    # 先加一个 system 提示，告诉 Kimi 用中文简洁回答
    messages.append(
        {
            "role": "system",
            "content": "你是一个乐于助人的中文 AI 助手，回答要尽量简洁、清晰，并且语气温柔一点。",
        }
    )

    # 再把历史对话依次加入
    for msg in st.session_state.messages:
        role = msg["role"]
        if role not in ("user", "assistant"):
            continue
        messages.append(
            {
                "role": role,
                "content": msg["content"],
            }
        )

    return messages


def call_kimi_chat() -> str:
    """
    调用 Kimi 的聊天接口，返回模型的回答文本。

    Kimi（Moonshot）兼容 OpenAI 的 /v1/chat/completions 接口：
    POST https://api.moonshot.cn/v1/chat/completions
    """
    url = "https://api.moonshot.cn/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {KIMI_API_KEY}",
        "Content-Type": "application/json",
    }

    data = {
        # 模型名称可以根据你的账户实际可用模型调整
        # 常见如：moonshot-v1-8k, moonshot-v1-32k, moonshot-v1-128k
        "model": "moonshot-v1-8k",
        "messages": build_kimi_messages(),
        "temperature": 0.7,
    }

    resp = requests.post(url, headers=headers, json=data, timeout=60)
    resp.raise_for_status()
    result = resp.json()

    try:
        reply_text = result["choices"][0]["message"]["content"]
    except Exception as e:
        # 如果解析失败，抛出异常，在页面上显示完整错误，方便你调试
        raise RuntimeError(f"解析 Kimi 返回结果失败: {e}, 原始返回: {result}")

    return reply_text


# ===========================
# 底部输入框（用户输入问题）
# ===========================

# st.chat_input 会固定在页面底部，类似 ChatGPT 的输入框
# ✅ 自定义：给谢圣来的专属提示语
user_input = st.chat_input("和谢圣来说点什么吧～ 😊")

if user_input:
    # 1. 先把用户消息添加到历史记录中
    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )

    # 2. 立刻在页面上显示用户的这条消息
    with st.chat_message("user"):
        st.markdown(user_input)

    # 3. 调用 Kimi API 获取回复（会自动带上历史对话）
    with st.chat_message("assistant"):
        # 显示一个“正在思考”的提示
        with st.spinner("AI 正在思考中，请稍候..."):
            try:
                assistant_reply = call_kimi_chat()
            except Exception as e:
                # 如果请求失败，在页面上显示错误信息
                st.error(f"调用 Kimi API 失败：{e}")
                assistant_reply = None

        # 如果调用成功，就把回答显示出来
        if assistant_reply is not None:
            st.markdown(assistant_reply)

            # 4. 把 AI 的回复也加入到历史记录中
            st.session_state.messages.append(
                {"role": "assistant", "content": assistant_reply}
            )