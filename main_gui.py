#!/usr/bin/env python3
"""
TikTok Generator - Complete Vietnamese News Video Creator
Author: TruongSinhAI
Date: 2025-01-17
"""

import sys
import os

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from gui.complete_application import main

if __name__ == '__main__':
    print("🚀 TikTok Generator - Complete Pipeline")
    print("=" * 60)
    print("🎯 FEATURES:")
    print("  ✅ RSS News Fetching (Tiền Phong)")
    print("  ✅ AI Content Processing (Gemini)")
    print("  ✅ Vietnamese Text-to-Speech (Edge TTS)")
    print("  ✅ Image Search & Download (SerpAPI)")
    print("  ✅ Video Generation with Ken Burns Effects")
    print("  ✅ Complete Automation Pipeline")
    print("  ✅ Memory-Safe Architecture")
    print("=" * 60)
    print("🔧 REQUIREMENTS:")
    print("  • Google Gemini API Key")
    print("  • SerpAPI Key")
    print("  • FFmpeg installed")
    print("  • Internet connection")
    print("=" * 60)

    exit_code = main()

    if exit_code == 0:
        print("✅ Application closed successfully")
    else:
        print(f"❌ Application exited with error code: {exit_code}")

    sys.exit(exit_code)