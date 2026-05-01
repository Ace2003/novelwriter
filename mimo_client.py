from openai import OpenAI
from typing import List, Dict, Optional, Generator
from config import Config


class MiMoClient:
    def __init__(self, api_key: str = None, base_url: str = None, model: str = None):
        self.api_key = api_key or Config.MIMO_API_KEY
        self.base_url = base_url or Config.MIMO_BASE_URL
        self.model = model or Config.MIMO_MODEL
        
        if not self.api_key:
            raise ValueError("MiMo API Key 未设置，请在 .env 文件中配置 MIMO_API_KEY")
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
    
    def chat(
        self,
        messages: List[Dict],
        temperature: float = 0.8,
        max_tokens: int = 4096,
        top_p: float = 0.95,
        stream: bool = False
    ) -> str:
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=top_p,
            stream=stream
        )
        return completion.choices[0].message.content
    
    def chat_stream(
        self,
        messages: List[Dict],
        temperature: float = 0.8,
        max_tokens: int = 4096,
        top_p: float = 0.95
    ) -> Generator[str, None, None]:
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=top_p,
            stream=True
        )
        for chunk in completion:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    
    def generate_novel(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.8,
        max_tokens: int = 8000,
        stream: bool = False
    ):
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        if stream:
            return self.chat_stream(messages, temperature, max_tokens)
        else:
            return self.chat(messages, temperature, max_tokens)
