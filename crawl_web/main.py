from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import re
from selenium.webdriver import ActionChains
import unidecode
import pandas as pd
import os

def is_not_rating(text):
    return not re.fullmatch(r"\d+(\.\d+)?", text.strip())

csv_path = "products.csv"

product_info = {
    "Link sản phẩm": "",
    "Hình": "",
    "Tên": "",
    "Giá gốc": "",
    "Giá km": "",
    "Độ giảm giá": "",
    "Đánh giá": "",
    "Đã bán": "",
    "Nhóm sản phẩm": "",
    "Thông số kỹ thuật": "",
    "Mô tả sản phẩm": "",
    "HDSD URL": "",
    "HDSD TEXT": "",
    "Chính sách bảo hành": ""
}

service = Service(executable_path="chromedriver.exe")
driver = webdriver.Chrome(service=service)
wait = WebDriverWait(driver, 10)

instructs = []
instruct_urls = []

# Load instruction articles
# driver.get("https://www.vifiba.vn/blog/huong-dan-su-dung?blog_page=1%0A71d1e410-574e-4ef1-b16f-2284347a3317")
# items = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.items-start > div:nth-child(2) > a:nth-child(2)")))

# for item in items:
#     try:
#         href = item.get_attribute('href')
#         data = item.text
#         if href and data:
#             instructs.append(data)
#             instruct_urls.append(href)
#             print("Found instruction link:", href)
#     except Exception as e:
#         print("Error retrieving href:", e)

def extract_keywords(title):
    title = unidecode.unidecode(title).lower()
    words = title.split()
    stopwords = ['huong', 'dan', 'su', 'dung']
    return set([word for word in words if word not in stopwords])

title_keywords_map = {title: extract_keywords(title) for title in instructs}
title_url_map = dict(zip(instructs, instruct_urls))

def match_product_title(product: str) -> str:
    normalized_product = unidecode.unidecode(product).lower()
    for title, keywords in title_keywords_map.items():
        if all(keyword in normalized_product for keyword in keywords):
            return title_url_map.get(title, "URL not found")
    return "No matching title"

# Visit product page
driver.get("https://www.vifiba.vn/categories/tat-ca-san-pham")
buttons = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "button.no-underline")))

for i in range(len(buttons)):
    try:
        btn = buttons[i]
        text = btn.text.strip()
        if text in ["Sản phẩm", "Message:", ""]:
            print("Skipping button with text:", text)
            continue

        print("Clicking button with text:", text)
        driver.execute_script("arguments[0].scrollIntoView(true);", btn)
        driver.execute_script("arguments[0].click();", btn)
        
        time.sleep(3)
        ant_cards = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.ant-card")))
        
        stars, hrefs, solds = [], [], []

        for i, card in enumerate(ant_cards, start=1):
            try:
                star = card.find_element(By.CSS_SELECTOR, "div:nth-child(2) > div:nth-child(3) > span:nth-child(1) > span:nth-child(2)").text
                href = card.find_element(By.CSS_SELECTOR, "div:nth-child(2) > a:nth-child(1)").get_attribute('href')
                sold = card.find_element(By.CSS_SELECTOR, "div:nth-child(2) > div:nth-child(3) > span:nth-child(2)").text
                stars.append(star)
                hrefs.append(href)
                solds.append(sold)
            except Exception as e:
                print(f"Card {i}: Error - {e}")
        print(stars)
        print(hrefs)
        for i, href in enumerate(hrefs):
            if href is None or is_not_rating(stars[i]):
                print(f"{href} pass")
                print(is_not_rating(stars[i]))
                continue

            max_retries = 3
            attempt = 0
            success = False

            while attempt < max_retries and not success:
                try:
                    print(f"Trying to access {href}, attempt {attempt + 1}")
                    original_tab = driver.current_window_handle
                    driver.execute_script(f"window.open('{href}', '_blank');")
                    # time.sleep(2)
                    new_tab = [tab for tab in driver.window_handles if tab != original_tab][0]
                    driver.switch_to.window(new_tab)

                    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "h1.font-medium")))
                    image_src = driver.find_element(By.CSS_SELECTOR, "div.swiper:nth-child(3) a img").get_attribute('src')
                    name = driver.find_element(By.CSS_SELECTOR, "h1.font-medium").text
                    original_price = driver.find_element(By.CSS_SELECTOR, "p.\\32xl\\:text-\\[20px\\]").text
                    discounted_price = driver.find_element(By.CSS_SELECTOR, "p.text-\\[24px\\]").text
                    relative = driver.find_element(By.CSS_SELECTOR, "span.bg-\\[var\\(--secondary-color\\)\\]").text
                    ul_element = driver.find_element(By.CSS_SELECTOR, ".mt-10 > div:nth-child(2) > ul")
                    li_elements = ul_element.find_elements(By.TAG_NAME, "li")

                    lines = []
                    for li in li_elements:
                        spans = li.find_elements(By.TAG_NAME, "span")
                        if len(spans) >= 2:
                            lines.append(f"{spans[0].text.strip()}: {spans[1].text.strip()}")

                    tech_spec = "\n".join(lines)
                    mota = driver.find_element(By.CSS_SELECTOR, "div.py-\\[15px\\]:nth-child(2)").text

                    hdsd_url = match_product_title(name)
                    hdsd_text = ""
                    if hdsd_url != "No matching title":
                        driver.get(hdsd_url)
                        time.sleep(3)
                        
                        content = wait.until(EC.presence_of_element_located((By.XPATH, '//div[contains(@class, "custom-content")]')))
                       
                        hdsd_text = content.text
                        driver.back()
                        time.sleep(3)

                    product_info.update({
                        "Link sản phẩm": href,
                        "Hình": image_src,
                        "Tên": name,
                        "Giá gốc": original_price,
                        "Giá km": discounted_price,
                        "Độ giảm giá": relative,
                        "Đánh giá": stars[i],
                        "Đã bán": solds[i],
                        "Nhóm sản phẩm": text,
                        "Thông số kỹ thuật": tech_spec,
                        "Mô tả sản phẩm": mota,
                        "HDSD URL": hdsd_url,
                        "HDSD TEXT": hdsd_text,
                        "Chính sách bảo hành": """
Phạm vị bảo hành:


Sản phẩm được bảo hành khi đáp ứng đủ điều kiện dưới đây:
1. Sản phẩm còn trong thời gian bảo hành theo các quy định về thời hạn bảo hành.
2. Sản phẩm không thuộc nhóm ngoài phạm vi bảo hành theo quy định.
3. Sản phẩm gặp trục trặc kỹ thuật do lỗi của nhà sản xuất.
4. Khách hàng cần phải điền đầy đủ thông tin yêu cầu bắt buộc trên hệ thống bảo hành trực tuyến của VIFIBA.
Thời hạn bảo hành:


Tất cả sản phẩm VIFIBA sẽ được bảo hành theo quy định sau:

– Thời hạn bảo hành được xác nhận dựa vào thông tin kích hoạt bảo hành trực tuyến.

– Trong trường hợp sản phẩm không được kích hoạt bảo hành trực tuyến sau 30 ngày kể từ ngày nhận hàng, VIFIBA sẽ tự động kích hoạt chế độ bảo hành kể từ ngày mua hàng.

– Thời hạn bảo hành sản phẩm được tính như sau:

Thời hạn bảo hành = Ngày nhận hàng + 25 tháng

Hướng dẫn kích hoạt bảo hành điện tử
Thời gian sửa chữa bảo hành

– Thời hạn sửa chữa tối đa 1 tuần (trung bình 2 đến 3 ngày) được tính kể từ ngày TTBH nhận được sản phẩm bảo hành của khách hàng
Trường hợp ngoài phạm vi bảo hành


– Những trường hợp sau đây không thuộc phạm vi bảo hành:
+ Sản phẩm hết hạn bảo hành.
+ Các linh kiện đi kèm hư hỏng do hao mòn, rách/nứt/bể
+ Hư hỏng không do lỗi sản xuất hoặc không do các linh kiện cấu thành sản phẩm tự hư hỏng.
+ Sản phẩm bị thay đổi hoặc sửa chữa không thuộc trung tâm bảo hành của VIFIBA.
+ Sản phẩm đã được sử dụng với mục đích thương mại hay mục đích khác không phải tiêu dùng thông thường.
+ Sản phẩm bị hư hỏng do hao mòn thông thường, không được vệ sinh đúng cách, những linh kiện tiêu hao (bao gồm phần bên ngoài, bên trong), không được bảo dưỡng và thực hiện dich vụ đúng cách, bị côn trùng, sâu bọ xâm nhập, sử dụng sai mục đích thiết kế, sử dụng pin lỗi hay pin đã rò rỉ, sai điện áp.
+ Hư hỏng do thiên tai, tai nạn hoặc lắp đặt, sử dụng sai hướng dẫn của nhà sản xuất (Ví dụ: Có vết sét đánh, đánh lửa điện hoặc chất lỏng vào bên trong sản phẩm, sản phẩm bị nứt vỡ , hư hỏng do ngoại lực tác động).
+ Vận chuyển hoặc bảo dưỡng sản phẩm sai hướng dẫn, sử dụng sản phẩm trong môi trường bẩn, ẩm ướt, nhiệt độ cao, có vết mốc, rỉ sét, ăn mòn, oxy hóa…).
+ Hư hỏng sản phẩm phát sinh do việc dùng kết hợp với các phụ kiện, sản phẩm, thiết bị phụ thuộc, thiết bị ngoại vi khác không chính hãng.
+ Gắn thêm hoặc tháo bớt phụ kiện, linh kiện hay thiết bị khác trên sản phẩm.                        
                        """
                    })

                    if os.path.exists(csv_path):
                        df = pd.read_csv(csv_path, encoding="utf-8-sig")
                        for col in product_info:
                            if col not in df.columns:
                                df[col] = pd.NA
                        df = pd.concat([df, pd.DataFrame([product_info])], ignore_index=True)
                    else:
                        df = pd.DataFrame([product_info])

                    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
                    success = True
                    # time.sleep(2)
                    driver.close()
                    driver.switch_to.window(original_tab)

                except Exception as e:
                    print(f"Error accessing {href} on attempt {attempt + 1}: {e}")
                    attempt += 1
                    if attempt < max_retries:
                        print("Retrying...")
                        time.sleep(1)
                    else:
                        print(f"Failed to access {href} after {max_retries} attempts.")

    except Exception as e:
        print(f"Error clicking button: {e}")

# Graceful exit
time.sleep(5)
driver.quit()
