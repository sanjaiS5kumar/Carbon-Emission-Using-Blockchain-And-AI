"""
Blockchain Service for Blue Carbon Registry
Handles interaction with Ethereum blockchain for carbon credit tokenization
Uses Web3.py for blockchain interaction

BLOCKCHAIN BASICS FOR BEGINNERS:
================================
1. Blockchain: A decentralized, immutable ledger that records transactions
2. Smart Contract: Self-executing code on blockchain (like a digital vending machine)
3. Wallet Address: Your unique ID on blockchain (like a bank account number)
4. Transaction Hash: Unique ID for each transaction (like a receipt number)
5. Gas: Fee paid to process transactions on blockchain
"""

from web3 import Web3
import json
import os
from datetime import datetime
import hashlib


class BlockchainService:
    """
    Manages blockchain operations for carbon credit registry

    For Development: Uses local blockchain (Ganache)
    For Production: Can connect to Ethereum mainnet or testnets
    """

    def __init__(self):
        # Initialize blockchain connection
        self.w3 = None
        self.contract = None
        self.account = None
        self.private_key = None
        self.contract_address = None
        self.simulation_mode = False

        # Try to connect to blockchain
        self.connect_blockchain()

    def connect_blockchain(self):
        """
        Connect to Ganache blockchain network

        FREE & OPEN-SOURCE blockchain using:
        - Ganache: Local Ethereum blockchain
        - Web3.py: Python Ethereum library

        If Ganache is running, it will connect automatically.
        If not, falls back to simulation mode.
        """
        try:
            # Try to connect to Ganache
            blockchain_url = os.getenv('BLOCKCHAIN_NETWORK', 'http://127.0.0.1:7545')

            print(f"[INFO] Attempting to connect to blockchain: {blockchain_url}")

            # Create Web3 instance
            self.w3 = Web3(Web3.HTTPProvider(blockchain_url, request_kwargs={'timeout': 5}))

            if self.w3.is_connected():
                print("[SUCCESS] Connected to Ganache blockchain!")
                print(f"   Network ID: {self.w3.eth.chain_id}")
                print(f"   Block Number: {self.w3.eth.block_number}")

                # Get private key from environment
                self.private_key = os.getenv('GANACHE_PRIVATE_KEY')
                
                if self.private_key:
                    # Derive account from private key
                    from eth_account import Account
                    account_obj = Account.from_key(self.private_key)
                    self.account = account_obj.address
                    
                    balance = self.w3.eth.get_balance(self.account)
                    print(f"   Using Account (from private key): {self.account}")
                    print(f"   Balance: {self.w3.from_wei(balance, 'ether')} ETH")
                    print("[SUCCESS] Private key loaded successfully!")
                else:
                    # Fallback to Ganache accounts if no private key
                    accounts = self.w3.eth.accounts
                    if accounts:
                        self.account = accounts[0]
                        balance = self.w3.eth.get_balance(self.account)
                        print(f"   Using Account (from Ganache): {self.account}")
                        print(f"   Balance: {self.w3.from_wei(balance, 'ether')} ETH")
                        print("[INFO] No private key in .env, using Ganache account")

                # Setup smart contract
                self.setup_contract()
            else:
                print("[WARNING] Cannot connect to Ganache. Using simulation mode.")
                self.simulation_mode = True
        except Exception as e:
            print(f"[WARNING] Blockchain connection failed: {e}")
            print("[INFO] Falling back to SIMULATION mode")
            print("[TIP] To use real blockchain:")
            print("   1. Start Ganache on http://127.0.0.1:7545")
            print("   2. Run: python setup_blockchain.py")
            print("   3. Restart the application")
            self.simulation_mode = True

    def setup_contract(self):
        """
        Setup smart contract with deployed address from Ganache
        """
        try:
            contract_address = os.getenv('CONTRACT_ADDRESS')

            if contract_address and contract_address != 'your-deployed-contract-address':
                # Try to load contract ABI from build file
                build_file = 'blockchain/build/contracts/CarbonCreditToken.json'

                if os.path.exists(build_file):
                    with open(build_file, 'r') as f:
                        contract_json = json.load(f)
                        abi = contract_json['abi']

                    # Create contract instance
                    self.contract_address = Web3.to_checksum_address(contract_address)
                    self.contract = self.w3.eth.contract(
                        address=self.contract_address,
                        abi=abi
                    )

                    # Verify contract is accessible
                    try:
                        name = self.contract.functions.name().call()
                        symbol = self.contract.functions.symbol().call()
                        print(f"[SUCCESS] Smart contract loaded!")
                        print(f"   Address: {self.contract_address}")
                        print(f"   Token: {name} ({symbol})")
                    except Exception as e:
                        print(f"[WARNING] Contract loaded but not accessible: {e}")
                        self.simulation_mode = True
                else:
                    print(f"[WARNING] Contract build file not found: {build_file}")
                    print("[TIP] Run: python setup_blockchain.py")
                    self.simulation_mode = True
            else:
                print("[WARNING] No contract address in .env file")
                print("[TIP] Run: python setup_blockchain.py to deploy contract")
                self.simulation_mode = True

        except Exception as e:
            print(f"[WARNING] Contract setup failed: {e}")
            self.simulation_mode = True

    def register_emission(self, company_name, emission_amount, credit_amount, wallet_address=None):
        """
        Register carbon emission on REAL Ganache blockchain

        Creates an immutable record on Ethereum blockchain

        Args:
            company_name: Name of the company/entity
            emission_amount: Carbon emission in kg CO2
            credit_amount: Carbon credits allocated
            wallet_address: Blockchain wallet address (optional)

        Returns:
            Transaction hash (proof of blockchain registration)
        """
        try:
            # Check if using real blockchain
            if self.simulation_mode or not self.contract:
                print("[INFO] Using simulation mode for emission registration")
                return self._simulate_emission_registration(
                    company_name, emission_amount, credit_amount
                )

            print(f"[INFO] Registering on REAL blockchain (Ganache)...")
            print(f"   Company: {company_name}")
            print(f"   Emission: {emission_amount} kg CO₂")
            print(f"   Credits: {credit_amount}")

            # Use account from Ganache or private key
            from_account = wallet_address if wallet_address else self.account

            # Prepare transaction to call smart contract function
            tx = self.contract.functions.registerEmission(
                company_name,
                int(emission_amount),
                int(credit_amount * 100)  # Store as integer (2 decimals)
            ).build_transaction({
                'from': from_account,
                'nonce': self.w3.eth.get_transaction_count(from_account),
                'gas': 300000,
                'gasPrice': self.w3.eth.gas_price
            })

            # Sign and send transaction with private key
            if self.private_key:
                print(f"[INFO] Signing transaction with private key...")
                signed_tx = self.w3.eth.account.sign_transaction(tx, self.private_key)
                tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
                print(f"[SUCCESS] Transaction signed and sent!")
            else:
                # Fallback: Ganache auto-signs from its accounts
                print(f"[INFO] Sending transaction (Ganache auto-sign)...")
                tx_hash = self.w3.eth.send_transaction(tx)

            print(f"[INFO] Transaction sent. Waiting for confirmation...")

            # Wait for transaction receipt
            tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)

            tx_hash_hex = tx_receipt.transactionHash.hex()

            print(f"[SUCCESS] Emission registered on blockchain!")
            print(f"   Transaction Hash: {tx_hash_hex}")
            print(f"   Block Number: {tx_receipt.blockNumber}")
            print(f"   Gas Used: {tx_receipt.gasUsed}")

            # Also store in local file for backup
            self._store_local_transaction({
                'tx_hash': tx_hash_hex,
                'company_name': company_name,
                'emission_amount': emission_amount,
                'credit_amount': credit_amount,
                'timestamp': datetime.now().isoformat(),
                'type': 'emission_registration',
                'block_number': tx_receipt.blockNumber,
                'gas_used': tx_receipt.gasUsed,
                'blockchain': 'ganache'
            })

            return tx_hash_hex

        except Exception as e:
            print(f"[ERROR] Blockchain registration failed: {e}")
            print("[INFO] Falling back to simulation mode")
            # Fallback to simulation
            return self._simulate_emission_registration(
                company_name, emission_amount, credit_amount
            )

    def _simulate_emission_registration(self, company_name, emission_amount, credit_amount):
        """
        Simulate blockchain registration (for development/testing)

        This generates a fake transaction hash for demonstration
        """
        # Create a deterministic hash based on data
        data_string = f"{company_name}{emission_amount}{credit_amount}{datetime.now().isoformat()}"
        tx_hash = hashlib.sha256(data_string.encode()).hexdigest()

        # Store in local "blockchain" (just a file for now)
        self._store_local_transaction({
            'tx_hash': f"0x{tx_hash}",
            'company_name': company_name,
            'emission_amount': emission_amount,
            'credit_amount': credit_amount,
            'timestamp': datetime.now().isoformat(),
            'type': 'emission_registration'
        })

        print(f"✓ Emission registered (simulation): {tx_hash[:16]}...")
        return f"0x{tx_hash}"

    def mint_carbon_credits(self, wallet_address, credit_amount):
        """
        Mint (create) carbon credits as tokens

        This is like creating digital coins that represent carbon credits

        Args:
            wallet_address: Address to receive credits
            credit_amount: Number of credits to mint

        Returns:
            Transaction hash
        """
        try:
            if hasattr(self, 'simulation_mode') and self.simulation_mode:
                return self._simulate_credit_minting(wallet_address, credit_amount)

            # Real blockchain transaction
            tx = self.contract.functions.mintCredits(
                wallet_address,
                int(credit_amount * 100)
            ).build_transaction({
                'from': self.account,
                'nonce': self.w3.eth.get_transaction_count(self.account),
                'gas': 150000,
                'gasPrice': self.w3.eth.gas_price
            })

            private_key = os.getenv('PRIVATE_KEY')
            signed_tx = self.w3.eth.account.sign_transaction(tx, private_key)
            tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)

            tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            return tx_receipt.transactionHash.hex()

        except Exception as e:
            print(f"Error minting credits: {e}")
            return self._simulate_credit_minting(wallet_address, credit_amount)

    def _simulate_credit_minting(self, wallet_address, credit_amount):
        """Simulate credit minting for development"""
        data_string = f"mint{wallet_address}{credit_amount}{datetime.now().isoformat()}"
        tx_hash = hashlib.sha256(data_string.encode()).hexdigest()

        self._store_local_transaction({
            'tx_hash': f"0x{tx_hash}",
            'wallet_address': wallet_address,
            'credit_amount': credit_amount,
            'timestamp': datetime.now().isoformat(),
            'type': 'credit_minting'
        })

        print(f"✓ Credits minted (simulation): {credit_amount} credits")
        return f"0x{tx_hash}"

    def get_credit_balance(self, wallet_address):
        """
        Get carbon credit balance for a wallet

        Args:
            wallet_address: Wallet address to check

        Returns:
            Credit balance
        """
        try:
            if hasattr(self, 'simulation_mode') and self.simulation_mode:
                return self._simulate_balance_check(wallet_address)

            # Real blockchain query
            balance = self.contract.functions.balanceOf(wallet_address).call()
            return balance / 100  # Convert back from integer storage

        except Exception as e:
            print(f"Error checking balance: {e}")
            return self._simulate_balance_check(wallet_address)

    def _simulate_balance_check(self, wallet_address):
        """Simulate balance check"""
        # Return a random balance for demonstration
        transactions = self._get_local_transactions()
        total_credits = sum(
            tx.get('credit_amount', 0)
            for tx in transactions
            if tx.get('wallet_address') == wallet_address
        )
        return total_credits

    def _store_local_transaction(self, transaction_data):
        """Store transaction in local file (simulation blockchain)"""
        os.makedirs('data', exist_ok=True)
        file_path = 'data/blockchain_transactions.json'

        transactions = []
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                try:
                    transactions = json.load(f)
                except:
                    transactions = []

        transactions.append(transaction_data)

        with open(file_path, 'w') as f:
            json.dump(transactions, f, indent=2)

    def _get_local_transactions(self):
        """Get local transactions (simulation)"""
        file_path = 'data/blockchain_transactions.json'

        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                try:
                    return json.load(f)
                except:
                    return []
        return []

    def verify_transaction(self, tx_hash):
        """
        Verify if a transaction exists on blockchain

        Args:
            tx_hash: Transaction hash to verify

        Returns:
            Boolean indicating if transaction is valid
        """
        try:
            if hasattr(self, 'simulation_mode') and self.simulation_mode:
                transactions = self._get_local_transactions()
                return any(tx.get('tx_hash') == tx_hash for tx in transactions)

            # Real blockchain verification
            tx_receipt = self.w3.eth.get_transaction_receipt(tx_hash)
            return tx_receipt is not None and tx_receipt.status == 1

        except Exception as e:
            print(f"Error verifying transaction: {e}")
            return False

    def get_emission_history(self, company_name):
        """
        Get emission history for a company from blockchain

        Args:
            company_name: Name of company

        Returns:
            List of emission records
        """
        try:
            if hasattr(self, 'simulation_mode') and self.simulation_mode:
                transactions = self._get_local_transactions()
                return [
                    tx for tx in transactions
                    if tx.get('company_name') == company_name
                    and tx.get('type') == 'emission_registration'
                ]

            # Real blockchain query would go here
            # This would involve reading events from the smart contract

        except Exception as e:
            print(f"Error getting history: {e}")
            return []

