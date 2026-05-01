from typing import Dict, Any
from mimo_client import MiMoClient
from novel_templates import get_template


ANALYSIS_PROMPT = """你是一位资深的女频小说编辑，拥有十年以上的审稿经验。你精通各大平台（番茄、头条、知乎盐言、起点女生等）的签约标准和读者喜好。

现在请你对这篇小说进行专业分析，从以下几个维度展开：

【一、为什么好看？——情绪价值与叙事技巧分析】
请分析：
1. 情绪调动：这篇小说是如何调动读者情绪的？（愤怒、期待、爽感、甜蜜、心疼等）
2. 节奏控制：开篇是否抓住人？300字内是否抛出核心冲突？整体节奏是否符合短篇要求？
3. 人设构建：人物是否有层次感？是否拒绝工具人？女主是否有魅力？男主/配角是否有记忆点？
4. 细节描写：情感细节、暧昧细节、打脸细节是否到位？

【二、什么原理？——读者心理学分析】
请分析：
1. 代入感：读者为什么能代入女主？是因为身份共鸣（被忽视、被伤害、普通人逆袭）吗？
2. 期待感：是什么让读者想继续看下去？是悬念、是爽点预告、是追妻火葬场的期待？
3. 情绪释放：爽点是如何设计的？打脸场景、撒糖场景、复仇场景是否符合"情绪过山车"原理？
4. 心理满足：这篇小说满足了读者的哪些心理需求？（报复心理、补偿心理、爱情幻想、自我认同等）

【三、能否吸引读者付费？——商业价值分析】
请从以下角度分析：
1. 开篇吸引力：前300字是否能留住人？（番茄读者平均停留时间只有3秒）
2. 钩子设置：每一节结尾是否有钩子？是否让读者想"再看一章"？
3. 爽点密度：爽点间隔是否合理？是否让读者"停不下来"？
4. 付费意愿：读者是否愿意为后续内容付费？为什么？（是想看男主后悔、想看打脸、想看撒糖？）
5. 完读率预测：预测这篇小说的完读率如何？什么因素可能影响完读率？

【四、能否签约拿到稿费？——平台签约标准分析】
请对照以下标准分析：
1. 题材匹配：是否符合当前平台热门题材？（追妻、甜宠、世情、真假千金、重生等）
2. 开篇达标：是否满足"300字内抛出核心冲突"的要求？
3. 情绪价值：是否有清晰的情绪主线？（愤怒→期待→爽感、误会→试探→撒糖等）
4. 人设卖点：人物是否有"讨喜"的特质？（清醒大女主、反差萌男主、绿茶女配等）
5. 签约建议：
   - 如果能签约，优势是什么？
   - 如果不能签约，问题出在哪里？
   - 如何修改才能提高签约概率？

请以专业、客观的语气进行分析，既要指出优点，也要指出不足。分析要具体，要有例子支撑，不要空泛。

小说内容：
{novel_content}

请开始分析：
"""


class NovelAnalyzer:
    def __init__(self, client: MiMoClient):
        self.client = client
    
    def analyze(self, novel_content: str, category: str = None) -> Dict[str, Any]:
        template = None
        if category:
            template = get_template(category)
        
        system_prompt = "你是一位资深的女频小说编辑，精通各大平台的签约标准和读者喜好。"
        
        if template:
            system_prompt += f"\n\n这篇小说属于【{template.category}】类型，核心套路是：{template.core_routine}"
            system_prompt += f"\n这类小说的签约要点是：{'; '.join(template.signing_tips)}"
        
        user_prompt = ANALYSIS_PROMPT.format(novel_content=novel_content[:30000])
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        analysis_result = self.client.chat(
            messages=messages,
            temperature=0.7,
            max_tokens=8000
        )
        
        return {
            "analysis": analysis_result,
            "category": category,
            "template_info": {
                "name": template.name if template else None,
                "core_routine": template.core_routine if template else None,
                "signing_tips": template.signing_tips if template else None
            }
        }
    
    def quick_analysis(self, novel_content: str) -> Dict[str, str]:
        quick_prompt = f"""请快速分析这篇小说的以下几个关键点（每个点用1-2句话回答）：

1. 开篇质量：前300字是否抓住人？
2. 情绪主线：这篇小说的情绪主线是什么？
3. 核心卖点：最大的卖点是什么？
4. 签约概率：你觉得签约概率有多大（百分比），为什么？

小说内容（前3000字）：
{novel_content[:3000]}

请简洁回答：
"""
        
        messages = [
            {"role": "system", "content": "你是一位资深的女频小说编辑。"},
            {"role": "user", "content": quick_prompt}
        ]
        
        result = self.client.chat(
            messages=messages,
            temperature=0.7,
            max_tokens=1000
        )
        
        return {"quick_analysis": result}
