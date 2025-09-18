from datetime import datetime

class News:
    def __init__(self, title, pubDate, link, thumbnail, description, content):
        self.title = title
        self.link = link
        self.thumbnail = thumbnail
        self.description = description
        self.content = content

        dt = datetime.strptime(pubDate, "%Y-%m-%d %H:%M:%S")
        date_str = dt.strftime("%d.%m.%Y")
        self.pubDate = date_str

    # def get_detail(self):

    def __repr__(self):
        return f"News(title={self.title}, date={self.pubDate})"