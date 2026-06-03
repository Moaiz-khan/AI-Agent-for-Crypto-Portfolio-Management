const hre = require("hardhat");
require("dotenv").config();
const { ethers } = hre;

async function main() {
  // Create a wallet from your private key and connect to the provider
  const wallet = new ethers.Wallet(process.env.PRIVATE_KEY, ethers.provider);

  // Get balance via provider
  const balance = await wallet.provider.getBalance(wallet.address);

  console.log("Wallet address:", wallet.address);
  console.log("Balance (ETH):", ethers.formatEther(balance));
}

main().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
