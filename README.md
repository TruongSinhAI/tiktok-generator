# 🎬 TikTok Generator - Vietnamese News Video Creator

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active-brightgreen.svg)]()
[![AI](https://img.shields.io/badge/AI-Gemini-orange.svg)](https://ai.google.dev/)

*Automated pipeline from Vietnamese RSS news to engaging TikTok videos using AI*

[Features](#-features) •
[Installation](#-installation) •
[Usage](#-usage) •
[Demo](#-demo) •
[Contributing](#-contributing)

</div>

---

## 🌟 Overview

**TikTok Generator** is a comprehensive automation pipeline that transforms Vietnamese news articles from RSS feeds into engaging TikTok-style videos. Using cutting-edge AI technology, it creates professional-quality content with Vietnamese text-to-speech, dynamic visuals, and Ken Burns effects.

### 🎯 What it does:
1. **📰 Fetches** latest news from Tiền Phong RSS
2. **🤖 Processes** content using Google Gemini AI
3. **🗣️ Generates** natural Vietnamese narration
4. **🖼️ Downloads** relevant images automatically
5. **🎥 Creates** professional video content
6. **✨ Applies** cinematic effects and transitions

---

## 🚀 Features

### 🔥 Core Features
- **🤖 AI-Powered Content Processing** - Gemini AI for intelligent content summarization
- **🗣️ Vietnamese Text-to-Speech** - Natural-sounding narration using Edge TTS
- **📸 Smart Image Search** - Automatic relevant image discovery via SerpAPI
- **🎬 Professional Video Creation** - Ken Burns effects, transitions, and overlays
- **🔄 Complete Automation** - End-to-end pipeline with minimal user intervention
- **💾 Memory-Safe Architecture** - Optimized for handling large media files

### 🎨 Video Features
- **Dynamic Ken Burns Effects** - Smooth pan and zoom animations
- **Professional Transitions** - Seamless cuts between scenes
- **Custom Branding** - Logo overlay and background integration
- **Responsive Design** - Optimized for TikTok/vertical format
- **High Quality Output** - 1080p video generation

### 🛡️ Enterprise Features
- **Robust Error Handling** - Comprehensive logging and error recovery
- **Configurable Settings** - Easy customization via config files
- **Scalable Architecture** - Modular design for easy extension
- **Security First** - API keys and sensitive data protection

---

## 📋 Requirements

### 🔧 System Requirements
- **Python 3.10+**
- **FFmpeg** (for video processing)
- **Internet connection** (for API calls and downloads)
- **4GB+ RAM** (recommended for video processing)

### 🔑 API Keys Required
- **Google Gemini API Key** - For AI content processing
- **SerpAPI Key** - For image search and download

---

## 🛠️ Installation

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/TruongSinhAI/tiktok-generator.git
cd tiktok-generator
```

### 2️⃣ Install Dependencies
```bash
# Using uv (recommended)
pip install uv
uv pip install -r pyproject.toml

# Or using pip
pip install -r requirements.txt
```

### 3️⃣ Install FFmpeg
**Windows:**
```bash
# Using chocolatey
choco install ffmpeg

# Or download from https://ffmpeg.org/download.html
```

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt update
sudo apt install ffmpeg
```

### 4️⃣ Configure Environment
Create a `.env` file in the project root:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
SERP_API=your_serpapi_key_here
```

### 5️⃣ Verify Installation
```bash
python main_gui.py
```

---

## 🎮 Usage

### 🖥️ GUI Application
```bash
python main_gui.py
```

### 📝 Configuration
Edit `config.py` to customize:
- **Video settings** (resolution, duration, effects)
- **AI parameters** (model settings, prompts)
- **Output preferences** (format, quality, naming)

### 🎬 Video Creation Process

1. **📰 News Selection**
   - Automatic RSS feed fetching
   - AI-powered content filtering
   - Manual article selection option

2. **🤖 Content Processing**
   - Gemini AI summarization
   - Key point extraction
   - Script optimization for TTS

3. **🎨 Visual Generation**
   - Relevant image search
   - Background image processing
   - Logo and branding overlay

4. **🗣️ Audio Creation**
   - Vietnamese TTS generation
   - Audio optimization and normalization
   - Sync with visual content

5. **🎥 Video Assembly**
   - Ken Burns effects application
   - Transition and timing optimization
   - Final rendering and export

---

## 📁 Project Structure

```
tiktok_generator/
├── 📱 main_gui.py              # Main application entry point
├── ⚙️ config.py               # Configuration settings
├── 🎵 audio/                  # Audio processing modules
│   └── tts_generator.py       # Text-to-speech generation
├── 🧠 gemini/                 # AI processing modules
│   └── gemini_processor.py    # Gemini AI integration
├── 🖼️ images/                 # Image processing modules
│   └── image_downloader.py    # Automated image search/download
├── 🎬 video/                  # Video creation modules
│   └── video_creator.py       # Main video assembly
├── 📰 news/                   # News processing modules
│   └── get_news_memory_safe.py # RSS feed processing
├── 🖥️ gui/                    # User interface
│   └── complete_application.py # Main GUI application
├── 🔧 core/                   # Core utilities
│   ├── logger.py              # Logging system
│   ├── utils.py               # Helper functions
│   └── safe_workers.py        # Memory-safe processing
└── 📊 output/                 # Generated videos (gitignored)
```

---

## 🎥 Demo

### Sample Output
![Demo Video](demo/sample_video.gif)

### Before & After
| Original Article | Generated Video |
|------------------|-----------------|
| 📰 Text article | 🎬 Professional video |
| 📝 Vietnamese text | 🗣️ Natural narration |
| 🏷️ Basic formatting | ✨ Cinematic effects |

---

## 🔧 Advanced Configuration

### 🎨 Customizing Video Style
```python
# config.py
VIDEO_CONFIG = {
    "resolution": (1080, 1920),  # TikTok format
    "fps": 30,
    "duration": 60,  # seconds
    "ken_burns_intensity": 0.1,
    "transition_duration": 0.5
}
```

### 🤖 AI Model Settings
```python
# config.py
GEMINI_CONFIG = {
    "model": "gemini-pro",
    "temperature": 0.7,
    "max_tokens": 1000,
    "safety_settings": "block_few"
}
```

### 🗣️ TTS Customization
```python
# config.py
TTS_CONFIG = {
    "voice": "vi-VN-HoaiMyNeural",
    "rate": "+0%",
    "pitch": "+0Hz",
    "volume": "+0%"
}
```

---

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### 🐛 Bug Reports
- Use the [issue tracker](https://github.com/TruongSinhAI/tiktok-generator/issues)
- Include detailed reproduction steps
- Provide system information and logs

### 💡 Feature Requests
- Check existing issues first
- Describe the use case clearly
- Provide mockups if applicable

### 🔧 Development Setup
```bash
# Fork and clone the repository
git clone https://github.com/yourusername/tiktok-generator.git

# Create a development branch
git checkout -b feature/your-feature-name

# Install development dependencies
pip install -e ".[dev]"

# Run tests
python -m pytest

# Submit a pull request
```

---

## 📊 Performance & Benchmarks

### 🚀 Speed Metrics
- **Article Processing**: ~5-10 seconds
- **Image Download**: ~10-15 seconds
- **TTS Generation**: ~5-8 seconds
- **Video Rendering**: ~30-60 seconds
- **Total Pipeline**: ~1-2 minutes per video

### 💾 Resource Usage
- **Memory**: 2-4GB during video processing
- **Storage**: ~50-100MB per generated video
- **CPU**: Moderate usage with FFmpeg acceleration

---

## 🛡️ Security & Privacy

### 🔐 Data Protection
- **API keys** stored securely in `.env`
- **No personal data** collected or stored
- **Temporary files** automatically cleaned
- **HTTPS** for all external API calls

### 🚫 Content Guidelines
- Respects news source copyrights
- Implements content filtering
- Follows platform guidelines
- Includes proper attribution

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Google Gemini** - AI content processing
- **Microsoft Edge TTS** - Vietnamese text-to-speech
- **SerpAPI** - Image search capabilities
- **MoviePy** - Video processing framework
- **Tiền Phong** - News content source

---

## 📞 Support

### 💬 Get Help
- **📧 Email**: [your-email@example.com](mailto:your-email@example.com)
- **💬 Discord**: [Join our community](https://discord.gg/your-invite)
- **🐛 Issues**: [GitHub Issues](https://github.com/TruongSinhAI/tiktok-generator/issues)
- **📖 Wiki**: [Documentation](https://github.com/TruongSinhAI/tiktok-generator/wiki)

### 🔄 Stay Updated
- **⭐ Star** this repository
- **👀 Watch** for updates
- **🍴 Fork** to contribute
- **📢 Follow** [@TruongSinhAI](https://github.com/TruongSinhAI)

---

<div align="center">

### 🌟 If this project helped you, please give it a ⭐!

**Made with ❤️ by [TruongSinhAI](https://github.com/TruongSinhAI)**

[⬆️ Back to Top](#-tiktok-generator---vietnamese-news-video-creator)

</div>