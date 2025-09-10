"""Streamlit主应用"""
import streamlit as st
from agent.core import QAAgent
from agent.prompts import WELCOME_MESSAGE, THINKING_MESSAGE
import config


def init_session_state():
    """初始化session state"""
    if "agent" not in st.session_state:
        st.session_state.agent = None
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "api_configured" not in st.session_state:
        st.session_state.api_configured = False


def setup_sidebar():
    """设置侧边栏"""
    st.sidebar.title("⚙️ 配置")
    
    # API提供商选择
    provider = st.sidebar.selectbox(
        "选择API提供商",
        list(config.API_PROVIDERS.keys()),
        index=list(config.API_PROVIDERS.keys()).index(config.DEFAULT_PROVIDER) if config.DEFAULT_PROVIDER in config.API_PROVIDERS else 0
    )
    
    provider_info = config.API_PROVIDERS[provider]
    
    # API密钥输入
    api_key_env = provider_info["api_key_env"]
    api_key_default = getattr(config, api_key_env, "") or ""
    
    api_key = st.sidebar.text_input(
        f"{provider} API Key",
        type="password",
        value=api_key_default,
        help=f"请输入你的{provider} API密钥"
    )
    
    # 模型选择
    model = st.sidebar.selectbox(
        "选择模型",
        provider_info["models"],
        index=0 if not hasattr(config, 'DEFAULT_MODEL') or config.DEFAULT_MODEL not in provider_info["models"] else provider_info["models"].index(config.DEFAULT_MODEL)
    )
    
    # 参数设置
    st.sidebar.subheader("生成参数")
    max_tokens = st.sidebar.slider(
        "最大Token数",
        min_value=100,
        max_value=2000,
        value=config.DEFAULT_MAX_TOKENS,
        step=100
    )
    
    temperature = st.sidebar.slider(
        "生成温度",
        min_value=0.0,
        max_value=2.0,
        value=config.DEFAULT_TEMPERATURE,
        step=0.1,
        help="较低的值使输出更确定，较高的值使输出更随机"
    )
    
    # 初始化或更新Agent
    if api_key:
        if not st.session_state.agent or not st.session_state.api_configured:
            try:
                st.session_state.agent = QAAgent(
                    model_name=model,
                    api_key=api_key,
                    base_url=provider_info["base_url"],
                    max_tokens=max_tokens,
                    temperature=temperature
                )
                st.session_state.api_configured = True
                st.sidebar.success(f"✅ {provider} API配置成功")
                
                # 测试连接
                if st.sidebar.button("测试连接"):
                    with st.sidebar:
                        with st.spinner("测试中..."):
                            if st.session_state.agent.test_connection():
                                st.success("连接测试成功！")
                            else:
                                st.error("连接测试失败，请检查API密钥")
                
            except Exception as e:
                st.sidebar.error(f"配置失败: {str(e)}")
                st.session_state.api_configured = False
        else:
            # 更新设置
            st.session_state.agent.update_settings(max_tokens, temperature)
            st.sidebar.success("✅ 配置已更新")
    else:
        st.sidebar.warning("请输入API密钥")
        st.session_state.api_configured = False
    
    # 清空对话按钮
    if st.sidebar.button("🗑️ 清空对话"):
        st.session_state.messages = []
        if st.session_state.agent:
            st.session_state.agent.clear_conversation()
        st.rerun()
    
    # 显示对话和记忆统计
    if st.session_state.agent:
        count = st.session_state.agent.get_conversation_count()
        memory_info = st.session_state.agent.get_memory_info()
        
        st.sidebar.subheader("📊 统计信息")
        st.sidebar.info(f"对话轮数: {count}")
        
        # 显示记忆信息
        if memory_info.get("memory_type") == "SmartMemory":
            compression_count = memory_info.get("compression_count", 0)
            current_messages = memory_info.get("current_message_count", 0)
            max_messages = memory_info.get("max_messages", 0)
            threshold = memory_info.get("compress_threshold", 0)
            
            st.sidebar.metric("记忆压缩次数", compression_count)
            st.sidebar.metric("当前消息数", f"{current_messages}/{max_messages}")
            
            if compression_count > 0:
                st.sidebar.success(f"✅ SmartMemory 运行中\n压缩阈值: {threshold}")
            else:
                st.sidebar.info(f"🧠 SmartMemory 待激活\n压缩阈值: {threshold}")
        else:
            st.sidebar.info(f"记忆类型: {memory_info.get('memory_type', 'Unknown')}")


def main():
    """主函数"""
    st.set_page_config(
        page_title=config.APP_TITLE,
        page_icon="🤖",
        layout="wide"
    )
    
    init_session_state()
    setup_sidebar()
    
    # 主界面
    st.title(config.APP_TITLE)
    st.caption(config.APP_DESCRIPTION)
    
    # 检查API是否配置
    if not st.session_state.api_configured:
        st.warning("⚠️ 请在侧边栏配置API密钥后开始对话")
        st.info(WELCOME_MESSAGE)
        return
    
    # 显示欢迎消息（仅在首次访问时）
    if not st.session_state.messages:
        st.info(WELCOME_MESSAGE)
    
    # 显示对话历史
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])
    
    # 聊天输入
    if prompt := st.chat_input("请输入你的问题..."):
        # 显示用户消息
        with st.chat_message("user"):
            st.write(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # 显示思考状态
        with st.chat_message("assistant"):
            with st.spinner(THINKING_MESSAGE):
                response = st.session_state.agent.ask(prompt)
            st.write(response)
        
        # 保存助手回答
        st.session_state.messages.append({"role": "assistant", "content": response})


if __name__ == "__main__":
    main()