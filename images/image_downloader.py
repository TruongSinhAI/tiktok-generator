import os
import requests
import time
from typing import List, Optional, Callable
from pathlib import Path
from core.result_types import OperationResult
from PIL import Image
import gc


class ImageDownloader:
    def __init__(self, api_key: str):
        if not api_key:
            raise ValueError("SerpAPI key is required")

        self.api_key = api_key
        self.endpoint = "https://serpapi.com/search.json"

        # Create persistent session
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def search_and_download(self, query: str, output_dir: str, max_images: int = 12,
                            progress_callback: Optional[Callable] = None) -> OperationResult:
        try:
            if progress_callback:
                progress_callback(5.0, "Bắt đầu tìm kiếm hình ảnh...")

            # Create output directory
            Path(output_dir).mkdir(parents=True, exist_ok=True)

            # Search for images
            search_results = self._search_images(query, max_images, progress_callback)
            if not search_results:
                return OperationResult.error("Không tìm thấy hình ảnh nào")

            if progress_callback:
                progress_callback(30.0, f"Tìm thấy {len(search_results)} hình ảnh, đang tải xuống...")

            # Download images
            downloaded_paths = []
            total_images = len(search_results)

            for i, image_data in enumerate(search_results):
                try:
                    # Get image URL
                    img_url = image_data.get("original") or image_data.get("thumbnail")
                    if not img_url:
                        continue

                    # Download image
                    filename = f"image_{i + 1:02d}.jpg"
                    filepath = os.path.join(output_dir, filename)

                    if self._download_single_image(img_url, filepath):
                        downloaded_paths.append(filepath)

                    # Update progress
                    progress = 30.0 + (i / total_images) * 60.0
                    if progress_callback:
                        progress_callback(progress, f"Đã tải {len(downloaded_paths)}/{total_images} hình ảnh")

                    # Small delay to be respectful
                    time.sleep(0.2)

                except Exception as e:
                    print(f"Error downloading image {i + 1}: {e}")
                    continue

            if not downloaded_paths:
                return OperationResult.error("Không thể tải xuống hình ảnh nào")

            if progress_callback:
                progress_callback(100.0, f"Tải xuống hoàn thành: {len(downloaded_paths)} hình ảnh")

            return OperationResult.success(
                downloaded_paths,
                f"Đã tải xuống {len(downloaded_paths)} hình ảnh thành công"
            )

        except Exception as e:
            return OperationResult.error(f"Lỗi tìm kiếm hình ảnh: {str(e)}")
        finally:
            gc.collect()

    def _search_images(self, query: str, max_images: int, progress_callback: Optional[Callable]) -> List:
        try:
            if progress_callback:
                progress_callback(10.0, "Đang tìm kiếm trên Google Images...")

            params = {
                "engine": "google_images",
                "q": f"{query} -site:pinterest.com -site:shutterstock.com",  # Exclude some sites
                "api_key": self.api_key,
                "num": min(max_images * 2, 30),  # Get more than needed for filtering
                "hl": "vi",
                "gl": "vn",
                "safe": "active",
                "ijn": "0",
                "imgsz": "l"  # Large images
            }

            response = self.session.get(self.endpoint, params=params, timeout=30)

            if response.status_code != 200:
                raise Exception(f"Search API error: HTTP {response.status_code}")

            data = response.json()
            images = data.get("images_results", [])

            if not images:
                raise Exception("No images found in search results")

            # Filter and limit results
            filtered_images = []
            for img in images:
                if len(filtered_images) >= max_images:
                    break

                # Basic filtering
                if self._is_valid_image_data(img):
                    filtered_images.append(img)

            return filtered_images

        except Exception as e:
            print(f"Search error: {e}")
            return []

    def _is_valid_image_data(self, img_data: dict) -> bool:
        """Filter out unwanted images"""
        try:
            # Check if has URL
            img_url = img_data.get("original") or img_data.get("thumbnail")
            if not img_url:
                return False

            # Check image title for unwanted content
            title = img_data.get("title", "").lower()
            unwanted_keywords = ["logo", "icon", "banner", "advertisement", "ad"]

            for keyword in unwanted_keywords:
                if keyword in title:
                    return False

            return True

        except:
            return False

    def _download_single_image(self, url: str, filepath: str) -> bool:
        try:
            # Download with timeout
            response = self.session.get(
                url,
                timeout=15,
                stream=True,
                headers={'Referer': 'https://www.google.com/'}
            )

            if response.status_code != 200:
                return False

            # Save image
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            response.close()

            # Validate image
            if self._validate_downloaded_image(filepath):
                return True
            else:
                # Remove invalid image
                try:
                    os.remove(filepath)
                except:
                    pass
                return False

        except Exception as e:
            print(f"Download error: {e}")
            return False

    def _validate_downloaded_image(self, filepath: str) -> bool:
        try:
            # Check file size
            if os.path.getsize(filepath) < 5000:  # Less than 5KB
                return False

            # Try to open with PIL
            with Image.open(filepath) as img:
                # Check image dimensions
                width, height = img.size
                if width < 200 or height < 200:
                    return False

                # Check if image is valid
                img.verify()

            return True

        except Exception:
            return False

    def __del__(self):
        try:
            if hasattr(self, 'session'):
                self.session.close()
        except:
            pass