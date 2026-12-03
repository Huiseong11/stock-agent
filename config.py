"""설정 한 곳에 모으기. 모델은 환경변수로 교체 가능."""
import os

MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:7b")  # 후보. 실제 모델은 나중에 확정
