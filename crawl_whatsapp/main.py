import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains

import datetime
import re

# Mapping from Vietnamese weekday to weekday number
vietnamese_weekdays = {
    "thứ hai": 0,
    "thứ ba": 1,
    "thứ tư": 2,
    "thứ năm": 3,
    "thứ sáu": 4,
    "thứ bảy": 5,
    "chủ nhật": 6
}


def resolve_vietnamese_day_label(label: str) -> str:
    today = datetime.date.today()
    label = label.lower().strip()

    # If it's already in date format like '30/6/2025', return as-is
    if re.match(r"^\d{1,2}/\d{1,2}/\d{4}$", label):
        return label

    if label == "hôm nay":
        return today.strftime("%d/%m/%Y")
    elif label == "hôm qua":
        yesterday = today - datetime.timedelta(days=1)
        return yesterday.strftime("%d/%m/%Y")

    # Match weekdays
    for vn_day, weekday_number in vietnamese_weekdays.items():
        if vn_day in label:
            today_weekday = today.weekday()  # Monday = 0
            days_ago = (today_weekday - weekday_number) % 7
            if days_ago == 0:
                days_ago = 7  # assume previous occurrence
            target_date = today - datetime.timedelta(days=days_ago)
            return target_date.strftime("%d/%m/%Y")

    return "unknown"

# Setup
user_data_dir = os.path.abspath("chrome_user_data")
os.makedirs(user_data_dir, exist_ok=True)

options = Options()
options.add_argument(f"--user-data-dir={user_data_dir}")
options.add_argument("--profile-directory=Default")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--remote-debugging-port=9222")

driver = webdriver.Chrome(options=options)
driver.get("https://web.whatsapp.com/")

# Wait for WhatsApp to load
try:
    WebDriverWait(driver, 300).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div[role='grid']"))
    )
    print("✅ Login successful.")
except:
    print("❌ Login timeout.")
    driver.quit()

# Handle "Tiếp tục" button if present
try:
    continue_button = WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.XPATH, "//button[.//div[text()='Tiếp tục']]"))
    )
    continue_button.click()
    print("Clicked 'Tiếp tục' button.")
except:
    print("'Tiếp tục' button not found, continuing.")

# Process each chat
chat_elements = driver.find_elements(By.CSS_SELECTOR, "div.x1g42fcv > div:nth-child(1) > div:nth-child(1)")
actions = ActionChains(driver)
print(f"Found {len(chat_elements)} chat(s).")

for element in chat_elements:
    try:
        chat_name_elem = element.find_element(By.CSS_SELECTOR, "span[title]")
        chat_name = chat_name_elem.get_attribute("title")
        last_update = element.find_element(By.CSS_SELECTOR, "div._ak8i")
        time_text = last_update.text.strip()
        print(f"Name: {chat_name}, Time: {time_text}")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        element.click()
        


        try:
            chat_container = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".x3psx0u"))
            )
            print(f"✅ Chat '{chat_name}' is ready.")
        except Exception as e:
            print("❌ Chat did not load:", e)
            continue
        time.sleep(1)
        # Collect messages
        all_blocks = driver.find_elements(By.CSS_SELECTOR, "div.xahtqtb, div.x1n2onr6.x9f619.x1rg5ohu.x1okw0bk")
        results = []
        
        current_day = ""
        for block in all_blocks:
            try:
                
                class_list = block.get_attribute("class")
                if "x1rg5ohu" in class_list and "x1okw0bk" in class_list:
                    try:
                        date_text = block.find_element(By.CSS_SELECTOR, "span[dir='auto']").text.strip()
                        if date_text:
                            current_day = date_text
                            print(f"📅 Found day separator: {current_day}")
                        continue  # Don't treat it as a message
                    except:
                        continue  # Not a valid day divider
                if "message-in" in class_list:
                    sender = chat_name
                    receiver = "me"
                elif "message-out" in class_list:
                    sender = "me"
                    receiver = chat_name
                else:
                    sender = "unknown"
                    receiver = "unknown"
                pre_text = block.get_attribute("data-pre-plain-text")
                time_elem = block.find_element(By.CSS_SELECTOR, "span.x1rg5ohu.x16dsc37")
                time_info = time_elem.text.strip()

                # Extract message text
                text_elems = block.find_elements(By.CSS_SELECTOR, "span.selectable-text span")
                message = " ".join(el.text for el in text_elems).strip() if text_elems else ""

                # Detect attachment (image/video/audio/document)
                attachment = ""
                attachment_type = ""

                # Image
                img_tags = block.find_elements(By.CSS_SELECTOR, "img[src^='blob:'], img[src^='data:image']")
                if img_tags:
                    img_class = img_tags[0].get_attribute("class")
                    if "emoji" in img_class or "_ao3e" in img_class:
                        continue  # Skip emoji images
                    attachment = img_tags[0].get_attribute("src")
                    attachment_type = "image"

                # Video
                if not attachment:
                    video_tags = block.find_elements(By.TAG_NAME, "video")
                    if video_tags:
                        attachment = video_tags[0].get_attribute("src")
                        attachment_type = "video"

                # Audio
                if not attachment:
                    audio_tags = block.find_elements(By.TAG_NAME, "audio")
                    if audio_tags:
                        attachment = audio_tags[0].get_attribute("src")
                        attachment_type = "audio"

                # Document (based on aria-label or visible name)
                if not attachment:
                    doc_tags = block.find_elements(By.CSS_SELECTOR, "span[aria-label*='tệp'], span[aria-label*='file'], span[aria-label*='document']")
                    if doc_tags:
                        attachment = doc_tags[0].get_attribute("aria-label") or doc_tags[0].text
                        attachment_type = "document"

                # Save result if something exists
                if message or attachment:
                    results.append({
                        "from": sender,
                        "to": receiver,
                        "time": time_info,
                        "day": current_day,
                        "message": message,
                        "attachment": attachment,
                        "attachment_type": attachment_type  
                    })

            except Exception as e:
                print("⚠️ Error parsing message:", e)

        # Output
        for msg in results:
            print(msg)
        # time.sleep(1)

    except Exception as e:
        print(f"⚠️ Error with chat element: {e}")

# Wait before closing (optional)
time.sleep(10)
