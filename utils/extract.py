import time
import requests
import datetime
import pandas as pd
from bs4 import BeautifulSoup 
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

base_url = "https://fashion-studio.dicoding.dev/"
pages = 50
total_data = 1000
max_retries = 3
retry_delay = 5


def get_products_from_page(url: str) -> list[dict]:
    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            break
        except requests.RequestException as err:
            logging.error(f"Gagal ambil data dari {url} (Percobaan {attempt + 1}/{max_retries}): {err}")
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                logging.error(f"Semua percobaan gagal untuk {url}. Melewati halaman.")
                return []

    soup = BeautifulSoup(response.text, "html.parser")
    cards = soup.find_all("div", class_="collection-card")
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    products = []
    for card in cards:
        try:
            title = card.find("h3", class_="product-title")
            price = card.find("span", class_="price")
            p_tags = card.find_all("p")

            rating = next((p.text for p in p_tags if "Rating" in p.text), None)
            colors = next((p.text for p in p_tags if "Colors" in p.text), None)
            size = next((p.text for p in p_tags if "Size" in p.text), None)
            gender = next((p.text for p in p_tags if "Gender" in p.text), None)

            products.append({
                "title": title.text.strip() if title else "Unknown Product",
                "price": price.text.strip() if price else "N/A",
                "rating": rating.strip() if rating else "Invalid",
                "colors": colors.strip()  if colors else "N/A",
                "size": size.strip() if size else "N/A",
                "gender": gender.strip() if gender else "N/A",
                "timestamp": timestamp
            })
        except Exception as e:
            logging.warning(f"Gagal parsing produk: {e}")
            continue

    return products


def scrape_all_products() -> list[dict]:
    all_products = []

    for page in range(1, pages + 1):
        url = base_url if page == 1 else f"{base_url}page{page}"
        logging.info(f"Scraping halaman: {url}")

        page_products = get_products_from_page(url)

        if not page_products:
            continue

        all_products.extend(page_products)
        logging.info(f"Halaman {page}: {len(page_products)} produk ditambahkan. Total sekarang: {len(all_products)}")

        if len(all_products) >= total_data:
            logging.info(f"Target {total_data} produk tercapai:)")
            break

        time.sleep(1)

    logging.info(f"Scraping selesai. Total produk: {len(all_products)}")
    return all_products


def extract_data() -> pd.DataFrame | None:
    data = scrape_all_products()

    if data:
        df = pd.DataFrame(data)
        print(df.head().to_string())
        print(df.info())
        return df
    else:
        print("Data tidak berhasil diambil.")
        return None