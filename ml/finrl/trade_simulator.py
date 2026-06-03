import torch as th
import numpy as np
import pandas as pd
# NEW ABSOLUTE IMPORT
from ml.finrl.data_config import ConfigData

class TradeSimulator:
    def __init__(
        self,
        num_sims=64,
        slippage=7e-7,
        max_position=1,
        step_gap=2,
        num_ignore_step=60,
        device=th.device("cpu"),
        gpu_id=-1,
    ):
        # Force device handling
        if gpu_id >= 0 and th.cuda.is_available():
            self.device = th.device(f"cuda:{gpu_id}")
        else:
            self.device = th.device("cpu")
            
        self.num_sims = num_sims
        self.slippage = slippage
        self.max_position = max_position
        self.step_gap = step_gap
        self.max_holding = 3600 // step_gap
        
        # Load and Clean Data
        args = ConfigData()
        raw_factors = np.load(args.predict_ary_path)
        raw_factors = np.nan_to_num(raw_factors, nan=0.0, posinf=0.0, neginf=0.0)
        self.factor_ary = th.tensor(raw_factors, dtype=th.float32, device=self.device)

        data_df = pd.read_csv(args.csv_path)
        prices = data_df[["bids_distance_3", "asks_distance_3", "midpoint"]].values
        prices = prices[-self.factor_ary.shape[0]:, :]
        self.price_ary = th.tensor(prices, dtype=th.float32, device=self.device)

        self.seq_len = self.price_ary.shape[0]
        self.state_dim = self.factor_ary.shape[1] + 2 
        self.action_dim = 3
        self.if_discrete = True
        self.max_step = (self.seq_len - num_ignore_step) // step_gap
        
        # Initialize Tensors
        self.position = th.zeros(num_sims, dtype=th.long, device=self.device)
        self.holding = th.zeros(num_sims, dtype=th.long, device=self.device)
        self.cash = th.zeros(num_sims, dtype=th.float32, device=self.device)
        self.asset = th.zeros(num_sims, dtype=th.float32, device=self.device)
        self.step_is = th.zeros(num_sims, dtype=th.long, device=self.device)
        
        self.reset()

    def reset(self, slippage=None, _if_random=True, **kwargs):
        self.slippage = slippage if isinstance(slippage, float) else self.slippage
        
        if _if_random:
            i0s = np.random.randint(0, self.seq_len - self.max_step * self.step_gap - 1, size=self.num_sims)
        else:
            i0s = np.zeros(self.num_sims, dtype=int)
            
        self.step_is = th.tensor(i0s, dtype=th.long, device=self.device)
        self.step_i = 0
        
        # STARTING BALANCE
        self.cash.fill_(1000000.0)
        self.asset.fill_(1000000.0)
        
        self.position.fill_(0)
        self.holding.fill_(0)
        return self.get_state(self.step_is.to("cpu"))

    def step(self, action):
        self.step_i += self.step_gap
        step_is_cpu = (self.step_is + self.step_i).to("cpu")
        
        # 1. Force action to a single integer value
        # This handles potential tensor dimension issues
        target_pos = action.flatten()[0].item() - 1 # Result: -1, 0, or 1
        
        # 2. THE ABSOLUTE LOCK
        cooldown_period = 30 
        # If we are in a position and the timer is low, 
        # the ONLY valid target position is the current one.
        if 0 < self.holding[0] < cooldown_period:
            final_target = self.position[0].item()
        else:
            final_target = target_pos
            
        # 3. Calculate Trade
        actual_trade_qty = final_target - self.position[0].item()
        
        # 4. Accounting
        mid_price = self.price_ary[step_is_cpu, 2].to(self.device).item()
        old_asset = self.asset[0].item()
        
        # Execute trade with slippage
        trade_cost = actual_trade_qty * mid_price
        slippage_charge = abs(trade_cost) * self.slippage
        
        self.cash[0] -= (trade_cost + slippage_charge)
        self.position[0] = int(final_target)
        self.asset[0] = self.cash[0] + (self.position[0] * mid_price)
        
        # 5. Timer Logic
        if actual_trade_qty == 0:
            if self.position[0] != 0:
                self.holding[0] += 1
        else:
            self.holding[0] = 1 # Reset to 1 because a trade just happened
            
        reward = (self.asset[0] - old_asset) * 100.0
        state = self.get_state(step_is_cpu)
        
        truncated = self.step_i >= (self.max_step * self.step_gap)
        return state, th.tensor([reward]), truncated, {}
    
    def get_state(self, step_is_cpu):
        factor_slice = self.factor_ary[step_is_cpu, :].to(self.device)
        # Normalization for the state vector
        return th.concat((
            (self.position.float() / (self.max_position + 1e-6))[:, None],
            (self.holding.float() / (self.max_holding + 1e-6))[:, None],
            factor_slice
        ), dim=1)

class EvalTradeSimulator(TradeSimulator):
    def reset(self, slippage=None, **kwargs): 
        return super().reset(slippage=slippage, _if_random=False)