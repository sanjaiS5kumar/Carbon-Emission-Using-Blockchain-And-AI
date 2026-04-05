const CarbonCreditToken = artifacts.require("CarbonCreditToken");

module.exports = function(deployer) {
  deployer.deploy(CarbonCreditToken);
};

