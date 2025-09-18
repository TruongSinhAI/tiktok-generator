import edge_tts
import asyncio
import os
from typing import Optional, Callable
from core.result_types import OperationResult
from core.utils import ensure_same_drive_temp, safe_move_file
import gc


class TTSGenerator:
    def __init__(self):
        self.voice = "vi-VN-NamMinhNeural"  # Male voice
        self.rate = "+20%"
        self.pitch = "+0Hz"
        self.volume = "+0%"

    def generate_audio(self, text: str, output_path: str,
                       progress_callback: Optional[Callable] = None) -> OperationResult:
        try:
            if progress_callback:
                progress_callback(10.0, "Khởi tạo text-to-speech...")

            if not text or len(text.strip()) < 20:
                return OperationResult.error("Văn bản quá ngắn để tạo audio")

            # Create output directory
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

            if progress_callback:
                progress_callback(30.0, "Đang tạo audio từ văn bản...")

            # Use temporary file on the same drive
            temp_path = ensure_same_drive_temp(output_path)

            try:
                # Run async TTS
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)

                loop.run_until_complete(
                    self._async_generate(text, temp_path, progress_callback)
                )

            except Exception as e:
                raise Exception(f"TTS generation failed: {str(e)}")
            finally:
                try:
                    loop.close()
                except:
                    pass

            # Verify file was created
            if not os.path.exists(temp_path) or os.path.getsize(temp_path) < 1000:
                return OperationResult.error("Không thể tạo file audio")

            # Move to final location safely
            if not safe_move_file(temp_path, output_path):
                return OperationResult.error("Không thể di chuyển file audio tới vị trí cuối")

            if progress_callback:
                progress_callback(100.0, "Tạo audio hoàn thành")

            # Get audio duration for info
            duration = self._get_audio_duration(output_path)

            return OperationResult.success(
                output_path,
                f"Audio đã tạo thành công ({duration:.1f}s)"
            )

        except Exception as e:
            return OperationResult.error(f"Lỗi tạo audio: {str(e)}")
        finally:
            gc.collect()

    async def _async_generate(self, text: str, output_path: str, progress_callback: Optional[Callable]):
        try:
            if progress_callback:
                progress_callback(60.0, "Đang tổng hợp giọng nói...")

            # Create TTS communicate object
            communicate = edge_tts.Communicate(
                text,
                self.voice,
                rate=self.rate,
                pitch=self.pitch,
                volume=self.volume
            )

            # Save audio
            await communicate.save(output_path)

            if progress_callback:
                progress_callback(90.0, "Đang hoàn thiện file audio...")

        except Exception as e:
            raise Exception(f"Edge TTS error: {str(e)}")

    def _get_audio_duration(self, audio_path: str) -> float:
        try:
            from pydub import AudioSegment
            audio = AudioSegment.from_file(audio_path)
            return audio.duration_seconds
        except:
            return 0.0

    def get_available_voices(self):
        """Get list of available Vietnamese voices"""
        return [
            "vi-VN-NamMinhNeural",  # Male
            "vi-VN-HoaiMyNeural"  # Female
        ]