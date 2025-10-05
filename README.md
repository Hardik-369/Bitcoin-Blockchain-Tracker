# Bitcoin Transaction Flow Mapper ₿

An interactive web application for visualizing Bitcoin blockchain transactions with advanced network analysis and machine learning-powered anomaly detection.

## Features

### 🔍 Data Fetching
- **Multiple Data Sources**: 
  - Specific Bitcoin address analysis
  - Block range exploration  
  - Latest blocks monitoring
- **Public API Integration**: Uses Blockstream API for real-time Bitcoin data
- **Data Cleaning**: Automatic validation and filtering of transaction data

### 🌐 Network Visualization
- **Interactive Network Graphs**: Visualize Bitcoin addresses as nodes and transactions as edges
- **Dynamic Filtering**: Filter by transaction amounts, time ranges, and network metrics
- **Smart Layout**: Automatic graph positioning with hover details
- **Color Coding**: Visual distinction between different address types

### 📊 Analytics & Insights
- **Transaction Volume Analysis**: Top addresses by sending/receiving volume
- **Time Series Analysis**: Transaction activity patterns over time
- **Address Metrics**: Comprehensive statistics for each address
- **Flow Analysis**: Understanding money movement patterns

### 🤖 Machine Learning Features
- **Address Clustering**: KMeans clustering to identify similar address behaviors
- **Anomaly Detection**: Isolation Forest algorithm to detect suspicious addresses
- **Pattern Recognition**: Identification of potential mixing services and hubs
- **Risk Scoring**: Automated risk assessment for addresses

### 💾 Export Capabilities
- **Multiple Formats**: Export data in CSV or JSON formats
- **Comprehensive Data**: Transaction data, network analysis, and ML results
- **Easy Integration**: Compatible with external analysis tools

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup

1. **Clone or download the project files** to your desired directory

2. **Install required dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   streamlit run app.py
   ```

4. **Open your web browser** to the URL displayed in the terminal (typically http://localhost:8501)

## Usage Guide

### Getting Started

1. **Launch the application** using the command above
2. **Choose a data source** from the sidebar:
   - **Specific Address**: Analyze transactions for a particular Bitcoin address
   - **Block Range**: Explore transactions within a range of blocks
   - **Latest Blocks**: Analyze recent blockchain activity

3. **Configure filters** to refine your analysis:
   - Set minimum transaction amounts
   - Enable date range filtering
   - Adjust visualization parameters

4. **Enable ML Analytics** for advanced pattern detection and anomaly identification

5. **Click "Fetch & Analyze Data"** to begin the analysis

### Example Bitcoin Addresses

Try these well-known addresses for demonstration:

- **Genesis Block Address**: `1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa`
- **Bitcoin Pizza Address**: `17WFx2GQZUmh6Up2NDNCEDk3deYomdNCfk`
- **Large Exchange Address**: `34xp4vRoCGJym3xR7yCVPFHoCNxv4Twseo`

### Understanding the Visualizations

#### Network Graph
- **Nodes**: Bitcoin addresses (size indicates transaction volume)
- **Edges**: Transaction flows (thickness indicates volume)
- **Colors**: 
  - Red: Anomalous/highlighted addresses
  - Blue: Primarily sending addresses
  - Green: Primarily receiving addresses

#### Charts and Analytics
- **Volume Charts**: Show top addresses by transaction volume
- **Time Series**: Display activity patterns over time
- **Scatter Plot**: Relationship between sent and received amounts
- **Distribution**: Histogram of transaction amounts

#### ML Analytics
- **Clusters**: Groups of addresses with similar behavior patterns
- **Anomalies**: Addresses with unusual transaction patterns
- **Suspicious Patterns**: Potential mixing services, hubs, or automated systems

## Configuration

### API Settings
Edit `config.py` to modify:
- API rate limiting parameters
- Data processing thresholds
- Network visualization limits
- ML algorithm parameters

### Key Parameters
```python
# Data limits
MAX_TRANSACTIONS = 500
MIN_TRANSACTION_VALUE = 0.001  # BTC

# Network visualization
MAX_NODES = 200
EDGE_WEIGHT_THRESHOLD = 0.01

# ML parameters
N_CLUSTERS = 4
OUTLIER_THRESHOLD = 2.0
```

## Project Structure

```
Bitcoin Transaction Tracker/
├── app.py                 # Main Streamlit application
├── config.py              # Configuration settings
├── bitcoin_api.py         # Bitcoin API integration
├── data_processor.py      # Network analysis and data processing
├── visualizations.py      # Plotly visualization components
├── ml_analytics.py        # Machine learning algorithms
├── requirements.txt       # Python dependencies
└── README.md             # This documentation
```

## Technical Details

### Data Pipeline
1. **API Fetching**: Retrieves transaction data from Blockstream API
2. **Data Cleaning**: Validates addresses and removes duplicates
3. **Network Construction**: Builds directed graph from transaction flows
4. **Feature Engineering**: Extracts relevant metrics for each address
5. **ML Analysis**: Applies clustering and anomaly detection
6. **Visualization**: Renders interactive charts and graphs

### Algorithms Used
- **NetworkX**: Graph construction and centrality metrics
- **KMeans Clustering**: Address behavior segmentation
- **Isolation Forest**: Anomaly detection
- **Plotly**: Interactive visualizations
- **Pandas**: Data manipulation and analysis

### Performance Considerations
- API rate limiting to respect service limits
- Data sampling for large datasets
- Efficient graph algorithms for network analysis
- Caching of processed results in session state

## Limitations

- **API Rate Limits**: Free APIs have request limitations
- **Data Scope**: Limited to Bitcoin blockchain only
- **Real-time Updates**: Data is fetched on-demand, not live
- **Scalability**: Large address networks may impact performance

## Troubleshooting

### Common Issues

**"No transaction data found"**
- Check if the Bitcoin address is valid and has transaction history
- Ensure the block range contains transactions above the minimum threshold
- Verify network connectivity

**"API request failed"**
- API servers may be temporarily unavailable
- Rate limiting may be in effect - wait a few seconds and retry
- Check your internet connection

**"Memory error" or slow performance**
- Reduce the number of transactions being analyzed
- Increase minimum transaction amount threshold
- Decrease the block range being analyzed

### Performance Tips
- Start with smaller datasets for initial exploration
- Use address-specific analysis for focused investigations
- Enable ML analytics only when needed for large datasets
- Adjust visualization parameters to reduce complexity

## Future Enhancements

Potential improvements and extensions:

- **Multi-blockchain Support**: Ethereum, Litecoin, etc.
- **Real-time Monitoring**: Live transaction feeds
- **Advanced ML Models**: Deep learning for pattern recognition
- **API Integration**: Additional data sources and services
- **Database Storage**: Persistent data storage and caching
- **Alert System**: Notification for suspicious activities

## Contributing

This is an educational and research project. Feel free to:
- Report issues or bugs
- Suggest new features
- Improve the code structure
- Add support for additional cryptocurrencies

## License

This project is provided for educational and research purposes. Please ensure compliance with relevant terms of service when using public APIs.

## Disclaimer

This tool is intended for educational and research purposes only. It should not be used for:
- Financial advice or investment decisions
- Law enforcement without proper authorization
- Privacy violation or unauthorized surveillance
- Any illegal activities

Always respect privacy and comply with applicable laws and regulations when analyzing blockchain data.