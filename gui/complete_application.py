#!/usr/bin/env python3
"""
Complete TikTok Generator GUI Application
Author: TruongSinhAI
Date: 2025-01-17
"""

import sys
import os
import traceback
from typing import Optional, List
from datetime import datetime
import threading
import gc

# Add parent directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

# PyQt5 imports
try:
    from PyQt5.QtWidgets import (
        QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QWidget,
        QPushButton, QLabel, QTextEdit, QProgressBar, QListWidget,
        QListWidgetItem, QSplitter, QGroupBox, QScrollArea, QFrame,
        QMessageBox, QFileDialog, QComboBox, QSpinBox, QCheckBox,
        QTabWidget, QFormLayout, QLineEdit
    )
    from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread, QMutex, QMutexLocker
    from PyQt5.QtGui import QFont, QPixmap, QPalette, QColor
except ImportError as e:
    print(f"❌ PyQt5 not found: {e}")
    print("🔧 Please install PyQt5: pip install PyQt5")
    sys.exit(1)

# Application imports
from core.logger import get_logger
from core.safe_workers import SafeThreadManager
from core.result_types import OperationResult, Status, NewsItem
from core.utils import vietnamese_to_safe_name
from news.get_news_memory_safe import GetNewsMemorySafe
from gemini.gemini_processor import GeminiProcessor
from audio.tts_generator import TTSGenerator
from images.image_downloader import ImageDownloader
from video.video_creator import VideoCreator

# Environment and configuration
from dotenv import load_dotenv, find_dotenv

env_path = find_dotenv()
load_dotenv(env_path, override=True)

# Load environment variables
load_dotenv()

class AutomationPipeline:
    """Complete automation pipeline for TikTok video generation"""
    
    def __init__(self):
        self.logger = get_logger("Pipeline")
        
        # Initialize API keys
        self.google_api_key = os.getenv('GOOGLE_API_KEY')
        self.serp_api_key = os.getenv('SERP_API')
        
        if not self.google_api_key:
            raise ValueError("❌ GOOGLE_API_KEY not found in .env file")
        if not self.serp_api_key:
            raise ValueError("❌ SERP_API not found in .env file")
        
        # Initialize components
        self.news_fetcher = GetNewsMemorySafe()
        self.gemini_processor = GeminiProcessor(self.google_api_key)
        self.tts_generator = TTSGenerator()
        self.image_downloader = ImageDownloader(self.serp_api_key)
        self.video_creator = VideoCreator()
        
        self.logger.success("🚀 Pipeline initialized successfully")
    
    def run_complete_pipeline(self, selected_news: NewsItem, output_dir: str, 
                             progress_callback: Optional[callable] = None) -> OperationResult:
        """Run the complete automation pipeline"""
        try:
            self.logger.separator("STARTING COMPLETE PIPELINE")
            self.logger.info(f"📰 Processing news: {selected_news.title[:100]}...")
            
            # Step 1: Get detailed content
            if progress_callback:
                progress_callback(5.0, "📖 Lấy nội dung chi tiết...")
            
            self.logger.step("Step 1", "Getting detailed content")
            detail_result = self.news_fetcher.get_detail(selected_news.link, progress_callback)
            
            if detail_result.status != Status.SUCCESS:
                self.logger.error(f"Failed to get detail: {detail_result.error}")
                return detail_result
            
            detailed_content = detail_result.data
            self.logger.success(f"✅ Retrieved {len(detailed_content)} characters of content")
            
            # Step 2: Process content with AI
            if progress_callback:
                progress_callback(20.0, "🤖 Xử lý nội dung với AI...")
            
            self.logger.step("Step 2", "Processing content with Gemini AI")
            ai_result = self.gemini_processor.process_content(detailed_content, progress_callback)
            
            if ai_result.status != Status.SUCCESS:
                self.logger.error(f"AI processing failed: {ai_result.error}")
                return ai_result
            
            processed_content = ai_result.data
            selected_news.processed_content = processed_content
            self.logger.success(f"✅ AI processed content: {len(processed_content)} characters")
            
            # Step 3: Generate audio
            if progress_callback:
                progress_callback(40.0, "🎵 Tạo audio từ văn bản...")
            
            self.logger.step("Step 3", "Generating Vietnamese TTS audio")
            audio_path = os.path.join(output_dir, "output.wav")
            
            audio_result = self.tts_generator.generate_audio(
                processed_content, audio_path, progress_callback
            )
            
            if audio_result.status != Status.SUCCESS:
                self.logger.error(f"Audio generation failed: {audio_result.error}")
                return audio_result
            
            selected_news.audio_path = audio_path
            self.logger.success(f"✅ Audio generated: {audio_path}")
            
            # Step 4: Download images
            if progress_callback:
                progress_callback(60.0, "🖼️ Tải hình ảnh...")
            
            self.logger.step("Step 4", "Downloading relevant images")
            # Create search query from title
            search_query = f"{selected_news.title} tin tức Việt Nam"
            
            images_result = self.image_downloader.search_and_download(
                search_query, output_dir, max_images=10, progress_callback=progress_callback
            )
            
            if images_result.status != Status.SUCCESS:
                self.logger.error(f"Image download failed: {images_result.error}")
                return images_result
            
            image_paths = images_result.data
            selected_news.images = image_paths
            self.logger.success(f"✅ Downloaded {len(image_paths)} images")
            
            # Step 5: Create video
            if progress_callback:
                progress_callback(80.0, "🎬 Tạo video với hiệu ứng...")
            
            self.logger.step("Step 5", "Creating video with Ken Burns effects")
            video_path = os.path.join(output_dir, "output_video.mp4")
            
            test_bg_path = r"E:\_Projects\tiktok_generator\tiktok_generator\background.jpg"
            test_logo_path = r"E:\_Projects\tiktok_generator\tiktok_generator\logo.png"
            test_font_path = r"C:\Windows\Fonts\arial.ttf"  # Windows font path
            
            video_result = self.video_creator.create_video(
                images_dir=output_dir,
                audio_path=audio_path,
                output_path=video_path,
                title=selected_news.title,
                date=selected_news.pub_date,
                progress_callback=progress_callback,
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
            )
            
            if video_result.status != Status.SUCCESS:
                self.logger.error(f"Video creation failed: {video_result.error}")
                return video_result
            
            selected_news.video_path = video_path
            
            if progress_callback:
                progress_callback(100.0, "🎉 Hoàn thành!")
            
            self.logger.separator("PIPELINE COMPLETED SUCCESSFULLY")
            self.logger.success(f"🎉 Complete video created: {video_path}")
            
            return OperationResult.success(
                selected_news,
                f"Video TikTok đã được tạo thành công: {os.path.basename(video_path)}"
            )
            
        except Exception as e:
            error_msg = f"Pipeline error: {str(e)}"
            self.logger.error(error_msg)
            self.logger.debug(f"Traceback: {traceback.format_exc()}")
            return OperationResult.error(error_msg)
        finally:
            gc.collect()


class NewsListWidget(QListWidget):
    """Custom news list widget with enhanced display"""
    
    def __init__(self):
        super().__init__()
        self.setAlternatingRowColors(True)
        self.setSelectionMode(QListWidget.SingleSelection)
        
    def add_news_item(self, news: NewsItem):
        """Add a news item to the list"""
        item = QListWidgetItem()
        item.setText(f"📰 {news.title}")
        item.setData(Qt.UserRole, news)
        item.setToolTip(f"🕒 {news.pub_date}\n📝 {news.description[:200]}...")
        self.addItem(item)
    
    def get_selected_news(self) -> Optional[NewsItem]:
        """Get the currently selected news item"""
        current_item = self.currentItem()
        if current_item:
            return current_item.data(Qt.UserRole)
        return None


class LogWidget(QTextEdit):
    """Enhanced log widget with color support"""
    
    def __init__(self):
        super().__init__()
        self.setReadOnly(True)
        self.document().setMaximumBlockCount(1000)  # Limit log size
        
        # Set font
        font = QFont("Consolas", 9)
        font.setStyleHint(QFont.Monospace)
        self.setFont(font)
    
    def append_log(self, message: str):
        """Append a log message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}"
        self.append(formatted_message)
        
        # Auto-scroll to bottom
        scrollbar = self.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())


class ProgressWidget(QWidget):
    """Progress display widget"""
    
    def __init__(self):
        super().__init__()
        
        layout = QVBoxLayout(self)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        layout.addWidget(self.progress_bar)
        
        # Status label
        self.status_label = QLabel("Sẵn sàng...")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)
    
    def update_progress(self, value: float, message: str = ""):
        """Update progress"""
        self.progress_bar.setValue(int(value))
        if message:
            self.status_label.setText(message)


class TikTokGeneratorGUI(QMainWindow):
    """Main application window"""
    
    # Signals
    log_signal = pyqtSignal(str)
    progress_signal = pyqtSignal(float, str)
    news_loaded_signal = pyqtSignal(list)
    generation_complete_signal = pyqtSignal(OperationResult)
    
    def __init__(self):
        super().__init__()
        
        self.logger = get_logger("GUI")
        self.thread_manager = SafeThreadManager()
        self.pipeline = None
        self.current_news_list = []
        
        # Initialize UI
        self.init_ui()
        
        # Connect signals
        self.log_signal.connect(self.log_widget.append_log)
        self.progress_signal.connect(self.progress_widget.update_progress)
        self.news_loaded_signal.connect(self.on_news_loaded)
        self.generation_complete_signal.connect(self.on_generation_complete)
        
        # Initialize pipeline
        self.init_pipeline()
        
        self.logger.success("🎯 GUI Application started successfully")
    
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("🎬 TikTok Generator - Complete Vietnamese News Video Creator")
        self.setGeometry(100, 100, 1400, 900)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        
        # Create splitter
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)
        
        # Left panel (News & Controls)
        left_panel = self.create_left_panel()
        splitter.addWidget(left_panel)
        
        # Right panel (Logs & Progress)
        right_panel = self.create_right_panel()
        splitter.addWidget(right_panel)
        
        # Set splitter proportions
        splitter.setSizes([600, 800])
        
        # Status bar
        self.statusBar().showMessage("🚀 TikTok Generator Ready")
    
    def create_left_panel(self) -> QWidget:
        """Create the left control panel"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Title
        title = QLabel("🎬 TikTok Generator")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2E86AB; margin: 10px;")
        layout.addWidget(title)
        
        # Controls group
        controls_group = QGroupBox("🔧 Điều khiển")
        controls_layout = QVBoxLayout(controls_group)
        
        # Fetch news button
        self.fetch_btn = QPushButton("📰 Tải tin tức mới")
        self.fetch_btn.clicked.connect(self.fetch_news)
        self.fetch_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; padding: 8px; border-radius: 4px; } QPushButton:hover { background-color: #45a049; }")
        controls_layout.addWidget(self.fetch_btn)
        
        # Generate video button
        self.generate_btn = QPushButton("🎬 Tạo video TikTok")
        self.generate_btn.clicked.connect(self.generate_video)
        self.generate_btn.setEnabled(False)
        self.generate_btn.setStyleSheet("QPushButton { background-color: #FF5722; color: white; padding: 8px; border-radius: 4px; } QPushButton:hover { background-color: #E64A19; } QPushButton:disabled { background-color: #CCCCCC; }")
        controls_layout.addWidget(self.generate_btn)
        
        # Open output folder button
        self.open_folder_btn = QPushButton("📁 Mở thư mục kết quả")
        self.open_folder_btn.clicked.connect(self.open_output_folder)
        self.open_folder_btn.setStyleSheet("QPushButton { background-color: #2196F3; color: white; padding: 8px; border-radius: 4px; } QPushButton:hover { background-color: #1976D2; }")
        controls_layout.addWidget(self.open_folder_btn)
        
        layout.addWidget(controls_group)
        
        # News list group
        news_group = QGroupBox("📰 Danh sách tin tức")
        news_layout = QVBoxLayout(news_group)
        
        self.news_list_widget = NewsListWidget()
        news_layout.addWidget(self.news_list_widget)
        
        layout.addWidget(news_group)
        
        return panel
    
    def create_right_panel(self) -> QWidget:
        """Create the right panel with tabs"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Progress widget
        self.progress_widget = ProgressWidget()
        layout.addWidget(self.progress_widget)
        
        # Create tabs
        tab_widget = QTabWidget()
        
        # Log tab
        self.log_widget = LogWidget()
        tab_widget.addTab(self.log_widget, "📋 Logs")
        
        # Settings tab
        settings_widget = self.create_settings_widget()
        tab_widget.addTab(settings_widget, "⚙️ Cài đặt")
        
        layout.addWidget(tab_widget)
        
        return panel
    
    def create_settings_widget(self) -> QWidget:
        """Create settings widget"""
        widget = QWidget()
        layout = QFormLayout(widget)
        
        # API Keys section
        api_group = QGroupBox("🔑 API Keys")
        api_layout = QFormLayout(api_group)
        
        self.google_api_input = QLineEdit()
        self.google_api_input.setEchoMode(QLineEdit.Password)
        self.google_api_input.setText(os.getenv('GOOGLE_API_KEY', ''))
        api_layout.addRow("Google API Key:", self.google_api_input)
        
        self.serp_api_input = QLineEdit()
        self.serp_api_input.setEchoMode(QLineEdit.Password)
        self.serp_api_input.setText(os.getenv('SERP_API', ''))
        api_layout.addRow("SerpAPI Key:", self.serp_api_input)
        
        layout.addRow(api_group)
        
        # Video settings
        video_group = QGroupBox("🎬 Cài đặt Video")
        video_layout = QFormLayout(video_group)
        
        self.fps_spinbox = QSpinBox()
        self.fps_spinbox.setRange(24, 60)
        self.fps_spinbox.setValue(30)
        video_layout.addRow("FPS:", self.fps_spinbox)
        
        self.duration_spinbox = QSpinBox()
        self.duration_spinbox.setRange(30, 180)
        self.duration_spinbox.setValue(60)
        video_layout.addRow("Thời lượng tối đa (giây):", self.duration_spinbox)
        
        layout.addRow(video_group)
        
        return widget
    
    def init_pipeline(self):
        """Initialize the automation pipeline"""
        try:
            self.pipeline = AutomationPipeline()
            self.log_signal.emit("✅ Pipeline khởi tạo thành công")
        except Exception as e:
            self.log_signal.emit(f"❌ Lỗi khởi tạo pipeline: {str(e)}")
            QMessageBox.critical(self, "Lỗi", f"Không thể khởi tạo pipeline:\n{str(e)}")
    
    def fetch_news(self):
        """Fetch latest news"""
        self.log_signal.emit("🔄 Bắt đầu tải tin tức...")
        self.fetch_btn.setEnabled(False)
        self.generate_btn.setEnabled(False)
        
        def fetch_worker(progress_callback):
            if not self.pipeline:
                return OperationResult.error("Pipeline chưa được khởi tạo")
            
            return self.pipeline.news_fetcher.fetch_news(progress_callback)
        
        # Run in background thread
        worker = self.thread_manager.run_async(fetch_worker, progress_callback=self.progress_signal.emit)
        
        def on_news_fetched(result: OperationResult):
            self.fetch_btn.setEnabled(True)
            
            if result.status == Status.SUCCESS:
                self.current_news_list = result.data
                self.news_loaded_signal.emit(self.current_news_list)
                self.log_signal.emit(f"✅ Tải thành công {len(self.current_news_list)} tin tức")
            else:
                self.log_signal.emit(f"❌ Lỗi tải tin tức: {result.error}")
                QMessageBox.warning(self, "Lỗi", f"Không thể tải tin tức:\n{result.error}")
        
        def on_error(error_msg):
            self.fetch_btn.setEnabled(True)
            self.log_signal.emit(f"❌ Lỗi: {error_msg}")
            QMessageBox.critical(self, "Lỗi", f"Có lỗi xảy ra:\n{error_msg}")
        
        worker.signals.result.connect(on_news_fetched)
        worker.signals.error.connect(on_error)
    
    def on_news_loaded(self, news_list: List[NewsItem]):
        """Handle news loaded"""
        self.news_list_widget.clear()
        
        for news in news_list:
            self.news_list_widget.add_news_item(news)
        
        if news_list:
            self.generate_btn.setEnabled(True)
            self.news_list_widget.setCurrentRow(0)
    
    def generate_video(self):
        """Generate TikTok video"""
        selected_news = self.news_list_widget.get_selected_news()
        if not selected_news:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn một tin tức để tạo video")
            return
        
        if not self.pipeline:
            QMessageBox.critical(self, "Lỗi", "Pipeline chưa được khởi tạo")
            return
        
        self.log_signal.emit(f"🎬 Bắt đầu tạo video cho: {selected_news.title}")
        
        # Prepare output directory with safe Vietnamese name
        safe_title = vietnamese_to_safe_name(selected_news.title, max_length=80)
        
        output_dir = os.path.join("output", safe_title)
        os.makedirs(output_dir, exist_ok=True)
        
        # Disable buttons
        self.generate_btn.setEnabled(False)
        self.fetch_btn.setEnabled(False)
        
        def generate_worker(progress_callback):
            return self.pipeline.run_complete_pipeline(
                selected_news, output_dir, progress_callback
            )
        
        # Run in background thread
        worker = self.thread_manager.run_async(
            generate_worker, 
            progress_callback=self.progress_signal.emit
        )
        
        def on_generation_finished(result: OperationResult):
            self.generate_btn.setEnabled(True)
            self.fetch_btn.setEnabled(True)
            self.generation_complete_signal.emit(result)
        
        def on_error(error_msg):
            self.generate_btn.setEnabled(True)
            self.fetch_btn.setEnabled(True)
            self.log_signal.emit(f"❌ Lỗi tạo video: {error_msg}")
            QMessageBox.critical(self, "Lỗi", f"Không thể tạo video:\n{error_msg}")
        
        worker.signals.result.connect(on_generation_finished)
        worker.signals.error.connect(on_error)
    
    def on_generation_complete(self, result: OperationResult):
        """Handle video generation completion"""
        if result.status == Status.SUCCESS:
            news_item = result.data
            self.log_signal.emit(f"🎉 {result.message}")
            
            # Show success dialog
            msg = QMessageBox(self)
            msg.setWindowTitle("Thành công!")
            msg.setText("🎉 Video đã được tạo thành công!")
            msg.setDetailedText(f"📁 Video path: {news_item.video_path}")
            msg.setStandardButtons(QMessageBox.Ok)
            msg.exec_()
            
            # Reset progress
            self.progress_signal.emit(0, "Hoàn thành!")
        else:
            self.log_signal.emit(f"❌ Lỗi: {result.error}")
            QMessageBox.critical(self, "Lỗi", f"Tạo video thất bại:\n{result.error}")
    
    def open_output_folder(self):
        """Open output folder"""
        output_path = os.path.abspath("output")
        if os.path.exists(output_path):
            if sys.platform == "win32":
                os.startfile(output_path)
            elif sys.platform == "darwin":
                os.system(f"open '{output_path}'")
            else:
                os.system(f"xdg-open '{output_path}'")
        else:
            QMessageBox.information(self, "Thông báo", "Thư mục output chưa tồn tại")
    
    def closeEvent(self, event):
        """Handle application close"""
        self.logger.info("🔄 Đang đóng ứng dụng...")
        
        # Stop all workers
        self.thread_manager.stop_all()
        
        # Clean up
        gc.collect()
        
        self.logger.success("👋 Ứng dụng đã đóng")
        event.accept()


def main():
    """Main application entry point"""
    
    # Create QApplication
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName("TikTok Generator")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("TruongSinhAI")
    
    # Set application style
    app.setStyle('Fusion')
    
    # Create and show main window
    try:
        main_window = TikTokGeneratorGUI()
        main_window.show()
        
        # Start event loop
        return app.exec_()
        
    except Exception as e:
        print(f"❌ Application startup error: {e}")
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
