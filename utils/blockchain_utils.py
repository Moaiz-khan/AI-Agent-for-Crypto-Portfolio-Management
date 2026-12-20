"""Read-only Sepolia integration. No accounts, private keys, signing or sending."""
from urllib.parse import urlparse


def read_sepolia_logs(rpc_url, contract_address):
    if not rpc_url or not contract_address:
        return {"status": "unconfigured", "logs": [], "message": "Read-only Sepolia connection is not configured"}
    if urlparse(rpc_url).scheme != "https":
        return {"status": "unavailable", "logs": [], "message": "An HTTPS Sepolia RPC endpoint is required"}
    try:
        from web3 import Web3
        provider = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": 5}))
        if provider.eth.chain_id != 11155111:
            return {"status": "unavailable", "logs": [], "message": "Only the Sepolia testnet is supported"}
        address = Web3.to_checksum_address(contract_address)
        abi = [{"inputs": [], "name": "getLogs", "outputs": [{"type": "string[]"}], "stateMutability": "view", "type": "function"}]
        contract = provider.eth.contract(address=address, abi=abi)
        logs = contract.functions.getLogs().call()
        return {"status": "connected", "logs": [str(value)[:2000] for value in logs[-20:]], "message": "Sepolia read-only connection verified"}
    except Exception:
        return {"status": "unavailable", "logs": [], "message": "Sepolia data is unavailable; no transaction was attempted"}


def log_decision(suggestion):
    raise PermissionError("Blockchain writes are disabled. Public users cannot sign or submit transactions.")
