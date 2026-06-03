require("@nomicfoundation/hardhat-toolbox");
require("dotenv").config();
const path = require("path");

module.exports = {
  solidity: "0.8.21",
  paths: {
    sources: path.join(__dirname, "contracts"),
    tests: path.join(__dirname, "contracts/test"), // optional
    cache: path.join(__dirname, "cache"),
    artifacts: path.join(__dirname, "artifacts")
  },
  networks: {
    hardhat: {},
    sepolia: {
      url: process.env.ALCHEMY_SEPOLIA_RPC || "",
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
    }
  },
};
