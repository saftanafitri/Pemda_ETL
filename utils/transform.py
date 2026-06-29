import pandas as pd
import numpy as np
import re

def clean_price(price_str):
    if pd.isna(price_str):
        return None
    cleaned = re.sub(r'[^\d.]', '', str(price_str))
    if cleaned == '':
        return None
    try:
        return float(cleaned) * 16000
    except:
        return None

def clean_rating(rating_str):
    if pd.isna(rating_str):
        return None
    cleaned = re.sub(r'[^0-9.]', '', str(rating_str))
    if cleaned == '':
        return None
    try:
        return float(cleaned)
    except:
        return None    

def clean_colors(color_str):
    if pd.isna(color_str):
        return None
    cleaned = re.sub(r'\D', '', str(color_str))
    if cleaned == '':
        return None
    try:
        return int(cleaned)
    except:
        return None

def clean_size(size_str):
    if pd.isna(size_str):
        return None
    return re.sub(r'Size:\s*', '', str(size_str)).strip()

def clean_gender(gender_str):
    if pd.isna(gender_str):
        return None
    return re.sub(r'Gender:\s*', '', str(gender_str)).strip()

def clean_title(title_str):
    if pd.isna(title_str):
        return None
    return title_str.strip()

def transform_data(raw_data):
    df = pd.DataFrame(raw_data)

    df["title"] = df["title"].apply(clean_title)
    df = df[~df["title"].str.lower().str.contains("unknown")]

    df["price"] = df["price"].apply(clean_price)
    df["rating"] = df["rating"].apply(clean_rating)
    df["colors"] = df["colors"].apply(clean_colors)
    df["size"] = df["size"].apply(clean_size)
    df["gender"] = df["gender"].apply(clean_gender)

    df.dropna(inplace=True)
    df.drop_duplicates(inplace=True)
    
    df["timestamp"] = df["timestamp"].astype(str)

    return df