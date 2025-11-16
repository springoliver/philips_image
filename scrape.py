import csv
import os
import re
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
from bs4 import BeautifulSoup
from urllib.parse import quote_plus
from seleniumbase import SB

INPUT_FILE = "products.csv"
OUTPUT_DIR = "images"
os.makedirs(OUTPUT_DIR, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0"}

# -------------------------------
# Get image from PHILIPS website
# -------------------------------
def get_image_url_from_philips(product_name):
    # Construct Philips search URL
    output_file = f"{product_name}.jpg"
    os.makedirs("images", exist_ok=True)

    # Chrome headless setup
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    driver = webdriver.Chrome(options=options)

    # --- Open search page ---
    search_url = f"https://www.philips.ie/c-w/search.html#q={product_name}&cq=%40ps_contenttype_key%3D%3Dproduct"
    driver.get(search_url)
    time.sleep(3)  # wait for JS to load

    # --- Click "Products" tab if exists ---
    try:
        products_tab = driver.find_element(By.XPATH, "//span[text()='Products']")
        products_tab.click()
        time.sleep(2)
    except:
        pass

    # --- Find product image ---
    try:
        img_tag = driver.find_element(By.CSS_SELECTOR, "img.pv-se20__img")
        img_url = img_tag.get_attribute("src")
        print(f"Image URL: {img_url}")

        # --- Download the image ---
        response = requests.get(img_url, stream=True)
        if response.status_code == 200:
            with open(os.path.join("images", output_file), "wb") as f:
                for chunk in response.iter_content(1024):
                    f.write(chunk)
            print(f"Downloaded image to images/{output_file}")
        else:
            print("Failed to download image")
    except Exception as e:
        print("Image not found:", e)
    finally:
        driver.quit()


# -------------------------------
# Get image from MELCHIONI website
# -------------------------------
def get_image_url_from_melchioni_sb(product_code):
    with SB(uc=True, headless=True) as sb:  # headless=True for no GUI
        # 1️⃣ Open homepage
        sb.open("https://melchionicarsystem.it/it/")

        # 2️⃣ Search for product code / name
        sb.update_text("#minisearch-input-top-search", "")  # Clear search box
        sb.type("#minisearch-input-top-search", product_code)
        sb.send_keys("#minisearch-input-top-search", "\n")  # Press Enter
        sb.sleep(3)  # wait for page to load

        # 3️⃣ Check current URL
        current_url = sb.get_current_url()
        if product_code in current_url:
            print(f"✅ Directly on product page for {product_code}")
        else:
            print(f"ℹ️ On search results page for {product_code}, clicking first product")
            try:
                sb.click("a.product-item-link")
                sb.sleep(2)
                current_url = sb.get_current_url()
            except Exception as e:
                print(f"❌ Could not find product link for {product_code}: {e}")
                return None

        # 4️⃣ Get main product image
        try:
            img_url = sb.get_attribute("img.fotorama__img, img.product-image-photo", "src")
            print(f"🖼️ Image URL: {img_url}")
            return img_url
        except Exception as e:
            print(f"❌ Failed to get image for {product_code}: {e}")
            return None


# -------------------------------
# Download the image
# -------------------------------
def download_image(img_url, product_name):
    os.makedirs("images", exist_ok=True)
    output_file = f"{product_name}.jpg"
    try:
        resp = requests.get(img_url, stream=True, timeout=15)
        if resp.status_code == 200:
            with open(os.path.join("images", output_file), "wb") as f:
                for chunk in resp.iter_content(1024):
                    f.write(chunk)
            print(f"✅ Image saved: {output_file}")
        else:
            print(f"❌ Failed to download image: {resp.status_code}")
    except Exception as e:
        print(f"⚠️ Error downloading image: {e}")


# -------------------------------
# Process CSV
# -------------------------------
with open(INPUT_FILE, newline="", encoding="utf-8") as csvfile:
    reader = csv.DictReader(csvfile, delimiter=";")
    for row in reader:
        id_product = row["id_product"]
        name = row["name"].strip()
        category = row["category"].strip()

        image_url = None

        if "LAMPADE PHILIPS" in category:
            name = name.replace("LUM", "")
            get_image_url_from_philips(name)

        elif "FARI & FANALI MELCHIONI" in category:
            clean_name = name.replace("MEL", "")
            image_url = get_image_url_from_melchioni_sb(clean_name)

            if image_url:
                download_image(image_url, id_product)
            else:
                print(f"🚫 No image found for {id_product}")

        else:
            continue


        print("-" * 80)
