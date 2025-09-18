import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import subprocess
from typing import Optional, Callable, Tuple, List
import random
import tempfile
import shutil
from core.result_types import OperationResult, Status, NewsItem

from pydub import AudioSegment
import gc


class VideoCreator:
    def __init__(self, default_font_path: Optional[str] = None):
        self.temp_dir = None
        self.default_font_path = default_font_path

    def get_font(self, size: int, font_path: Optional[str] = None):
        """Get font object for text rendering."""
        try:
            if font_path and os.path.exists(font_path):
                return ImageFont.truetype(font_path, size)
            elif self.default_font_path and os.path.exists(self.default_font_path):
                return ImageFont.truetype(self.default_font_path, size)
            else:
                return ImageFont.load_default()
        except Exception:
            return ImageFont.load_default()

    def create_video(self, images_dir: str, audio_path: str, output_path: str,
                     title: str = "", date: str = "",
                     fps: int = 30, size: Tuple[int, int] = (1080, 1920),
                     min_duration_per_image: float = 4.0,
                     transition_sec: float = 0.6,
                     zoom_min: float = 1.02,
                     zoom_max: float = 1.10,
                     background_image_path: Optional[str] = None,
                     bg_blur: float = 2.0,
                     bg_darken: float = 0.15,
                     logo_path: Optional[str] = None,
                     font_path: Optional[str] = None,
                     progress_callback: Optional[Callable] = None) -> OperationResult:
        try:
            if progress_callback:
                progress_callback(5.0, "Khởi tạo quá trình tạo video...")

            # Create temporary directory
            self.temp_dir = tempfile.mkdtemp(prefix="video_creation_")

            # Validate inputs
            if not os.path.exists(audio_path):
                return OperationResult.error("Không tìm thấy file audio")

            # Get valid images
            image_files = self._get_valid_images(images_dir)
            if len(image_files) < 3:
                return OperationResult.error(f"Cần ít nhất 3 hình ảnh, chỉ có {len(image_files)}")

            if progress_callback:
                progress_callback(10.0, f"Tìm thấy {len(image_files)} hình ảnh hợp lệ")

            # Get audio duration
            audio_duration = self._get_audio_duration(audio_path)
            if audio_duration < 5:
                return OperationResult.error("Audio quá ngắn (tối thiểu 5 giây)")

            if progress_callback:
                progress_callback(15.0, f"Audio dài {audio_duration:.1f}s")

            # Prepare static background
            if background_image_path and os.path.exists(background_image_path):
                static_background = self._prepare_static_background(
                    background_image_path, size, blur_radius=bg_blur, darken=bg_darken
                )
            else:
                static_background = Image.new("RGB", size, (0, 0, 0))

            # Generate video frames
            temp_video_path = os.path.join(self.temp_dir, "temp_video.mp4")

            success = self._generate_video_frames(
                image_files, temp_video_path, audio_duration, fps, size,
                min_duration_per_image, transition_sec, zoom_min, zoom_max,
                static_background, logo_path, date, title, font_path, progress_callback
            )

            if not success:
                return OperationResult.error("Không thể tạo video frames")

            if progress_callback:
                progress_callback(80.0, "Đang kết hợp audio và video...")

            # Merge audio and video
            success = self._merge_audio_video(temp_video_path, audio_path, output_path, progress_callback)

            if not success:
                return OperationResult.error("Không thể kết hợp audio và video")

            # Validate output
            if not os.path.exists(output_path) or os.path.getsize(output_path) < 10000:
                return OperationResult.error("Video được tạo không hợp lệ")

            if progress_callback:
                progress_callback(100.0, "Tạo video hoàn thành!")

            ans = OperationResult.success( 
                output_path,
                f"Video đã được tạo thành công: {os.path.basename(output_path)}"
            )
            ans.status = Status.SUCCESS
            return ans

        except Exception as e:
            return OperationResult.error(f"Lỗi tạo video: {str(e)}")
        finally:
            self._cleanup()
            gc.collect()

    def _get_valid_images(self, images_dir: str) -> List[str]:
        """Get list of valid image files from directory."""
        valid_extensions = ('.jpg', '.jpeg', '.png')
        valid_images = []

        if not os.path.exists(images_dir):
            return valid_images

        files = os.listdir(images_dir)
        for f in files:
            if f.lower().endswith(valid_extensions):
                filepath = os.path.join(images_dir, f)
                if self._validate_image(filepath):
                    valid_images.append(filepath)

        return valid_images

    @staticmethod
    def _validate_image(image_path: str) -> bool:
        """Validate if an image file can be opened and processed."""
        if not os.path.exists(image_path):
            return False

        try:
            with Image.open(image_path) as img:
                img.verify()
            return True
        except (IOError, SyntaxError):
            return False

    def _get_audio_duration(self, audio_path: str) -> float:
        try:
            audio = AudioSegment.from_file(audio_path)
            return audio.duration_seconds
        except Exception as e:
            raise Exception(f"Cannot read audio file: {e}")

    @staticmethod
    def _prepare_static_background(
            bg_path: str,
            target_size: Tuple[int, int],
            blur_radius: float = 2.0,
            darken: float = 0.15
    ) -> Image.Image:
        """Prepare a static background image."""
        W, H = target_size

        with Image.open(bg_path) as img:
            img = img.convert("RGB")
            w, h = img.size

            # Scale to cover entire frame
            scale = max(W / float(w), H / float(h))
            new_w, new_h = int(round(w * scale)), int(round(h * scale))
            img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

            # Center crop to exact target size
            left = (new_w - W) // 2
            top = (new_h - H) // 2
            img = img.crop((left, top, left + W, top + H))

            # Apply blur effect
            if blur_radius > 0:
                img = img.filter(ImageFilter.GaussianBlur(blur_radius))

            # Apply darkening effect
            if darken > 0:
                enhancer = ImageEnhance.Brightness(img)
                img = enhancer.enhance(1.0 - darken)

            return img

    @staticmethod
    def _fit_width_preserve_ratio(image_path: str, target_size: Tuple[int, int]) -> Image.Image:
        """Scale image to fit target width while preserving aspect ratio."""
        W, H = target_size

        with Image.open(image_path) as img:
            img = img.convert("RGB")
            w, h = img.size

            # Scale to match target width
            scale = W / float(w)
            new_w, new_h = int(round(w * scale)), int(round(h * scale))
            img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

            # If height exceeds target, center crop
            if new_h >= H:
                top = (new_h - H) // 2
                img = img.crop((0, top, W, top + H))

            return img

    def _add_overlays(
            self,
            image: Image.Image,
            target_size: Tuple[int, int],
            logo_path: Optional[str] = None,
            date_text: Optional[str] = None,
            title_text: Optional[str] = None,
            font_path: Optional[str] = None
    ) -> Image.Image:
        """Add logo, date, and title overlays to image."""
        W, H = target_size
        img = image.copy()
        draw = ImageDraw.Draw(img)

        # Padding from edges
        padding = 20
        logo_size = (1200, 800)  # Logo size

        # Add logo to top-right corner
        if logo_path and os.path.exists(logo_path):
            try:
                with Image.open(logo_path) as logo:
                    logo = logo.convert("RGBA")
                    # Resize logo while maintaining aspect ratio
                    logo.thumbnail(logo_size, Image.Resampling.LANCZOS)

                    # Position in top-right corner
                    logo_x = W - logo.size[0] - padding
                    logo_y = padding

                    # Create a new image for alpha blending
                    if logo.mode == 'RGBA':
                        img.paste(logo, (logo_x, logo_y), logo)
                    else:
                        img.paste(logo, (logo_x, logo_y))

            except Exception as e:
                print(f"Error adding logo: {e}")

        # Add date text to top-left corner
        if date_text:
            try:
                date_font = self.get_font(48, font_path)

                # Position in top-left corner
                date_x = padding
                date_y = padding + 400

                # Add text shadow for better visibility
                shadow_offset = 10
                draw.text((date_x + shadow_offset, date_y + shadow_offset),
                          date_text, font=date_font, fill=(0, 0, 0, 128))
                draw.text((date_x, date_y), date_text, font=date_font, fill=(255, 255, 255))

            except Exception as e:
                print(f"Error adding date text: {e}")

        # Add title text to bottom half (centered)
        if title_text:
            try:
                title_font = self.get_font(48, font_path)

                # Word wrap for long titles
                words = title_text.split()
                lines = []
                current_line = []
                max_width = W - 2 * padding

                for word in words:
                    test_line = ' '.join(current_line + [word])
                    bbox = draw.textbbox((0, 0), test_line, font=title_font)
                    if bbox[2] - bbox[0] <= max_width:
                        current_line.append(word)
                    else:
                        if current_line:
                            lines.append(' '.join(current_line))
                            current_line = [word]
                        else:
                            lines.append(word)

                if current_line:
                    lines.append(' '.join(current_line))

                # Calculate total text height
                line_height = 60

                # Position in bottom half, centered - using original coordinates
                start_y = 1370

                for i, line in enumerate(lines):
                    bbox = draw.textbbox((0, 0), line, font=title_font)
                    text_width = bbox[2] - bbox[0]
                    text_x = (W - text_width) // 2
                    text_y = start_y + i * line_height

                    # Add text shadow
                    shadow_offset = 5
                    draw.text((text_x + shadow_offset, text_y + shadow_offset),
                              line, font=title_font, fill=(0, 0, 0, 128))
                    draw.text((text_x, text_y), line, font=title_font, fill=(255, 255, 255))

            except Exception as e:
                print(f"Error adding title text: {e}")

        return img

    @staticmethod
    def _composite_on_background(
            foreground: Image.Image,
            background: Image.Image,
            target_size: Tuple[int, int]
    ) -> Image.Image:
        """Composite foreground image onto static background."""
        W, H = target_size
        fg_w, fg_h = foreground.size

        # Create canvas from background
        canvas = background.copy()

        # Center foreground vertically
        y_offset = (H - fg_h) // 2
        canvas.paste(foreground, (0, max(0, y_offset)))

        return canvas

    def _apply_ken_burns_with_overlays(
            self,
            foreground_image: Image.Image,
            static_background: Image.Image,
            zoom_factor: float,
            target_size: Tuple[int, int],
            logo_path: Optional[str] = None,
            date_text: Optional[str] = None,
            title_text: Optional[str] = None,
            font_path: Optional[str] = None
    ) -> np.ndarray:
        """Apply Ken Burns zoom effect to foreground, composite on background, and add overlays."""
        W, H = target_size

        # Zoom only the foreground image
        fg_w, fg_h = foreground_image.size
        new_w = int(fg_w * zoom_factor)
        new_h = int(fg_h * zoom_factor)

        zoomed_fg = foreground_image.resize((new_w, new_h), Image.Resampling.LANCZOS)

        # Center crop the zoomed foreground to original size
        if new_w >= fg_w and new_h >= fg_h:
            left = (new_w - fg_w) // 2
            top = (new_h - fg_h) // 2
            zoomed_fg = zoomed_fg.crop((left, top, left + fg_w, top + fg_h))
        else:
            # If zoom < 1.0, create canvas and paste centered
            canvas = Image.new("RGBA", (fg_w, fg_h), (0, 0, 0, 0))
            paste_x = (fg_w - new_w) // 2
            paste_y = (fg_h - new_h) // 2
            canvas.paste(zoomed_fg, (paste_x, paste_y))
            zoomed_fg = canvas.convert("RGB")

        # Composite zoomed foreground on static background
        result = static_background.copy()

        # Center the foreground vertically on the background
        y_offset = (H - fg_h) // 2
        result.paste(zoomed_fg, (0, max(0, y_offset)))

        # Add overlays (logo, date, title)
        result = self._add_overlays(
            result, target_size, logo_path, date_text, title_text, font_path
        )

        # Convert to OpenCV format
        return cv2.cvtColor(np.array(result), cv2.COLOR_RGB2BGR)

    @staticmethod
    def _crossfade_transition(
            frame_a: np.ndarray,
            frame_b: np.ndarray,
            alpha: float
    ) -> np.ndarray:
        """Create crossfade transition between two frames."""
        return cv2.addWeighted(frame_a, 1.0 - alpha, frame_b, alpha, 0.0)

    def _generate_video_frames(self, image_files: List[str], output_path: str,
                               audio_duration: float, fps: int, size: Tuple[int, int],
                               min_duration_per_image: float, transition_sec: float,
                               zoom_min: float, zoom_max: float, static_background: Image.Image,
                               logo_path: Optional[str], date_text: Optional[str],
                               title_text: Optional[str], font_path: Optional[str],
                               progress_callback: Optional[Callable]) -> bool:
        try:
            W, H = size

            # Initialize video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            writer = cv2.VideoWriter(output_path, fourcc, fps, size)

            if not writer.isOpened():
                return False

            # Calculate timing - same as original
            total_frames_needed = int(round(audio_duration * fps))
            num_images = len(image_files)
            transition_frames = int(round(transition_sec * fps)) if num_images > 1 else 0

            min_frames_per_image = int(round(min_duration_per_image * fps))
            max_possible_images = total_frames_needed // (
                min_frames_per_image + transition_frames) if transition_frames > 0 else total_frames_needed // min_frames_per_image

            images_to_use = min(num_images, max(1, max_possible_images))
            selected_image_paths = image_files[:images_to_use]

            total_transition_frames = (images_to_use - 1) * transition_frames if images_to_use > 1 else 0
            content_frames_available = total_frames_needed - total_transition_frames
            frames_per_image = max(min_frames_per_image, content_frames_available // images_to_use)

            # Prepare foreground images
            foreground_images = []
            for image_path in selected_image_paths:
                foreground = self._fit_width_preserve_ratio(image_path, size)
                foreground_images.append(foreground)

            # Generate animation parameters
            zoom_directions = [random.choice(['in', 'out']) for _ in range(images_to_use)]
            zoom_factors = [random.uniform(zoom_min, zoom_max) for _ in range(images_to_use)]
            transition_types = [
                random.choice(['crossfade', 'fade_to_background'])
                for _ in range(max(0, images_to_use - 1))
            ]

            frames_written = 0

            def write_frame(frame: np.ndarray):
                nonlocal frames_written
                writer.write(frame)
                frames_written += 1

                # Report progress
                if progress_callback and frames_written % 30 == 0:
                    video_progress = 15.0 + (frames_written / total_frames_needed) * 60.0
                    progress_callback(video_progress, f"Tạo video: {frames_written}/{total_frames_needed} frames")

            # Process each selected image
            for i in range(images_to_use):
                foreground_img = foreground_images[i]
                direction = zoom_directions[i]
                zoom_factor = zoom_factors[i]

                # Generate frames with Ken Burns effect
                for frame_idx in range(frames_per_image):
                    progress = frame_idx / max(1, frames_per_image - 1) if frames_per_image > 1 else 0

                    if direction == 'in':
                        current_zoom = 1.0 + progress * (zoom_factor - 1.0)
                    else:
                        current_zoom = zoom_factor - progress * (zoom_factor - 1.0)

                    # Apply zoom and add overlays
                    final_frame = self._apply_ken_burns_with_overlays(
                        foreground_img, static_background, current_zoom, size,
                        logo_path, date_text, title_text, font_path
                    )
                    write_frame(final_frame)

                # Add transitions
                if i < images_to_use - 1 and transition_frames > 0:
                    transition_type = transition_types[i]
                    next_foreground = foreground_images[i + 1]
                    next_direction = zoom_directions[i + 1]
                    next_zoom_factor = zoom_factors[i + 1]

                    if transition_type == 'crossfade':
                        for t_frame in range(transition_frames):
                            alpha = (t_frame + 1) / (transition_frames + 1)

                            final_zoom = zoom_factor if direction == 'in' else 1.0
                            frame_a = self._apply_ken_burns_with_overlays(
                                foreground_img, static_background, final_zoom, size,
                                logo_path, date_text, title_text, font_path
                            )

                            initial_zoom = 1.0 if next_direction == 'in' else next_zoom_factor
                            frame_b = self._apply_ken_burns_with_overlays(
                                next_foreground, static_background, initial_zoom, size,
                                logo_path, date_text, title_text, font_path
                            )

                            blended = self._crossfade_transition(frame_a, frame_b, alpha)
                            write_frame(blended)

                    elif transition_type == 'fade_to_background':
                        half_transition = transition_frames // 2

                        final_zoom = zoom_factor if direction == 'in' else 1.0
                        final_frame = self._apply_ken_burns_with_overlays(
                            foreground_img, static_background, final_zoom, size,
                            logo_path, date_text, title_text, font_path
                        )

                        # Add overlays to background for consistency
                        bg_with_overlays = self._add_overlays(
                            static_background, size, logo_path, date_text, title_text, font_path
                        )
                        bg_bgr = cv2.cvtColor(np.array(bg_with_overlays), cv2.COLOR_RGB2BGR)

                        for t_frame in range(half_transition):
                            alpha = (t_frame + 1) / (half_transition + 1)
                            blended = self._crossfade_transition(final_frame, bg_bgr, alpha)
                            write_frame(blended)

                        initial_zoom = 1.0 if next_direction == 'in' else next_zoom_factor
                        initial_frame = self._apply_ken_burns_with_overlays(
                            next_foreground, static_background, initial_zoom, size,
                            logo_path, date_text, title_text, font_path
                        )

                        remaining_frames = transition_frames - half_transition
                        for t_frame in range(remaining_frames):
                            alpha = (t_frame + 1) / (remaining_frames + 1)
                            blended = self._crossfade_transition(bg_bgr, initial_frame, alpha)
                            write_frame(blended)

            # Pad if needed
            if frames_written < total_frames_needed:
                frames_to_pad = total_frames_needed - frames_written
                bg_with_overlays = self._add_overlays(
                    static_background, size, logo_path, date_text, title_text, font_path
                )
                bg_bgr = cv2.cvtColor(np.array(bg_with_overlays), cv2.COLOR_RGB2BGR)


                for _ in range(frames_to_pad):
                    write_frame(bg_bgr)

            writer.release()
            return True

        except Exception as e:
            print(f"Frame generation error: {e}")
            return False

    def _merge_audio_video(self, video_path: str, audio_path: str, output_path: str,
                           progress_callback: Optional[Callable]) -> bool:
        try:
            if progress_callback:
                progress_callback(85.0, "Đang kết hợp audio và video...")

            # Create output directory
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

            # FFmpeg command - same as original
            cmd = [
                "ffmpeg", "-y",
                "-loglevel", "error",
                "-i", video_path,
                "-i", audio_path,
                "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k",
                "-map", "0:v:0", "-map", "1:a:0",
                "-shortest",
                output_path
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

            if result.returncode != 0:
                print(f"FFmpeg error: {result.stderr}")
                return False

            if progress_callback:
                progress_callback(95.0, "Hoàn thiện video...")

            return True

        except subprocess.TimeoutExpired:
            print("FFmpeg timeout")
            return False
        except Exception as e:
            print(f"Merge error: {e}")
            return False

    def _cleanup(self):
        """Clean up temporary files"""
        if self.temp_dir and os.path.exists(self.temp_dir):
            try:
                shutil.rmtree(self.temp_dir)
            except Exception as e:
                print(f"Cleanup error: {e}")


# Fake OperationResult class for testing (replace with your actual import)
class OperationResult:
    def __init__(self, success: bool, data=None, message: str = ""):
        self.success = success
        self.data = data
        self.message = message
    
    @classmethod
    def success(cls, data, message: str = ""):
        return cls(True, data, message)
    
    @classmethod
    def error(cls, message: str):
        return cls(False, None, message)


if __name__ == "__main__":
    # Example usage and testing
    creator = VideoCreator()

    # Test paths - thay đổi các path này theo hệ thống của bạn
    test_audio_path = r"E:\_Projects\tiktok_generator\tiktok_generator\output\VuChayKhien4NguoiTuVongOHaNoiNhanChungKePhutNgonLuaBungLenBenTrongXuongCoKhi\output.wav"
    test_images_dir = r"E:\_Projects\tiktok_generator\tiktok_generator\output\VuChayKhien4NguoiTuVongOHaNoiNhanChungKePhutNgonLuaBungLenBenTrongXuongCoKhi"
    test_output_path = r"E:\_Projects\tiktok_generator\tiktok_generator\output\VuChayKhien4NguoiTuVongOHaNoiNhanChungKePhutNgonLuaBungLenBenTrongXuongCoKhi\test_output_video.mp4"
    test_bg_path = r"E:\_Projects\tiktok_generator\tiktok_generator\background.jpg"
    test_logo_path = r"E:\_Projects\tiktok_generator\tiktok_generator\logo.png"
    test_font_path = r"C:\Windows\Fonts\arial.ttf"  # Windows font path

    # Progress callback function for testing
    def test_progress_callback(progress: float, message: str):
        print(f"Progress: {progress:.1f}% - {message}")

    print("=== TESTING VIDEO CREATOR ===")
    print(f"Audio path exists: {os.path.exists(test_audio_path)}")
    print(f"Images dir exists: {os.path.exists(test_images_dir)}")
    print(f"Background exists: {os.path.exists(test_bg_path)}")
    print(f"Logo exists: {os.path.exists(test_logo_path)}")
    print()

    # Test video creation
    result = creator.create_video(
        images_dir=test_images_dir,
        audio_path=test_audio_path,
        output_path=test_output_path,
        title="Vụ cháy khiến 4 người tử vong ở Hà Nội. Nhân chứng kể phút ngọn lửa bùng lên bên trong xưởng cơ khí",
        date="17/09/2025",
        fps=30,
        size=(1080, 1920),
        min_duration_per_image=4.0,
        transition_sec=0.6,
        zoom_min=1.02,
        zoom_max=1.10,
        background_image_path=test_bg_path,
        bg_blur=2.0,
        bg_darken=0.15,
        logo_path=test_logo_path,
        font_path=test_font_path,
        progress_callback=test_progress_callback
    )

    print("\n=== RESULT ===")
    if result.success:
        print(f"✅ SUCCESS: {result.message}")
        print(f"📹 Output file: {result.data}")
        if os.path.exists(result.data):
            file_size = os.path.getsize(result.data) / (1024 * 1024)  # MB
            print(f"📊 File size: {file_size:.2f} MB")
        else:
            print("⚠️ Output file not found!")
    else:
        print(f"❌ FAILED: {result.message}")

    print("\n=== TEST COMPLETED ===")