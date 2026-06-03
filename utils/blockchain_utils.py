from web3 import Web3
import os
from dotenv import load_dotenv  # pip install python-dotenv

load_dotenv()
w3 = Web3(Web3.HTTPProvider(os.getenv('ALCHEMY_SEPOLIA_RPC')))  # From .env

# Contract address after deployment
CONTRACT_ADDRESS = '0xYourDeployedAddress'
ABI = [  # Paste ABI from compilation
    {"anonymous": False, "inputs": [{"indexed": False, "name": "decision", "type": "string"}], "name": "DecisionLogged", "type": "event"},
    {"inputs": [{"name": "decision", "type": "string"}], "name": "logDecision", "outputs": [], "stateMutability": "nonpayable", "type": "function"}
]

contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=ABI)

def log_decision(suggestion):
    tx = contract.functions.logDecision(str(suggestion)).build_transaction({
        'from': '0xYourWalletAddress',  # MetaMask
        'gas': 200000,
        'gasPrice': w3.to_wei('20', 'gwei'),
        'nonce': w3.eth.get_transaction_count('0xYourWalletAddress')
    })
    # Sign and send (need private key or MetaMask integration; for beginner, use manual)
    # Simplified: Print for now; add signing later
    print(f"Logging: {tx}")