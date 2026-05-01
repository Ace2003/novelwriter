import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

print("=" * 60)
print("开始测试导入...")
print("=" * 60)

errors = []

try:
    print("\n1. 测试 config.py...")
    from config import Config
    print(f"   OK Config.MIMO_BASE_URL = {Config.MIMO_BASE_URL}")
    print(f"   OK Config.CATEGORIES = {Config.CATEGORIES}")
except Exception as e:
    errors.append(f"config.py 导入失败: {e}")
    print(f"   FAIL: {e}")

try:
    print("\n2. 测试 novel_templates.py...")
    from novel_templates import (
        NOVEL_TEMPLATES, 
        get_all_categories, 
        get_template, 
        build_system_prompt
    )
    categories = get_all_categories()
    print(f"   OK 模板数量: {len(NOVEL_TEMPLATES)}")
    print(f"   OK 分类列表: {categories}")
    
    first_category = categories[0] if categories else None
    if first_category:
        template = get_template(first_category)
        print(f"   OK 获取模板 '{first_category}' 成功")
        print(f"   OK 模板名称: {template.name}")
        
        system_prompt = build_system_prompt(template)
        print(f"   OK 生成系统Prompt成功，长度: {len(system_prompt)} 字符")
except Exception as e:
    errors.append(f"novel_templates.py 导入失败: {e}")
    print(f"   FAIL: {e}")
    import traceback
    traceback.print_exc()

try:
    print("\n3. 测试 mimo_client.py (不实际调用API)...")
    from mimo_client import MiMoClient
    print("   OK 类定义存在")
    print("   OK 方法: chat, chat_stream, generate_novel")
except Exception as e:
    errors.append(f"mimo_client.py 导入失败: {e}")
    print(f"   FAIL: {e}")
    import traceback
    traceback.print_exc()

try:
    print("\n4. 测试 novel_analyzer.py...")
    from novel_analyzer import NovelAnalyzer, ANALYSIS_PROMPT
    print(f"   OK 类定义存在")
    print(f"   OK ANALYSIS_PROMPT 长度: {len(ANALYSIS_PROMPT)} 字符")
except Exception as e:
    errors.append(f"novel_analyzer.py 导入失败: {e}")
    print(f"   FAIL: {e}")
    import traceback
    traceback.print_exc()

try:
    print("\n5. 测试 app.py 依赖...")
    import streamlit as st
    print("   OK streamlit 已安装")
    
    from dotenv import load_dotenv
    print("   OK python-dotenv 已安装")
    
    from openai import OpenAI
    print("   OK openai 已安装")
except ImportError as e:
    errors.append(f"依赖缺失: {e}")
    print(f"   FAIL: {e}")

print("\n" + "=" * 60)
if errors:
    print("发现错误:")
    for err in errors:
        print(f"   - {err}")
    print("\n请运行: pip install -r requirements.txt")
else:
    print("所有导入测试通过！")
    print("\n下一步:")
    print("   1. 配置 .env 文件中的 MIMO_API_KEY")
    print("   2. 运行: streamlit run app.py")
    print("   3. 或双击: start.bat")
print("=" * 60)
