import streamlit as st
import os
from dotenv import load_dotenv
from config import Config
from mimo_client import MiMoClient
from novel_templates import get_all_categories, get_template, build_system_prompt
from novel_analyzer import NovelAnalyzer

load_dotenv()

st.set_page_config(
    page_title="女频短篇小说生成器 - 过稿签约神器",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 1rem;
        background: linear-gradient(90deg, #ff6b9d, #c44569);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .sub-header {
        font-size: 1.2rem;
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .template-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 1rem;
        border-left: 4px solid #ff6b9d;
    }
    .success-box {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

if 'generated_novel' not in st.session_state:
    st.session_state.generated_novel = None
if 'analysis_result' not in st.session_state:
    st.session_state.analysis_result = None
if 'selected_category' not in st.session_state:
    st.session_state.selected_category = None

def init_client():
    try:
        api_key = st.session_state.get('api_key', os.getenv('MIMO_API_KEY', ''))
        if not api_key:
            return None
        client = MiMoClient(
            api_key=api_key,
            base_url=st.session_state.get('base_url', Config.MIMO_BASE_URL),
            model=st.session_state.get('model', Config.MIMO_MODEL)
        )
        return client
    except Exception as e:
        st.error(f"初始化客户端失败: {e}")
        return None

st.markdown('<h1 class="main-header">📚 女频短篇小说生成器</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">基于小米 MiMo 大模型，专业生成可过稿签约的女频短篇小说</p>', unsafe_allow_html=True)

with st.sidebar:
    st.header("🔧 配置设置")
    
    api_key_input = st.text_input(
        "MiMo API Key",
        value=os.getenv('MIMO_API_KEY', ''),
        type="password",
        help="从 https://platform.xiaomimimo.com 获取"
    )
    
    base_url_input = st.text_input(
        "API 地址",
        value=Config.MIMO_BASE_URL,
        help="默认: https://api.xiaomimimo.com/v1"
    )
    
    model_input = st.selectbox(
        "选择模型",
        options=["mimo-v2-flash", "mimo-v2-pro", "mimo-v2.5-pro"],
        index=0,
        help="Flash: 快速通用 | Pro: 复杂推理"
    )
    
    st.session_state.api_key = api_key_input
    st.session_state.base_url = base_url_input
    st.session_state.model = model_input
    
    st.markdown("---")
    st.header("📖 使用说明")
    st.markdown("""
    1. 在左侧配置你的 MiMo API Key
    2. 选择小说分类（追妻、甜宠、世情等）
    3. 输入主角信息和简要剧情
    4. 点击"生成小说"开始创作
    5. 生成完成后可点击"专业分析"获取过稿建议
    """)
    
    st.markdown("---")
    st.caption("💡 提示：API Key 可在小米 MiMo 开放平台获取")

tab1, tab2, tab3 = st.tabs(["🎨 小说生成", "📖 已生成小说", "🔍 专业分析"])

with tab1:
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📝 创作设置")
        
        categories = get_all_categories()
        selected_category = st.selectbox(
            "选择小说分类",
            options=categories,
            index=0,
            key="category_selector"
        )
        st.session_state.selected_category = selected_category
        
        template = get_template(selected_category)
        if template:
            with st.expander("📋 查看模板详情", expanded=False):
                st.markdown(f"""
                <div class="template-card">
                <h4>{template.name}</h4>
                <p><strong>描述：</strong>{template.description}</p>
                <p><strong>核心套路：</strong>{template.core_routine}</p>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown("**情绪节奏：**")
                for rhythm in template.emotional_rhythm:
                    st.markdown(f"- {rhythm}")
                
                st.markdown("**爽点设计：**")
                for point in template.cool_points:
                    st.markdown(f"- {point}")
        
        input_mode = st.radio(
            "输入模式",
            options=["详细信息输入", "一句话快速生成"],
            index=0
        )
        
        if input_mode == "详细信息输入":
            protagonist_female = st.text_input(
                "女主姓名",
                placeholder="例如：林晚晚、苏清妍",
                key="protagonist_f"
            )
            
            protagonist_male = st.text_input(
                "男主姓名",
                placeholder="例如：顾承砚、陆景深",
                key="protagonist_m"
            )
            
            supporting_roles = st.text_input(
                "重要配角（可选）",
                placeholder="例如：绿茶女配苏清清、深情男二傅时宴",
                key="supporting"
            )
            
            theme = st.selectbox(
                "核心主题",
                options=[
                    "追妻火葬场",
                    "甜宠恋爱",
                    "复仇打脸",
                    "逆袭成长",
                    "身份互换",
                    "重生逆袭"
                ],
                index=0
            )
            
            background = st.selectbox(
                "时代背景",
                options=["现代都市", "古代架空", "民国时期", "未来科幻"],
                index=0
            )
            
            brief_plot = st.text_area(
                "简要剧情",
                height=120,
                placeholder="例如：女主深爱男主十年，却被男主误会伤害。女主心死离开后，男主才发现真相，开始疯狂追妻...",
                key="brief_plot"
            )
            
            special_requests = st.text_area(
                "特殊要求（可选）",
                height=80,
                placeholder="例如：男主后期要很惨、女主最后不要原谅男主、要有男二上位、结局要BE...",
                key="special_requests"
            )
            
        else:
            one_line_prompt = st.text_area(
                "一句话描述你想要的小说",
                height=120,
                placeholder="例如：写一个追妻火葬场的故事，女主是医生，男主是总裁，女配是白莲花，女主死后男主才发现自己爱她...",
                key="one_line_prompt"
            )
    
    with col2:
        st.subheader("⚙️ 生成参数")
        
        novel_length = st.slider(
            "目标字数",
            min_value=6000,
            max_value=12000,
            value=9000,
            step=500,
            help="建议：8000-10000字适合签约"
        )
        
        temperature = st.slider(
            "创意程度",
            min_value=0.5,
            max_value=1.2,
            value=0.8,
            step=0.1,
            help="越低越保守，越高越有创意"
        )
        
        st.markdown("---")
        st.subheader("📌 签约要点提醒")
        
        st.info("""
        ✅ **开篇300字内必须抛出核心冲突**
        ✅ **情绪节奏要清晰：愤怒→期待→爽感**
        ✅ **人设要有反差：毒舌×软萌、高冷×治愈**
        ✅ **细节要真实：送伞、记喜好、深夜送药**
        ✅ **爽点要密集：让读者"停不下来"**
        """)
        
        st.markdown("---")
        
        generate_button = st.button(
            "🚀 生成小说",
            type="primary",
            use_container_width=True
        )
        
        if generate_button:
            client = init_client()
            if not client:
                st.error("请先配置有效的 MiMo API Key！")
            else:
                with st.spinner("正在生成小说，请稍候..."):
                    try:
                        if input_mode == "详细信息输入":
                            user_prompt = f"""请根据以下信息，创作一篇{selected_category}类型的女频短篇小说：

【基本信息】
- 女主：{protagonist_female if protagonist_female else '待定'}
- 男主：{protagonist_male if protagonist_male else '待定'}
- 配角：{supporting_roles if supporting_roles else '待定'}
- 核心主题：{theme}
- 时代背景：{background}

【剧情梗概】
{brief_plot if brief_plot else '请根据套路自由发挥'}

【特殊要求】
{special_requests if special_requests else '无'}

【写作要求】
1. 字数控制在{novel_length}字左右
2. 开篇300字内必须抛出核心冲突
3. 情绪节奏清晰：愤怒→期待→爽感（或根据类型调整）
4. 人设要有层次感，拒绝工具人
5. 细节要真实，情感要真挚
6. 爽点要密集，让读者有"追更欲望"

请开始创作：
"""
                        else:
                            user_prompt = f"""请创作一篇{selected_category}类型的女频短篇小说。

【用户需求】
{one_line_prompt if one_line_prompt else '请根据套路自由发挥'}

【写作要求】
1. 字数控制在{novel_length}字左右
2. 开篇300字内必须抛出核心冲突
3. 情绪节奏清晰
4. 人设要有层次感，拒绝工具人
5. 爽点要密集，让读者有"追更欲望"

请开始创作：
"""
                        
                        system_prompt = build_system_prompt(template, novel_length)
                        
                        full_prompt = system_prompt + "\n\n" + user_prompt
                        
                        with st.expander("📝 查看完整Prompt", expanded=False):
                            st.text(full_prompt)
                        
                        st.info("正在调用 MiMo 大模型生成小说，这可能需要2-3分钟...")
                        
                        max_tokens_needed = int(novel_length * 3.5)
                        
                        novel_content = client.chat(
                            messages=[
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": user_prompt}
                            ],
                            temperature=temperature,
                            max_tokens=max_tokens_needed
                        )
                        
                        st.session_state.generated_novel = {
                            "content": novel_content,
                            "category": selected_category,
                            "length": len(novel_content),
                            "input_mode": input_mode,
                            "params": {
                                "novel_length": novel_length,
                                "temperature": temperature
                            }
                        }
                        
                        st.success("🎉 小说生成成功！请切换到「已生成小说」标签查看")
                        
                    except Exception as e:
                        st.error(f"生成失败: {e}")
                        st.info("请检查API Key是否正确，以及账户余额是否充足")

with tab2:
    if st.session_state.generated_novel:
        novel = st.session_state.generated_novel
        
        col_info1, col_info2, col_info3 = st.columns(3)
        with col_info1:
            st.metric("小说分类", novel["category"])
        with col_info2:
            st.metric("字符数", f"{novel['length']:,}")
        with col_info3:
            st.metric("预估字数", f"{novel['length'] // 2:,}")
        
        st.markdown("---")
        st.subheader("📖 小说正文")
        
        st.text_area(
            "完整内容",
            value=novel["content"],
            height=600,
            disabled=True
        )
        
        col_btn1, col_btn2, col_btn3 = st.columns(3)
        
        with col_btn1:
            st.download_button(
                "📥 下载小说",
                data=novel["content"],
                file_name=f"{novel['category']}_小说_{novel['length'] // 2}字.txt",
                mime="text/plain",
                use_container_width=True
            )
        
        with col_btn2:
            if st.button("🔍 开始专业分析", type="primary", use_container_width=True):
                client = init_client()
                if not client:
                    st.error("请先配置有效的 MiMo API Key！")
                else:
                    with st.spinner("正在进行专业分析，请稍候..."):
                        try:
                            analyzer = NovelAnalyzer(client)
                            analysis = analyzer.analyze(
                                novel["content"],
                                novel["category"]
                            )
                            st.session_state.analysis_result = analysis
                            st.success("🎉 分析完成！请切换到「专业分析」标签查看")
                        except Exception as e:
                            st.error(f"分析失败: {e}")
        
        with col_btn3:
            if st.button("🗑️ 清空", use_container_width=True):
                st.session_state.generated_novel = None
                st.session_state.analysis_result = None
                st.rerun()
        
    else:
        st.info("暂无已生成的小说，请先在「小说生成」标签页生成小说")

with tab3:
    if st.session_state.analysis_result:
        analysis = st.session_state.analysis_result
        
        st.subheader("📊 专业分析报告")
        
        if analysis["template_info"]["name"]:
            st.markdown(f"""
            <div class="success-box">
            <strong>📋 小说类型：</strong>{analysis['template_info']['name']}<br>
            <strong>🎯 核心套路：</strong>{analysis['template_info']['core_routine']}
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        st.markdown(analysis["analysis"])
        
        st.markdown("---")
        
        col_a1, col_a2 = st.columns(2)
        with col_a1:
            st.download_button(
                "📥 下载分析报告",
                data=analysis["analysis"],
                file_name="小说分析报告.txt",
                mime="text/plain",
                use_container_width=True
            )
        with col_a2:
            if st.button("🔄 重新分析", type="primary", use_container_width=True):
                if st.session_state.generated_novel:
                    client = init_client()
                    if client:
                        with st.spinner("正在重新分析..."):
                            try:
                                analyzer = NovelAnalyzer(client)
                                analysis = analyzer.analyze(
                                    st.session_state.generated_novel["content"],
                                    st.session_state.generated_novel["category"]
                                )
                                st.session_state.analysis_result = analysis
                                st.rerun()
                            except Exception as e:
                                st.error(f"分析失败: {e}")
        
    else:
        st.info("暂无分析报告，请先生成小说并进行分析")
        if st.session_state.generated_novel:
            st.markdown("---")
            st.markdown("💡 提示：在「已生成小说」标签页点击「开始专业分析」按钮")

st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #888; padding: 1rem;">
    <p>📚 女频短篇小说生成器 - 基于小米 MiMo 大模型</p>
    <p>⚠️ 免责声明：本工具仅供辅助创作，最终作品请自行审核修改后再投稿</p>
</div>
""", unsafe_allow_html=True)
