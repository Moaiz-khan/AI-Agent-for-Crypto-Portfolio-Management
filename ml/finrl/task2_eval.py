import torch as th
import numpy as np
import pandas as pd
from ml.finrl.trade_simulator import EvalTradeSimulator
import os
import importlib
from ml.finrl import trade_simulator
importlib.reload(trade_simulator) # Force Python to read the NEW file


def run_evaluation():
    # 1. Setup Environment
    env_args = {
        "num_sims": 1,
        "max_position": 1,
        "slippage": 7e-7,
        "step_gap": 2,
    }
    
    env = EvalTradeSimulator(**env_args)
    
    # 2. Load the Trained Model Object
    device = th.device("cpu")
    model_path = "./task2_trained_model/act.pth"
    
    if os.path.exists(model_path):
        # IMPORTANT: Loading the whole model object directly
        actor = th.load(model_path, map_location=device, weights_only=False)
        actor.eval() 
        print(f"✅ Successfully loaded model from {model_path}")
    else:
        print(f"❌ Error: Could not find {model_path}")
        return

    # 3. Run Simulation
    state = env.reset()
    history = []
    
    print("| Starting Backtest Simulation...")
    for i in range(env.max_step):
        s_tensor = th.as_tensor(state, dtype=th.float32, device=device)
        
        with th.no_grad():
            action = actor.get_action(s_tensor)
        
        state, reward, done, info = env.step(action)
        
        # Track progress
        history.append({
            "step": i,
            "reward": reward.item() if hasattr(reward, 'item') else reward,
            "asset": env.asset[0].item(),
            "position": env.position[0].item()
        })
        
        # FIXED: Check if done is a single bool or an array
        if isinstance(done, bool):
            if done: break
        elif done.any(): 
            break

    # 4. Final Summary
    df_history = pd.DataFrame(history)
    total_profit = df_history['reward'].sum()
    
    print("\n" + "="*30)
    print(f"📈 BACKTEST COMPLETE")
    print("="*30)
    print(f"Total Net Profit:  ${total_profit:,.2f}")
    print(f"Final Account Value: ${env.asset[0]:,.2f}")
    print(f"Sharpe Ratio Estimate: {(df_history['reward'].mean() / (df_history['reward'].std() + 1e-9)):.4f}")
    print("="*30)
    
    # Optional: Save results to CSV for analysis
    df_history.to_csv("./backtest_results.csv", index=False)
    print("📂 Detailed log saved to ./backtest_results.csv")

if __name__ == "__main__":
    run_evaluation()

    #python ml/finrl/task2_eval.py