import httpx
from bs4 import BeautifulSoup
import re
import json
import os

os.makedirs("images", exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

def get_philips_image(name, id_product):
    search_url = f"https://www.philips.ie/c-w/search.html#q={name}&cq=%40ps_contenttype_key%3D%3Dproduct"
    
    with httpx.Client(headers=HEADERS, timeout=20) as client:
        res = client.get(search_url)
        html = res.text

    # Look for JSON data in a <script> tag
    match = re.search(r'window\.__INITIAL_STATE__\s*=\s*({.*?});', html, re.DOTALL)
    if not match:
        print(f"No JSON data found for {name}")
        return False
    
    data = json.loads(match.group(1))
    
    # Navigate the JSON to find the first product's image
    try:
        products = data['search']['products']
        if not products:
            print(f"No products found for {name}")
            return False

        img_url = products[0]['images'][0]['src']  # usually first image
        # Download image
        img_data = client.get(img_url).content
        file_path = os.path.join("images", f"{id_product}.jpg")
        with open(file_path, "wb") as f:
            f.write(img_data)
        print(f"Downloaded {file_path}")
        return True

    except Exception as e:
        print(f"Error parsing product JSON for {name}: {e}")
        return False

# Example usage
get_philips_image("11005U2500CX", "11005U2500CX")
