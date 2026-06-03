import pandas as pd
# Ensure the path points to your backtest results
df = pd.read_csv("./backtest_results.csv")
print("Unique Positions Taken:", df['position'].unique())
print("Total Action Changes:", df['position'].diff().ne(0).sum())
#python check_actions.py