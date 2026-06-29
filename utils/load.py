import pandas as pd
from sqlalchemy import create_engine
import gspread
from google.oauth2.service_account import Credentials

def save_to_csv(df, filename):
    df.to_csv(filename, index=False)
    print(f"✅ Data disimpan ke CSV: {filename}")

def save_to_postgresql(df, db_url, table_name="products", if_exists="replace"):
    try:
        engine = create_engine(db_url)
        df.to_sql(table_name, engine, if_exists=if_exists, index=False)
        print(f"✅ Data disimpan ke PostgreSQL tabel '{table_name}' (if_exists='{if_exists}').")
    except Exception as e:
        print("❌ Error saving to PostgreSQL:", e)

def save_to_google_sheets(df, spreadsheet_name, credentials_path, sheet_name="Sheet1", clear_first=True):
    try:
        scopes = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
        creds = Credentials.from_service_account_file(credentials_path, scopes=scopes)
        client = gspread.authorize(creds)
        sheet = client.open(spreadsheet_name).worksheet(sheet_name)
        if clear_first:
            sheet.clear()
        sheet.update([df.columns.values.tolist()] + df.values.tolist())
        print(f"✅ Data disimpan ke Google Sheets: {spreadsheet_name} ({sheet_name})")
    except Exception as e:
        print(f"❌ Error saving to Google Sheets: {e}")