import sys
import os
import unittest
from unittest.mock import patch, MagicMock
import datetime
import pandas as pd
from itertools import chain, repeat
import requests

# Tambahkan path ke modul utils
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.extract import get_products_from_page, scrape_all_products, extract_data


class TestExtract(unittest.TestCase):

    @patch('utils.extract.requests.get')
    def test_get_products_from_page_success(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = """
        <html>
            <body>
                <div class="collection-card">
                    <h3 class="product-title">Test Product</h3>
                    <span class="price">$25</span>
                    <p>Rating: 4.5 stars</p>
                    <p>Colors: 3</p>
                    <p>Size: M</p>
                    <p>Gender: Unisex</p>
                </div>
            </body>
        </html>
        """
        mock_get.return_value = mock_response
        result = get_products_from_page("https://fashion-studio.dicoding.dev/")
        self.assertIsInstance(result, list)
        self.assertEqual(result[0]["title"], "Test Product")
        self.assertEqual(result[0]["price"], "$25")
        self.assertEqual(result[0]["rating"], "Rating: 4.5 stars")
        self.assertEqual(result[0]["colors"], "Colors: 3")
        self.assertEqual(result[0]["size"], "Size: M")
        self.assertEqual(result[0]["gender"], "Gender: Unisex")
        self.assertIn("timestamp", result[0])

    @patch('utils.extract.requests.get')
    def test_get_products_from_page_all_retries_failed(self, mock_get):
        # FIXED: Simulasikan RequestException, bukan Exception umum
        mock_get.side_effect = requests.RequestException("Connection error")
        result = get_products_from_page("https://invalid-url.dev/")
        self.assertEqual(result, [])

    @patch('utils.extract.requests.get')
    def test_get_products_with_missing_fields(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = """
        <html>
            <body>
                <div class="collection-card">
                    <p>Rating: 4.0</p>
                    <p>Colors: 2</p>
                    <p>Size: M</p>
                    <p>Gender: Male</p>
                </div>
            </body>
        </html>
        """
        mock_get.return_value = mock_response
        result = get_products_from_page("https://fashion-studio.dicoding.dev/")
        self.assertEqual(result[0]["title"], "Unknown Product")
        self.assertEqual(result[0]["price"], "N/A")
    
    @patch('utils.extract.requests.get')
    def test_get_products_with_empty_fields(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = """
        <html><body>
            <div class="collection-card">
                <h3 class="product-title">  </h3>
                <span class="price"> </span>
                <p>Rating: </p>
                <p>Colors: </p>
                <p>Size: </p>
                <p>Gender: </p>
            </div>
        </body></html>
        """
        mock_get.return_value = mock_response
        result = get_products_from_page("https://fashion-studio.dicoding.dev/")
        self.assertEqual(result[0]["title"], "")
        self.assertEqual(result[0]["price"], "")
        self.assertEqual(result[0]["rating"], "Rating:")
        self.assertEqual(result[0]["colors"], "Colors:")

    @patch('utils.extract.requests.get')
    def test_get_products_parsing_exception(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "<html><body><div class='collection-card'>Invalid</div></body></html>"
        mock_get.return_value = mock_response
        result = get_products_from_page("https://fashion-studio.dicoding.dev/")
        self.assertIsInstance(result, list)  # Tetap harus return list meski parsing gagal
        
    @patch('utils.extract.time.sleep', return_value=None)
    @patch('utils.extract.requests.get')
    def test_get_products_retry_called(self, mock_get, mock_sleep):
        mock_get.side_effect = requests.RequestException("Fail")
        result = get_products_from_page("https://fail.test")
        self.assertEqual(result, [])
        self.assertEqual(mock_get.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)  # sleep hanya dipanggil jika belum percobaan terakhir

    @patch('utils.extract.requests.get')
    def test_get_products_parsing_exception_logged(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = """
            <html><body>
            <div class="collection-card">
                <h3 class="product-title"><!-- missing closing tag
            </div></body></html>
        """
        mock_get.return_value = mock_response
        result = get_products_from_page("https://corrupt-html.test")
        self.assertIsInstance(result, list)  # Tetap list


    @patch('utils.extract.get_products_from_page')
    def test_scrape_all_products_limit(self, mock_get_products):
        mock_get_products.return_value = [{
            "title": "Mock Shirt",
            "price": "$10",
            "rating": "Rating: 4.0",
            "colors": "Colors: 2",
            "size": "Size: M",
            "gender": "Gender: Female",
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }] * 20
        result = scrape_all_products()
        self.assertGreaterEqual(len(result), 20)
        self.assertLessEqual(len(result), 1000)

    @patch('utils.extract.get_products_from_page')
    def test_scrape_all_products_stops_at_total_data(self, mock_get_products):
        mock_get_products.return_value = [{
            "title": "Mock Product",
            "price": "$5",
            "rating": "Rating: 5",
            "colors": "Colors: 1",
            "size": "Size: L",
            "gender": "Gender: Female",
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }] * 100
        result = scrape_all_products()
        self.assertEqual(len(result), 1000)

    @patch('utils.extract.get_products_from_page')
    def test_scrape_all_products_skips_empty_pages(self, mock_get_products):
        # FIXED: Hindari StopIteration dengan itertools.chain dan repeat
        mock_get_products.side_effect = chain(
            [[], [], [{
                "title": "One Product",
                "price": "$9",
                "rating": "Rating: 3",
                "colors": "Colors: 1",
                "size": "Size: S",
                "gender": "Gender: Unisex",
                "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }]],
            repeat([])  # setelah 3 panggilan, ulangi [] tanpa henti
        )
        result = scrape_all_products()
        self.assertGreaterEqual(len(result), 1)

    @patch('utils.extract.scrape_all_products')
    def test_extract_data_returns_dataframe(self, mock_scrape):
        mock_scrape.return_value = [{
            "title": "Mock",
            "price": "$1",
            "rating": "Rating: 5",
            "colors": "Colors: 2",
            "size": "Size: L",
            "gender": "Gender: Male",
            "timestamp": "2024-01-01 00:00:00"
        }]
        df = extract_data()
        self.assertIsInstance(df, pd.DataFrame)
        self.assertIn("title", df.columns)

    @patch('utils.extract.scrape_all_products')
    def test_extract_data_returns_none_on_empty(self, mock_scrape):
        mock_scrape.return_value = []
        result = extract_data()
        self.assertIsNone(result)

if __name__ == "__main__":
    unittest.main()