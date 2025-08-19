## FACEBOOK MESSENGER INSTAGRAM WHATSAPP WEB CRAWLER:

# 1. Facebook - Messenger - Instagram Crawler:

Bước 1: Truy cập vào [developer](https://developers.facebook.com/). Xin cấp quyền access vào trang facebook/messenger cần quản lý.
Bước 2: Tạo 1 app quản lý các trang đó.
Bước 3: Vào nền tảng cần quản lý, đăng kí access token. 
![alt text](image.png)
Bước 4: Chọn thêm đăng kí và chọn các chức năng cần thiết. (thường là chọn hết)
![alt text](image-1.png)
Bước 5 (optional): Có thể tìm hiểu qua về các API của Facebook cũng như Messenger trong Graph API

Bước 6: Clone repository về máy:
```
git clone https://github.com/SongTran712/CrawlerEverything.git
cd CrawlerEverything
pip install -r requirements.txt
```
Bước 7: Chaỵ các cell trong crawl_fb/crawl.ipynb (FB Post), crawl_fb_cmt/crawl.ipynb (FB Comment), crawl_ins/crawl.ipynb (Instagram Post)

# 2. Webapp - Whatsapp Crawler:
Bước 1: Tải chrome driver để crawl web về : https://developer.chrome.com/docs/chromedriver/downloads?hl=vi
Bước 2:
```
cd crawl_web
python main.py
```

# 3. Chuyển sang CSV:

Trong các Cell, dữ liệu sẽ store trong SQLite DB. Để chuyển sang CSV có thể dùng csv_convert.ipynb và thay tên file cần chuyển vào

# 4. Demo:

https://drive.google.com/drive/u/0/folders/1C9h991wE2nnJxl7ANxXIRsymOw5-5wzE
