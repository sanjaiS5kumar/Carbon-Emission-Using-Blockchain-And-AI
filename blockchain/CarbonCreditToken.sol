// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title CarbonCreditToken
 * @dev Smart Contract for Blue Carbon Registry
 *
 * BLOCKCHAIN EXPLANATION FOR BEGINNERS:
 * =====================================
 * This is a "Smart Contract" - it's like a digital agreement that runs automatically on blockchain.
 * Think of it as a vending machine:
 * - You put money in (input)
 * - It automatically gives you a product (output)
 * - No human intervention needed
 * - Everyone can verify it worked correctly
 *
 * This contract does:
 * 1. Creates carbon credit tokens (like digital coins)
 * 2. Tracks who owns how many credits
 * 3. Records carbon emissions permanently
 * 4. Cannot be changed or deleted once deployed
 */

contract CarbonCreditToken {

    // Contract owner (administrator)
    address public owner;

    // Token details
    string public name = "Blue Carbon Credit";
    string public symbol = "BCC";
    uint8 public decimals = 2;  // 2 decimal places for credits
    uint256 public totalSupply;

    // Mapping to track credit balances (address => balance)
    mapping(address => uint256) public balanceOf;

    // Mapping for approvals (for transfers)
    mapping(address => mapping(address => uint256)) public allowance;

    // Emission Record Structure
    struct EmissionRecord {
        string companyName;
        uint256 emissionAmount;  // in kg CO2
        uint256 creditAmount;    // carbon credits allocated
        uint256 timestamp;
        address registeredBy;
    }

    // Store all emission records
    EmissionRecord[] public emissionRecords;

    // Mapping: company name => array of record indices
    mapping(string => uint256[]) public companyRecords;

    // Events (these are like notifications on blockchain)
    event Transfer(address indexed from, address indexed to, uint256 value);
    event EmissionRegistered(string companyName, uint256 emission, uint256 credits, uint256 timestamp);
    event CreditsMinted(address indexed to, uint256 amount);
    event CreditsRedeemed(address indexed from, uint256 amount);

    /**
     * @dev Constructor - runs once when contract is deployed
     */
    constructor() {
        owner = msg.sender;  // Person who deploys contract becomes owner
    }

    /**
     * @dev Modifier to restrict functions to owner only
     */
    modifier onlyOwner() {
        require(msg.sender == owner, "Only owner can call this function");
        _;
    }

    /**
     * @dev Register carbon emission on blockchain
     * This creates an immutable record that can never be altered
     *
     * @param _companyName Name of company/entity
     * @param _emissionAmount Carbon emission in kg CO2
     * @param _creditAmount Carbon credits allocated
     */
    function registerEmission(
        string memory _companyName,
        uint256 _emissionAmount,
        uint256 _creditAmount
    ) public {
        // Create emission record
        EmissionRecord memory newRecord = EmissionRecord({
            companyName: _companyName,
            emissionAmount: _emissionAmount,
            creditAmount: _creditAmount,
            timestamp: block.timestamp,
            registeredBy: msg.sender
        });

        // Store record
        uint256 recordIndex = emissionRecords.length;
        emissionRecords.push(newRecord);
        companyRecords[_companyName].push(recordIndex);

        // Emit event
        emit EmissionRegistered(_companyName, _emissionAmount, _creditAmount, block.timestamp);
    }

    /**
     * @dev Mint (create) new carbon credits
     * Only owner can mint credits
     *
     * @param _to Address to receive credits
     * @param _amount Number of credits to mint
     */
    function mintCredits(address _to, uint256 _amount) public onlyOwner {
        require(_to != address(0), "Cannot mint to zero address");
        require(_amount > 0, "Amount must be greater than 0");

        balanceOf[_to] += _amount;
        totalSupply += _amount;

        emit CreditsMinted(_to, _amount);
        emit Transfer(address(0), _to, _amount);
    }

    /**
     * @dev Transfer credits from one address to another
     *
     * @param _to Recipient address
     * @param _amount Amount to transfer
     */
    function transfer(address _to, uint256 _amount) public returns (bool) {
        require(_to != address(0), "Cannot transfer to zero address");
        require(balanceOf[msg.sender] >= _amount, "Insufficient balance");

        balanceOf[msg.sender] -= _amount;
        balanceOf[_to] += _amount;

        emit Transfer(msg.sender, _to, _amount);
        return true;
    }

    /**
     * @dev Redeem (burn) carbon credits
     * Used when credits are offset against emissions
     *
     * @param _amount Amount of credits to redeem
     */
    function redeemCredits(uint256 _amount) public {
        require(balanceOf[msg.sender] >= _amount, "Insufficient credits");

        balanceOf[msg.sender] -= _amount;
        totalSupply -= _amount;

        emit CreditsRedeemed(msg.sender, _amount);
        emit Transfer(msg.sender, address(0), _amount);
    }

    /**
     * @dev Get total number of emission records
     */
    function getTotalRecords() public view returns (uint256) {
        return emissionRecords.length;
    }

    /**
     * @dev Get emission records for a company
     *
     * @param _companyName Company name to query
     */
    function getCompanyRecords(string memory _companyName) public view returns (uint256[] memory) {
        return companyRecords[_companyName];
    }

    /**
     * @dev Get specific emission record
     *
     * @param _index Index of the record
     */
    function getEmissionRecord(uint256 _index) public view returns (
        string memory companyName,
        uint256 emissionAmount,
        uint256 creditAmount,
        uint256 timestamp,
        address registeredBy
    ) {
        require(_index < emissionRecords.length, "Record does not exist");

        EmissionRecord memory record = emissionRecords[_index];
        return (
            record.companyName,
            record.emissionAmount,
            record.creditAmount,
            record.timestamp,
            record.registeredBy
        );
    }
}

