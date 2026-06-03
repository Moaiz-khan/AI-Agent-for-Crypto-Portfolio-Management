import os
import torch
import numpy as np
from ml.finrl.erl_config import Config, build_env
from ml.finrl.erl_replay_buffer import ReplayBuffer
from ml.finrl.erl_evaluator import Evaluator
from ml.finrl.trade_simulator import TradeSimulator, EvalTradeSimulator
from ml.finrl.erl_agent import AgentD3QN

if os.name == "nt":
    os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

def train_agent(args: Config):
    args.init_before_training()
    torch.set_grad_enabled(False)
    
    env = build_env(args.env_class, args.env_args, args.gpu_id)
    args.state_dim = env.state_dim 
    
    agent = args.agent_class(args.net_dims, args.state_dim, args.action_dim, gpu_id=args.gpu_id, args=args)
    
    # CRITICAL: Prevent NaNs in the optimizer
    for param in agent.act.parameters():
        param.data.clamp_(-1.0, 1.0) 

    agent.save_or_load_agent(args.cwd, if_save=False)
    state = env.reset()
    agent.last_state = torch.as_tensor(state, dtype=torch.float32, device=agent.device).detach()

    buffer = ReplayBuffer(gpu_id=args.gpu_id, num_seqs=args.num_envs, max_size=args.buffer_size, 
                          state_dim=args.state_dim, action_dim=1)
    
    eval_env = build_env(args.eval_env_class, args.eval_env_args, args.gpu_id)
    evaluator = Evaluator(cwd=args.cwd, env=eval_env, args=args)

    print(f"| Starting 500k Training: state_dim={args.state_dim}")
    
    if_train = True
    while if_train:
        buffer_items = agent.explore_env(env, args.horizon_len)
        exp_r = buffer_items[2].mean().item()
        buffer.update(buffer_items)

        torch.set_grad_enabled(True)
        logging_tuple = agent.update_net(buffer)
        torch.set_grad_enabled(False)

        evaluator.evaluate_and_save(agent.act, args.horizon_len, exp_r, logging_tuple)
        
        # TARGET SET TO 500,000
        if_train = (evaluator.total_step <= args.break_step) and (not os.path.exists(f"{args.cwd}/stop"))

    agent.save_or_load_agent(args.cwd, if_save=True)

def run():
    from ml.finrl.data_config import ConfigData
    data_cfg = ConfigData()
    factor_dim = np.load(data_cfg.predict_ary_path, mmap_mode='r').shape[1]
    
    num_envs = 8 
    env_args = {
        "env_name": "TradeSimulator-v0",
        "num_envs": num_envs,
        "max_step": (4800 - 60) // 2,
        "state_dim": factor_dim + 2, 
        "action_dim": 3,
        "if_discrete": True,
        "max_position": 1,
        "slippage": 7e-7,
        "num_sims": num_envs,
        "step_gap": 2,
    }
    
    args = Config(agent_class=AgentD3QN, env_class=TradeSimulator, env_args=env_args)
    args.gpu_id = -1 
    
    # TRAINING STEPS REQUESTED
    args.break_step = int(5e5) 
    
    args.buffer_size = int(1e5) 
    args.batch_size = 256
    args.learning_rate = 1e-5 # Lowered learning rate to prevent NaN
    args.net_dims = (128, 128, 64) 
    args.horizon_len = env_args["max_step"]
    
    args.eval_env_class = EvalTradeSimulator
    args.eval_env_args = env_args.copy()
    args.cwd = f"./task2_trained_model"

    train_agent(args=args)

if __name__ == "__main__":
    run()