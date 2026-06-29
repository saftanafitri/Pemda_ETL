import sys
import os
import unittest
import pandas as pd

# Menambahkan folder utama ke path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.transform import transform_data  # gunakan nama fungsi yang benar

class TestTransform(unittest.TestCase):
    def test_transform_data_valid(self):
        products = [
            {
                'title': 'Kaos Polos',
                'price': '$10',
                'rating': 'Rating: 4.5',
                'colors': 'Colors: 3',
                'size': 'Size: M',
                'gender': 'Gender: Men',
                'timestamp': '2024-05-12 12:00:00'
            }
        ]

        df = transform_data(products)

        self.assertEqual(len(df), 1)
        self.assertIn('price', df.columns)
        self.assertIsInstance(df.iloc[0]['price'], float)
        self.assertGreater(df.iloc[0]['price'], 0)

    def test_transform_data_invalid_price(self):
        products = [
            {
                'title': 'Kaos KW',
                'price': 'unknown',
                'rating': 'Rating: 4.5',
                'colors': 'Colors: 2',
                'size': 'Size: L',
                'gender': 'Gender: Women',
                'timestamp': '2024-05-12 12:00:00'
            }
        ]

        df = transform_data(products)
        self.assertEqual(len(df), 0)  # karena data dibuang jika price tidak valid

if __name__ == '__main__':
    unittest.main()