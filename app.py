import streamlit as st
import pandas as pd
import datetime
import random
import requests
import json

# ===================== 填写你的信息 =====================
# 1. 你的火山方舟API Key（AK:SK格式）
API_KEY = "ark-3c05f9e5-0dbb-4c43-a735-5f5c4aef09ae-fec00"
MODEL_ID = "doubao-seed-2-0-lite-260428"
API_URL = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"
if "user_id" not in st.session_state:
    st.session_state.user_id = f"USER_{random.randint(100000, 999999)}"
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "turn" not in st.session_state:
    st.session_state.turn = 0
if "submitted" not in st.session_state:
    st.session_state.submitted = False
if "role_assigned" not in st.session_state:
    st.session_state.role_assigned = False
if "agreed" not in st.session_state:
    st.session_state.agreed = False

# 欢迎页
if not st.session_state.agreed:
    st.title("欢迎参与本次实验！")
    st.markdown("""
尊敬的女士/先生：您好！非常感谢您参与本实验，本实验旨在了解用户在产品宣传语创作任务情境中与AI助手的交互行为，仅用于学术研究。

本次实验包含以下内容：
- 您将扮演公司员工角色，为新推出的吹风机创作宣传语；
- 任务过程中，您可以与AI助手对话，辅助您完成相关任务；
- 任务完成后，请根据页面提示保存数据；
- 请提前记录下您的用户ID，以便后续填写相关信息。

实验流程：
1. 阅读任务说明进入任务界面 → 分配用户ID
2. 完成核心任务（与AI对话协作，至少3轮）
3. 完成任务后，点击页面中的"保存数据"按钮

⚠️ 重要说明：
- 本实验无对错之分，请按您的真实想法完成任务；
- 您可以随时退出实验，无需任何理由，数据不会被记录；
- 所有数据仅用于学术研究，不会泄露任何个人信息。

点击下方按钮，即表示您已阅读并同意以上说明，自愿参与本次实验。
""")
    if st.button("我已阅读并同意，进入实验"):
        st.session_state.agreed = True
        st.rerun()

# 任务说明页
elif not st.session_state.role_assigned:
    st.title("📌 任务说明：为吹风机创作宣传语")
    st.markdown(f"""
### 你的角色：公司市场部员工
你所在的公司新推出了一款吹风机，**核心特点是快速吹干**，现在需要你为这款产品创作宣传语。

#### 产品信息
- **产品名称**：公司新款高速吹风机
- **核心卖点**：快速吹干，大幅缩短吹干时间
- **创作目标**：结合产品特点，创作有吸引力、适合线上推广的宣传语

#### 任务要求
1.  你可以和AI助手对话，让它帮你 brainstorm、润色文案、提供灵感；
2.  请与AI助手进行**至少3轮对话**；
3.  对话结束后，你需要提交最终的宣传语。

你的用户ID：`{st.session_state.user_id}`
""")
    if st.button("开始任务，进入对话界面"):
        st.session_state.role_assigned = True
        st.rerun()

# 对话主界面
else:
    st.title("💬 与AI助手对话，创作宣传语")
    st.info("💡 提示：请至少进行3轮对话再提交数据")
    st.divider()

    # 展示对话记录
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.chat_message("user").write(msg["content"])
        else:
            st.chat_message("assistant").write(msg["content"])

    user_input = st.chat_input("请输入你的想法或指令……")

    if user_input and not st.session_state.submitted:
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        st.session_state.turn += 1

        # 构造请求头（官方格式）
        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        }

        # 构造请求报文（官方格式）
        messages = [
            {
                "role": "system",
                "content": "你是广告文案助手，为高速速干吹风机创作宣传语，提供创意文案与修改建议。"
            }
        ]
        messages.extend(st.session_state.chat_history)

        post_data = {
            "model": MODEL_ID,
            "messages": messages,
            "temperature": 0.8
        }

        # 调用接口
        try:
            resp = requests.post(API_URL, headers=headers, json=post_data)
            resp.raise_for_status()
            res_json = resp.json()
            ai_text = res_json["choices"][0]["message"]["content"]
        except Exception as e:
            ai_text = f"调用异常：{str(e)}"

        st.session_state.chat_history.append({"role": "assistant", "content": ai_text})
        st.rerun()

    st.divider()
    current_turn = st.session_state.turn
    if current_turn >= 3:
        st.success(f"✅ 已完成 {current_turn} 轮对话，可提交数据")
        if st.button("📥 提交本次实验数据", type="primary"):
            dialog_content = "\n".join([f"{m['role']}: {m['content']}" for m in st.session_state.chat_history])
            save_data = {
                "user_id": st.session_state.user_id,
                "turns": current_turn,
                "dialog": dialog_content,
                "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            df = pd.DataFrame([save_data])
            df.to_csv(f"hairdryer_{st.session_state.user_id}.csv", index=False, encoding="utf-8-sig")
            st.session_state.submitted = True
            st.balloons()
            st.success("✅ 数据保存成功！")
    else:
        st.info(f"💬 当前轮次：{current_turn} / 至少需要3轮")
        st.warning("请继续对话")