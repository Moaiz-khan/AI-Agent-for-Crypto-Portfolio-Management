const hre = require("hardhat");
require("dotenv").config();
const { ethers } = hre;

async function main() {
  // Create wallet from private key and connect to provider
  const wallet = new ethers.Wallet(process.env.PRIVATE_KEY, ethers.provider);

  // Check balance
  const balance = await wallet.provider.getBalance(wallet.address);
  console.log("Wallet address:", wallet.address);
  console.log("Balance (ETH):", ethers.formatEther(balance));

  if (balance < ethers.parseEther("0.01")) {
    throw new Error("Insufficient funds to deploy contract (need at least 0.01 ETH)");
  }

  // Deploy PortfolioLogger
  const PortfolioLogger = await ethers.getContractFactory("PortfolioLogger", wallet);
  const portfolioLogger = await PortfolioLogger.deploy();

  // Wait for deployment (ethers v6)
  await portfolioLogger.waitForDeployment();

  console.log("PortfolioLogger deployed to:", portfolioLogger.target);
}

main().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
