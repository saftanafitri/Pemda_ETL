from utils.extract import scrape_all_products
from utils.transform import transform_data
from utils.load import save_to_csv, save_to_postgresql, save_to_google_sheets

def extract_data():
    data = scrape_all_products()
    if data:
        return data
    else:
        print("Data tidak berhasil diambil.")
        return None

if __name__ == "__main__":
    raw_data = extract_data()
    if raw_data:
        df_transformed = transform_data(raw_data)
        
        save_to_csv(df_transformed, "products.csv")
        save_to_postgresql(df_transformed, "postgresql://postgres:apotoxin4869@localhost:5432/etl_db")
        save_to_google_sheets(df_transformed, "etl_sheets", "google-sheets-api.json")