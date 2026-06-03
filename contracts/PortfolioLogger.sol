// Force Hardhat to recompile

// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract PortfolioLogger {
    string[] public decisions;

    function logDecision(string memory decision) public {
        decisions.push(decision);
    }

    function getLogs() public view returns (string[] memory) {
        return decisions;
    }
}
