import sys
import os
import unittest
import pandas as pd
from unittest.mock import patch, MagicMock

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.load import save_to_csv

class TestLoad(unittest.TestCase):
    def setUp(self):
        self.df = pd.DataFrame({
            'title': ['Kaos Polos'],
            'price': [160000.0],
            'rating': [4.5],
            'colors': [3],
            'size': ['M'],
            'gender': ['Men'],
            'timestamp': ['2024-05-12 12:00:00']
        })
        self.test_csv = 'test_output.csv'

    def test_save_to_csv(self):
        save_to_csv(self.df, self.test_csv)
        self.assertTrue(os.path.exists(self.test_csv))

        loaded = pd.read_csv(self.test_csv)
        self.assertEqual(len(loaded), 1)
        self.assertIn('title', loaded.columns)

    def tearDown(self):
        if os.path.exists(self.test_csv):
            os.remove(self.test_csv)

if __name__ == '__main__':
    unittest.main()