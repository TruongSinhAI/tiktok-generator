from video.video_creator import VideoCreator

import os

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
    print(result.status)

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

