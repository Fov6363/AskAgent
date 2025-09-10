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
    if "show_plan_details" not in st.session_state:
        st.session_state.show_plan_details = False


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
        
        # 显示工具信息
        tools_info = st.session_state.agent.get_tools_info()
        st.sidebar.subheader("🔧 可用工具")
        st.sidebar.info(f"工具数量: {tools_info['tools_count']}")
        
        # 展开显示工具详情
        with st.sidebar.expander("工具详情"):
            for tool_name in tools_info['available_tools']:
                st.write(f"• {tool_name}")
        
        if tools_info['tools_count'] > 0:
            st.sidebar.success("🛠️ 工具系统已激活")
        
        # 显示架构信息
        st.sidebar.subheader("🏠 Agent架构")
        st.sidebar.info("🗺️ Planner架构 - 智能任务规划")
        
        # 显示计划信息
        plan_status = st.session_state.agent.get_plan_status()
        if plan_status.get("has_plan") != False:
            st.sidebar.subheader("🗺️ 当前计划")
            
            col1, col2 = st.sidebar.columns(2)
            with col1:
                st.metric("任务数", plan_status.get("total_tasks", 0))
            with col2:
                completion_rate = plan_status.get("completion_rate", 0)
                st.metric("完成率", f"{completion_rate:.1%}")
            
            completed = plan_status.get("completed_tasks", 0)
            failed = plan_status.get("failed_tasks", 0)
            pending = plan_status.get("pending_tasks", 0)
            
            if completed > 0:
                st.sidebar.success(f"✅ 已完成: {completed}")
            if failed > 0:
                st.sidebar.error(f"❌ 失败: {failed}")
            if pending > 0:
                st.sidebar.info(f"⏳ 待执行: {pending}")
            
            # 计划详情切换
            st.session_state.show_plan_details = st.sidebar.checkbox(
                "🔍 显示计划详情", 
                value=st.session_state.show_plan_details
            )
        
        # 清空计划按钮
        if st.sidebar.button("🗑️ 清空计划"):
            if st.session_state.agent:
                st.session_state.agent.clear_current_plan()
            st.rerun()


def display_plan_details():
    """显示计划详情"""
    if st.session_state.show_plan_details and st.session_state.agent:
        current_plan = st.session_state.agent.get_current_plan()
        if current_plan:
            st.subheader("🗺️ 执行计划详情")
            
            plan_data = current_plan
            st.write(f"**计划ID**: {plan_data['plan_id']}")
            st.write(f"**计划描述**: {plan_data['description']}")
            
            # 显示任务列表
            if plan_data['tasks']:
                st.write("**任务列表**:")
                
                for i, task in enumerate(plan_data['tasks'], 1):
                    # 状态图标
                    status_icon = {
                        "pending": "⏳",
                        "in_progress": "⚙️",
                        "completed": "✅",
                        "failed": "❌",
                        "skipped": "⏭️"
                    }.get(task['status'], "🔘")
                    
                    status_color = {
                        "pending": "blue",
                        "in_progress": "orange",
                        "completed": "green", 
                        "failed": "red",
                        "skipped": "gray"
                    }.get(task['status'], "gray")
                    
                    with st.container():
                        col1, col2, col3, col4 = st.columns([1, 6, 2, 2])
                        
                        with col1:
                            st.write(f"{status_icon}")
                        
                        with col2:
                            st.write(f"**任务{i}**: {task['description'][:50]}..." if len(task['description']) > 50 else f"**任务{i}**: {task['description']}")
                        
                        with col3:
                            st.markdown(f"<span style='color:{status_color}'>{task['status'].title()}</span>", unsafe_allow_html=True)
                        
                        with col4:
                            if task.get('duration'):
                                st.write(f"{task['duration']:.2f}s")
                            elif task.get('estimated_duration'):
                                st.write(f"~{task['estimated_duration']:.1f}s")
                        
                        # 显示错误信息
                        if task['status'] == 'failed' and task.get('error_message'):
                            st.error(f"错误: {task['error_message']}")
                        
                        # 显示所需工具
                        if task.get('tools_required'):
                            st.caption(f"🔧 所需工具: {', '.join(task['tools_required'])}")
            
            st.divider()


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
    st.title(f"{config.APP_TITLE} (🗺️ Planner架构)")
    st.caption(f"{config.APP_DESCRIPTION} - 现在支持智能任务规划和分解执行。")
    
    # 检查API是否配置
    if not st.session_state.api_configured:
        st.warning("⚠️ 请在侧边栏配置API密钥后开始对话")
        st.info(WELCOME_MESSAGE)
        return
    
    # 显示欢迎消息（仅在首次访问时）
    if not st.session_state.messages:
        st.info(WELCOME_MESSAGE)
    
    # 显示计划详情（如果启用）
    display_plan_details()
    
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