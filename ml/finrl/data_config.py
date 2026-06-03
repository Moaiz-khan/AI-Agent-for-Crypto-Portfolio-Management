# ml/finrl/data_config.py

class ConfigData:
    def __init__(self):
        # 1. Factors & Labels (The .npy files you already found)
        self.predict_ary_path = './datasets/BTC_1sec_input.npy'
        self.label_ary_path = './datasets/BTC_1sec_label.npy'
        
        # 2. Price Data (CHANGE THIS to your actual filename)
        # If you have 'BTC_1sec.csv', change it here:
        self.csv_path = './datasets/BTC_1sec.csv' 
        
        # If you don't have BTC_1sec.csv, make sure 'example_crypto_prices.csv' 
        # is actually inside the datasets/ folder.