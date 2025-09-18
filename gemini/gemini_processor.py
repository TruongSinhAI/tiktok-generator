from typing import Optional, Callable
from google import genai
from google.genai import types
from core.result_types import OperationResult
import time
import gc
from config import prompt


class GeminiProcessor:
    def __init__(self, api_key: str, model: str = "gemini-2.5-flash-lite"):
        if not api_key:
            raise ValueError("Gemini API key is required")
        self.client = genai.Client(api_key=api_key)
        self.model = model

        # Cấu hình sinh nội dung: nhiệt độ thấp cho chuẩn hoá TTS, giới hạn token đầu ra
        self.generate_cfg = types.GenerateContentConfig(
            temperature=0.3,
            top_p=0.8,
            candidate_count=1,
            thinking_config=types.ThinkingConfig(thinking_budget=-1),
        )

        # System prompt (đưa vào role="model")
        self.system_prompt = prompt

    def process_content(self, content: str, progress_callback: Optional[Callable[[float, str], None]] = None) -> OperationResult:
        try:
            if progress_callback:
                progress_callback(10.0, "Khởi tạo xử lý AI...")

            if not content or len(content.strip()) < 100:
                return OperationResult.error("Nội dung quá ngắn để xử lý AI")

            if progress_callback:
                progress_callback(30.0, "Gửi yêu cầu đến Gemini AI...")

            contents = [
                types.Content(
                    role="model",
                    parts=[types.Part.from_text(text=self.system_prompt)],
                ),
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=f"Nội dung cần xử lý:\n{content}")],
                ),
            ]

            # Retry cơ bản
            max_retries = 1
            last_err = None
            for attempt in range(max_retries):
                try:
                    if progress_callback:
                        progress_callback(50.0 + attempt * 15, f"Thử lần {attempt + 1}...")

                    resp = self.client.models.generate_content(
                        model=self.model,
                        contents=contents,
                        config=self.generate_cfg,
                    )

                    out = resp.text
                    print(resp)

                    if not out:
                        if attempt < max_retries - 1:
                            time.sleep(1.0)
                            continue
                        return OperationResult.error("AI trả về nội dung rỗng")

                    if len(out) < 50:
                        if attempt < max_retries - 1:
                            time.sleep(1.0)
                            continue
                        return OperationResult.error("AI trả về nội dung quá ngắn")

                    if progress_callback:
                        progress_callback(100.0, "Xử lý AI hoàn thành")

                    return OperationResult.success(out, "Nội dung đã được xử lý thành công")

                except Exception as e:
                    last_err = e
                    if attempt < max_retries - 1:
                        time.sleep(1.0)
                        continue
                    raise e

        except Exception as e:
            return OperationResult.error(f"Lỗi xử lý AI: {str(e)}")
        finally:
            gc.collect()


