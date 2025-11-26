import pandas as pd


class DataLoadHelper:
    def __init__(self):
        pass

    @staticmethod
    def load_excel(file_path):
        return pd.read_excel(file_path)
