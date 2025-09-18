import requests
import gc
import weakref
from typing import List, Callable, Optional
from trafilatura import extract
from core.result_types import OperationResult, Status, NewsItem


class GetNewsMemorySafe:
    def __init__(self):
        self.RSS_URL = "https://tienphong.vn/rss/xa-hoi-2.rss"
        self.API_URL = "https://api.rss2json.com/v1/api.json"
        self._session = None
        self._create_session()

    def _create_session(self):
        if self._session:
            try:
                self._session.close()
            except:
                pass

        self._session = requests.Session()
        self._session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })

        # Set connection limits
        adapter = requests.adapters.HTTPAdapter(
            pool_connections=1,
            pool_maxsize=1,
            max_retries=2
        )
        self._session.mount('http://', adapter)
        self._session.mount('https://', adapter)

    def fetch_news(self, progress_callback: Optional[Callable] = None) -> OperationResult:
        try:
            if progress_callback:
                progress_callback(10.0, "Connecting to RSS feed...")

            # Prepare request parameters
            params = {"rss_url": self.RSS_URL}

            # Make request with timeout
            response = self._session.get(
                self.API_URL,
                params=params,
                timeout=(15, 30),
                stream=False
            )

            if progress_callback:
                progress_callback(30.0, "Parsing RSS data...")

            # Check response status
            if response.status_code != 200:
                return OperationResult.error(f"HTTP Error {response.status_code}: {response.reason}")

            # Parse JSON safely
            try:
                data = response.json()
            except Exception as e:
                return OperationResult.error(f"Invalid JSON response: {str(e)}")
            finally:
                response.close()

            # Extract items
            items = data.get("items", [])
            if not items:
                return OperationResult.error("No news items found in RSS feed")

            if progress_callback:
                progress_callback(50.0, "Processing news items...")

            # Process items with memory management
            news_list = []
            total_items = min(len(items), 20)  # Limit to 20 items for memory safety

            for i, item in enumerate(items[:total_items]):
                try:
                    # Validate and clean data
                    title = str(item.get('title', '')).strip()[:200]  # Limit title length
                    link = str(item.get('link', '')).strip()
                    pub_date = str(item.get('pubDate', '')).strip()

                    if not title or not link:
                        continue

                    # Create news item with limited data
                    news_item = NewsItem(
                        title=title,
                        link=link,
                        pub_date=pub_date,
                        thumbnail=str(item.get('thumbnail', '')).strip()[:500],
                        description=str(item.get('description', '')).strip()[:1000],
                        content=str(item.get('content', '')).strip()[:2000]
                    )

                    news_list.append(news_item)

                    if progress_callback:
                        progress = 50.0 + (i / total_items) * 40.0
                        progress_callback(progress, f"Processed {i + 1}/{total_items} items")

                    # Memory cleanup every 5 items
                    if i % 5 == 0:
                        gc.collect()

                except Exception as e:
                    print(f"Error processing item {i}: {e}")
                    continue

            if progress_callback:
                progress_callback(100.0, f"Successfully fetched {len(news_list)} news items")

            # Final cleanup
            del items, data
            gc.collect()

            return OperationResult.success(news_list, f"Fetched {len(news_list)} news items")

        except requests.exceptions.Timeout:
            return OperationResult.error("Request timeout - please check your internet connection")
        except requests.exceptions.ConnectionError:
            return OperationResult.error("Connection error - please check your internet connection")
        except Exception as e:
            return OperationResult.error(f"Failed to fetch news: {str(e)}")
        finally:
            gc.collect()

    def get_detail(self, link: str, progress_callback: Optional[Callable] = None) -> OperationResult:
        try:
            if progress_callback:
                progress_callback(20.0, "Fetching article content...")

            # Make request
            response = self._session.get(link, timeout=(15, 30), stream=False)

            if response.status_code != 200:
                return OperationResult.error(f"Failed to fetch article: HTTP {response.status_code}")

            if progress_callback:
                progress_callback(60.0, "Extracting main content...")

            # Extract content
            html_content = response.text
            response.close()

            # Use trafilatura safely
            main_text = self._extract_main_text_safe(html_content)

            if not main_text or len(main_text.strip()) < 50:
                return OperationResult.error("Could not extract meaningful content from article")

            if progress_callback:
                progress_callback(100.0, "Content extracted successfully")

            # Cleanup
            del html_content
            gc.collect()

            return OperationResult.success(main_text, "Content extracted successfully")

        except Exception as e:
            return OperationResult.error(f"Failed to get article detail: {str(e)}")
        finally:
            gc.collect()

    def _extract_main_text_safe(self, html: str) -> str:
        try:
            text = extract(
                html,
                include_comments=False,
                include_images=False,
                include_tables=False,
                include_links=False,
                favor_precision=True,
                favor_recall=False,
                output_format="txt"
            )
            return (text or "").strip()[:5000]  # Limit text length
        except Exception as e:
            print(f"Text extraction error: {e}")
            return ""

    def __del__(self):
        try:
            if self._session:
                self._session.close()
        except:
            pass