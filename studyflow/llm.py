from __future__ import annotations

from openai import OpenAI

from .config import get_settings


class LLMClient:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.available = bool(self.settings.openai_api_key)
        self.client = None
        if self.available:
            self.client = OpenAI(
                api_key=self.settings.openai_api_key,
                base_url=self.settings.openai_base_url,
            )

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> str:
        if not self.available or self.client is None:
            return self._fallback(system_prompt, user_prompt)

        response = self.client.chat.completions.create(
            model=self.settings.openai_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
        )
        return response.choices[0].message.content or ""

    def _fallback(self, system_prompt: str, user_prompt: str) -> str:
        preview = user_prompt[:1500]
        return f"""
当前未配置 API Key，系统已进入本地模板演示模式。

你可以在 `.env` 中配置 OPENAI_API_KEY、OPENAI_BASE_URL、OPENAI_MODEL 后获得完整 AI 生成效果。

## 模板输出

根据已上传资料，建议按以下结构整理：

### 一、核心知识点
- 提取课程中的基本概念、关键定义、重要公式和常见题型。
- 将资料按章节拆分，形成知识树。
- 对容易混淆的概念进行对比整理。

### 二、复习建议
- 先用 1 天快速通读资料，建立整体框架。
- 再用 2-3 天按章节刷题和整理错题。
- 考前 1-2 天集中背诵高频定义、公式和简答题模板。

### 三、可继续优化
- 上传更多课程资料后，系统可以生成更稳定的知识索引。
- 接入真实大模型后，可以生成更贴合资料的题目和答案解析。

### 资料片段预览
{preview}
""".strip()
