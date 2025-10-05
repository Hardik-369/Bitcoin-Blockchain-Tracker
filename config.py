"""
Configuration file for Bitcoin Transaction Flow Mapper
"""

# Bitcoin API Configuration  
BITCOIN_API_URL = "https://blockstream.info/api"
BITCOIN_TESTNET_URL = "https://blockstream.info/testnet/api"

# Alternative Bitcoin APIs
BLOCKCHAIN_INFO_URL = "https://blockchain.info"
BLOCKCHAIR_URL = "https://api.blockchair.com/bitcoin"

# Rate limiting
API_RATE_LIMIT = 1  # requests per second (conservative for free APIs)
API_TIMEOUT = 30    # seconds

# Data processing parameters
MAX_TRANSACTIONS = 200  # Maximum transactions to fetch per request
MIN_TRANSACTION_VALUE = 0.001  # Minimum transaction value in BTC (0.001 BTC = ~$30)
MAX_BLOCKS_TO_FETCH = 5  # Maximum number of blocks to analyze

# Network graph parameters
MAX_NODES = 200  # Maximum nodes to display in network graph
EDGE_WEIGHT_THRESHOLD = 0.01  # Minimum BTC value for edge display

# ML parameters
N_CLUSTERS = 4  # Number of clusters for KMeans
OUTLIER_THRESHOLD = 2.0  # Standard deviations for outlier detection

# Bitcoin specific
SATOSHI_TO_BTC = 100000000  # Conversion factor