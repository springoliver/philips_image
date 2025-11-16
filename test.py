import os
import requests
from seleniumbase import SB

def download_image(img_url, save_folder="melchioni_images"):
    os.makedirs(save_folder, exist_ok=True)
    filename = os.path.basename(img_url.split("?")[0])
    save_path = os.path.join(save_folder, filename)
    try:
        resp = requests.get(img_url, stream=True, timeout=15)
        if resp.status_code == 200:
            with open(save_path, "wb") as f:
                for chunk in resp.iter_content(1024):
                    f.write(chunk)
            print(f"✅ Image saved: {save_path}")
        else:
            print(f"❌ Failed to download image: {resp.status_code}")
    except Exception as e:
        print(f"⚠️ Error downloading image: {e}")

# ------------------------------
# SeleniumBase workflow
# ------------------------------
with SB(uc=True, headless=False) as sb:  # uc=True for undetected chromedriver
    product_code = "12133"

    # 1️⃣ Open homepage
    sb.open("https://melchionicarsystem.it/it/")

    # 2️⃣ Search for product code
    sb.type("#minisearch-input-top-search", product_code)
    sb.send_keys("#minisearch-input-top-search", "\n")  # Press Enter
    sb.sleep(3)  # Wait for page to load

    # 3️⃣ Check if we are redirected to product page directly
    current_url = sb.get_current_url()
    print(f"➡️ Current URL after search: {current_url}")

    if product_code in current_url:
        print("✅ Directly on product page")
    else:
        print("ℹ️ Search results page, clicking first product")
        try:
            sb.click("a.product-item-link")
            sb.sleep(2)
            current_url = sb.get_current_url()
        except Exception as e:
            print(f"❌ Could not find product link: {e}")
            sb.quit()
            exit()

    # 4️⃣ Get main product image
    try:
        img_url = sb.get_attribute("img.fotorama__img, img.product-image-photo", "src")
        print(f"🖼️ Image URL: {img_url}")

        # 5️⃣ Download image
        download_image(img_url)

    except Exception as e:
        print(f"❌ Failed to get image: {e}")
