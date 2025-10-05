"""
Real-time Bitcoin API module using multiple API providers
"""

import requests
import pandas as pd
import time
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import json

class RealBitcoinAPI:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': 'Bitcoin-Transaction-Tracker/1.0'})
        self.last_request_time = 0
        self.rate_limit = 1.0  # 1 second between requests
        
    def _rate_limit(self):
        """Rate limiting for API calls"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.rate_limit:
            time.sleep(self.rate_limit - time_since_last)
        self.last_request_time = time.time()
        
    def _make_request(self, url: str) -> Optional[Dict]:
        """Make HTTP request with error handling"""
        self._rate_limit()
        
        try:
            print(f"Making request to: {url}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"JSON decode failed: {e}")
            return None
            
    def get_address_transactions(self, address: str, limit: int = 50) -> pd.DataFrame:
        """Get real transaction history for a Bitcoin address using Blockchain.info API"""
        try:
            print(f"Fetching transactions for address: {address}")
            
            # Use Blockchain.info API
            url = f"https://blockchain.info/rawaddr/{address}?limit={limit}"
            data = self._make_request(url)
            
            if not data or 'txs' not in data:
                print("No transaction data received")
                return pd.DataFrame()
            
            transactions = data['txs']
            print(f"Found {len(transactions)} transactions")
            
            processed_txs = []
            
            for tx in transactions:
                tx_hash = tx.get('hash', '')
                timestamp = tx.get('time', int(time.time()))
                
                # Get inputs and outputs
                inputs = tx.get('inputs', [])
                outputs = tx.get('out', [])
                
                # Process each input-output combination
                for inp in inputs:
                    if 'prev_out' in inp and inp['prev_out']:
                        sender_addr = inp['prev_out'].get('addr', '')
                        
                        for out in outputs:
                            receiver_addr = out.get('addr', '')
                            amount_satoshi = out.get('value', 0)
                            amount_btc = amount_satoshi / 100000000  # Convert to BTC
                            
                            if (sender_addr and receiver_addr and 
                                sender_addr != receiver_addr and 
                                amount_btc >= 0.001):  # Minimum 0.001 BTC
                                
                                processed_txs.append({
                                    'tx_hash': tx_hash,
                                    'sender': sender_addr,
                                    'receiver': receiver_addr,
                                    'amount': amount_btc,
                                    'timestamp': timestamp,
                                    'datetime': datetime.fromtimestamp(timestamp)
                                })
            
            print(f"Processed {len(processed_txs)} valid transactions")
            return pd.DataFrame(processed_txs)
            
        except Exception as e:
            print(f"Error fetching address transactions: {e}")
            return pd.DataFrame()
    
    def get_latest_blocks(self, count: int = 5) -> pd.DataFrame:
        """Get transactions from latest blocks using Blockchain.info API"""
        try:
            print("Fetching latest blocks...")
            
            # Get latest blocks
            url = f"https://blockchain.info/blocks/{int(time.time() * 1000)}?format=json"
            blocks_data = self._make_request(url)
            
            if not blocks_data or 'blocks' not in blocks_data:
                print("No blocks data received, trying alternative approach")
                return self._get_recent_transactions()
            
            all_transactions = []
            blocks = blocks_data['blocks'][:count]
            
            for block in blocks:
                block_hash = block.get('hash', '')
                block_height = block.get('height', 0)
                timestamp = block.get('time', int(time.time()))
                
                print(f"Processing block {block_height}")
                
                # Get block transactions
                block_url = f"https://blockchain.info/rawblock/{block_hash}"
                block_data = self._make_request(block_url)
                
                if not block_data or 'tx' not in block_data:
                    continue
                
                # Process first 20 transactions from block
                transactions = block_data['tx'][:20]
                
                for tx in transactions:
                    tx_hash = tx.get('hash', '')
                    inputs = tx.get('inputs', [])
                    outputs = tx.get('out', [])
                    
                    # Process transactions
                    for inp in inputs:
                        if 'prev_out' in inp and inp['prev_out']:
                            sender_addr = inp['prev_out'].get('addr', '')
                            
                            for out in outputs:
                                receiver_addr = out.get('addr', '')
                                amount_satoshi = out.get('value', 0)
                                amount_btc = amount_satoshi / 100000000
                                
                                if (sender_addr and receiver_addr and 
                                    sender_addr != receiver_addr and 
                                    amount_btc >= 0.001):
                                    
                                    all_transactions.append({
                                        'tx_hash': tx_hash,
                                        'sender': sender_addr,
                                        'receiver': receiver_addr,
                                        'amount': amount_btc,
                                        'timestamp': timestamp,
                                        'datetime': datetime.fromtimestamp(timestamp),
                                        'block_height': block_height
                                    })
            
            print(f"Collected {len(all_transactions)} transactions from {len(blocks)} blocks")
            return pd.DataFrame(all_transactions)
            
        except Exception as e:
            print(f"Error fetching latest blocks: {e}")
            return self._get_recent_transactions()
    
    def _get_recent_transactions(self) -> pd.DataFrame:
        """Fallback: Get recent unconfirmed transactions"""
        try:
            print("Fetching recent unconfirmed transactions...")
            url = "https://blockchain.info/unconfirmed-transactions?format=json"
            data = self._make_request(url)
            
            if not data or 'txs' not in data:
                return pd.DataFrame()
            
            transactions = []
            current_time = int(time.time())
            
            for tx in data['txs'][:30]:  # Get first 30 unconfirmed transactions
                tx_hash = tx.get('hash', '')
                inputs = tx.get('inputs', [])
                outputs = tx.get('out', [])
                
                for inp in inputs:
                    if 'prev_out' in inp and inp['prev_out']:
                        sender_addr = inp['prev_out'].get('addr', '')
                        
                        for out in outputs:
                            receiver_addr = out.get('addr', '')
                            amount_satoshi = out.get('value', 0)
                            amount_btc = amount_satoshi / 100000000
                            
                            if (sender_addr and receiver_addr and 
                                sender_addr != receiver_addr and 
                                amount_btc >= 0.001):
                                
                                transactions.append({
                                    'tx_hash': tx_hash,
                                    'sender': sender_addr,
                                    'receiver': receiver_addr,
                                    'amount': amount_btc,
                                    'timestamp': current_time,
                                    'datetime': datetime.fromtimestamp(current_time),
                                    'block_height': 0  # Unconfirmed
                                })
            
            print(f"Collected {len(transactions)} unconfirmed transactions")
            return pd.DataFrame(transactions)
            
        except Exception as e:
            print(f"Error fetching unconfirmed transactions: {e}")
            return pd.DataFrame()
    
    def get_block_transactions(self, start_block: int, end_block: int = None) -> pd.DataFrame:
        """Get transactions from a range of blocks"""
        try:
            if end_block is None:
                end_block = start_block + 1
                
            print(f"Fetching transactions from blocks {start_block} to {end_block-1}")
            
            all_transactions = []
            
            for block_height in range(start_block, min(end_block, start_block + 5)):
                try:
                    # Get block hash by height using BlockCypher API (more reliable for this)
                    url = f"https://api.blockcypher.com/v1/btc/main/blocks/{block_height}?limit=20"
                    block_data = self._make_request(url)
                    
                    if not block_data or 'txids' not in block_data:
                        continue
                    
                    timestamp = block_data.get('time', datetime.now().isoformat())
                    # Convert ISO timestamp to unix timestamp
                    if isinstance(timestamp, str):
                        try:
                            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                            timestamp = int(dt.timestamp())
                        except:
                            timestamp = int(time.time())
                    
                    tx_ids = block_data['txids'][:10]  # First 10 transactions
                    
                    for tx_id in tx_ids:
                        # Get transaction details
                        tx_url = f"https://api.blockcypher.com/v1/btc/main/txs/{tx_id}"
                        tx_data = self._make_request(tx_url)
                        
                        if not tx_data:
                            continue
                        
                        inputs = tx_data.get('inputs', [])
                        outputs = tx_data.get('outputs', [])
                        
                        for inp in inputs:
                            sender_addr = inp.get('addresses', [''])[0] if inp.get('addresses') else ''
                            
                            for out in outputs:
                                receiver_addr = out.get('addresses', [''])[0] if out.get('addresses') else ''
                                amount_satoshi = out.get('value', 0)
                                amount_btc = amount_satoshi / 100000000
                                
                                if (sender_addr and receiver_addr and 
                                    sender_addr != receiver_addr and 
                                    amount_btc >= 0.001):
                                    
                                    all_transactions.append({
                                        'tx_hash': tx_id,
                                        'sender': sender_addr,
                                        'receiver': receiver_addr,
                                        'amount': amount_btc,
                                        'timestamp': timestamp,
                                        'datetime': datetime.fromtimestamp(timestamp),
                                        'block_height': block_height
                                    })
                    
                    print(f"Processed block {block_height}")
                    
                except Exception as block_error:
                    print(f"Error processing block {block_height}: {block_error}")
                    continue
            
            print(f"Collected {len(all_transactions)} transactions from block range")
            return pd.DataFrame(all_transactions)
            
        except Exception as e:
            print(f"Error fetching block range transactions: {e}")
            return pd.DataFrame()
    
    def get_address_stats(self, address: str) -> Dict:
        """Get address statistics"""
        try:
            url = f"https://blockchain.info/rawaddr/{address}?limit=0"
            data = self._make_request(url)
            
            if not data:
                return {}
            
            return {
                'total_received': data.get('total_received', 0) / 100000000,
                'total_sent': data.get('total_sent', 0) / 100000000,
                'balance': data.get('final_balance', 0) / 100000000,
                'tx_count': data.get('n_tx', 0)
            }
        except Exception as e:
            print(f"Error getting address stats: {e}")
            return {}

# Data cleaning functions
def clean_transaction_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and validate transaction data"""
    if df.empty:
        return df
    
    print(f"Cleaning {len(df)} transactions...")
    original_count = len(df)
    
    # Remove duplicates
    df = df.drop_duplicates(subset=['tx_hash', 'sender', 'receiver'])
    print(f"After removing duplicates: {len(df)} transactions")
    
    # Filter valid addresses and amounts
    df = df[df['sender'].str.len() >= 26]  # Valid Bitcoin address length (more lenient)
    df = df[df['receiver'].str.len() >= 26]
    print(f"After address length filter: {len(df)} transactions")
    
    df = df[df['amount'] > 0]
    print(f"After positive amount filter: {len(df)} transactions")
    
    df = df[df['sender'] != df['receiver']]  # Remove self-transactions
    print(f"After self-transaction filter: {len(df)} transactions")
    
    # Additional validation
    df = df.dropna(subset=['amount', 'sender', 'receiver'])
    print(f"After removing NaN values: {len(df)} transactions")
    
    # Show amount statistics
    if not df.empty:
        print(f"Amount range: {df['amount'].min():.8f} to {df['amount'].max():.8f} BTC")
        print(f"Average amount: {df['amount'].mean():.8f} BTC")
    
    print(f"Cleaning complete: {original_count} -> {len(df)} transactions")
    return df.reset_index(drop=True)

def is_valid_bitcoin_address(address: str) -> bool:
    """Basic Bitcoin address validation"""
    if not address or len(address) < 26:
        return False
    
    # Check for valid starting characters
    valid_starts = ['1', '3', 'bc1', 'tb1']
    return any(address.startswith(start) for start in valid_starts)