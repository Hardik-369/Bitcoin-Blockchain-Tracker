"""
Bitcoin Transaction Flow Mapper - Streamlit Application
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
import io
import json

# Import custom modules
from bitcoin_api import RealBitcoinAPI, clean_transaction_data, is_valid_bitcoin_address
from data_processor import TransactionNetworkProcessor, filter_transactions_by_time_range, calculate_flow_metrics
from visualizations import BitcoinNetworkVisualizer, create_network_summary_stats
from ml_analytics import BitcoinMLAnalyzer, create_ml_summary
from config import *

# Page configuration
st.set_page_config(
    page_title="Bitcoin Transaction Flow Mapper",
    page_icon="₿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'transaction_data' not in st.session_state:
    st.session_state.transaction_data = pd.DataFrame()
if 'processor' not in st.session_state:
    st.session_state.processor = TransactionNetworkProcessor()
if 'visualizer' not in st.session_state:
    st.session_state.visualizer = BitcoinNetworkVisualizer()
if 'ml_analyzer' not in st.session_state:
    st.session_state.ml_analyzer = BitcoinMLAnalyzer()

def main():
    """Main application function"""
    
    # Title and description
    st.title("₿ Bitcoin Transaction Flow Mapper")
    st.markdown("""
    **Interactive Bitcoin blockchain transaction network visualizer with ML-powered analytics**
    
    Explore Bitcoin transaction flows, identify patterns, and detect anomalies using network analysis and machine learning.
    """)
    
    # Sidebar controls - Simplified to 3 main inputs
    with st.sidebar:
        st.header("⚙️ Bitcoin Transaction Analyzer")
        
        # Input 1: Data source selection
        data_source = st.selectbox(
            "📊 Data Source",
            ["Latest Blocks", "Specific Address", "Block Range"],
            help="Choose how to fetch Bitcoin transaction data"
        )
        
        # Input 2: Main parameter (changes based on data source)
        if data_source == "Specific Address":
            main_input = st.text_input(
                "🏠 Bitcoin Address",
                help="Enter a valid Bitcoin address",
                placeholder="e.g., 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"
            )
        elif data_source == "Block Range":
            main_input = st.number_input("📦 Start Block Height", min_value=0, value=870000, step=1)
        else:  # Latest Blocks
            main_input = st.slider("🔢 Number of Latest Blocks", 1, 10, 3)
        
        # Input 3: Analysis mode
        analysis_mode = st.selectbox(
            "🔍 Analysis Mode",
            ["Standard Analysis", "ML Enhanced", "Quick Overview"],
            help="Choose the depth of analysis"
        )
        
        # Fetch data button
        st.markdown("---")
        fetch_button = st.button("🚀 Start Analysis", type="primary", use_container_width=True)
        
        # Set backend parameters based on selections
        if data_source == "Specific Address":
            address_input = main_input
            tx_limit = 100 if analysis_mode == "ML Enhanced" else 50
        elif data_source == "Block Range":
            start_block = main_input
            end_block = start_block + (10 if analysis_mode == "ML Enhanced" else 5)
        else:  # Latest Blocks
            num_blocks = main_input
        
        # Backend settings (not shown to user)
        min_amount = MIN_TRANSACTION_VALUE
        enable_date_filter = False
        min_edge_weight = EDGE_WEIGHT_THRESHOLD
        enable_ml = analysis_mode == "ML Enhanced"
        num_clusters = N_CLUSTERS
        contamination = 0.1
        
        # Show current settings in expander
        with st.expander("ℹ️ Current Settings"):
            st.write(f"**Min Transaction**: {min_amount} BTC")
            st.write(f"**ML Analysis**: {'✅' if enable_ml else '❌'}")
            if analysis_mode == "Quick Overview":
                st.write("**Mode**: Fast analysis with basic visualizations")
            elif analysis_mode == "ML Enhanced":
                st.write("**Mode**: Deep analysis with anomaly detection")
            else:
                st.write("**Mode**: Standard network analysis")
    
    # Main content area
    if fetch_button:
        with st.spinner("Fetching and analyzing Bitcoin transaction data..."):
            success = fetch_and_process_data(data_source, locals())
            
        if success:
            st.success("Data fetched and analyzed successfully!")
        else:
            st.error("Failed to fetch data. Please check your inputs and try again.")
            return
    
    # Display results if data is available
    if not st.session_state.transaction_data.empty:
        display_dashboard()
    else:
        # Welcome interface
        st.markdown("""
        ## 👋 Welcome to Bitcoin Transaction Flow Mapper
        
        This tool helps you visualize and analyze Bitcoin blockchain transactions through interactive network graphs and machine learning insights.
        """)
        
        # Quick start guide
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            ### 🚀 Quick Start
            1. Choose your data source
            2. Enter the required parameter
            3. Select analysis mode
            4. Click "Start Analysis"
            """)
        
        with col2:
            st.markdown("""
            ### 📊 What You'll Get
            - Interactive network graphs
            - Transaction flow analysis  
            - Top addresses by volume
            - ML-powered anomaly detection
            """)
        
        with col3:
            st.markdown("""
            ### 📝 Example Addresses
            **Genesis Block:**
            `1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa`
            
            **Bitcoin Pizza:**  
            `17WFx2GQZUmh6Up2NDNCEDk3deYomdNCfk`
            """)
        
        # Status indicator
        st.info("⚙️ Configure your analysis settings in the sidebar and click 'Start Analysis' to begin.")

def fetch_and_process_data(data_source: str, local_vars: dict) -> bool:
    """Fetch and process real Bitcoin transaction data"""
    try:
        api = RealBitcoinAPI()
        
        # Show progress
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Fetch data based on source
        status_text.text('Fetching transaction data...')
        progress_bar.progress(10)
        
        if data_source == "Specific Address":
            address = local_vars['address_input'].strip()
            if not address or not is_valid_bitcoin_address(address):
                st.error("Please enter a valid Bitcoin address.")
                return False
            
            tx_limit = local_vars.get('tx_limit', 50)
            status_text.text(f'Fetching transactions for address: {address[:20]}...')
            tx_data = api.get_address_transactions(address, tx_limit)
            
        elif data_source == "Block Range":
            start = local_vars['start_block']
            end = local_vars['end_block']
            if end <= start:
                st.error("End block must be greater than start block.")
                return False
            
            status_text.text(f'Fetching blocks {start} to {end}...')
            progress_bar.progress(20)
            tx_data = api.get_block_transactions(start, end)
            
        else:  # Latest Blocks
            num_blocks = local_vars.get('num_blocks', 3)
            status_text.text(f'Fetching latest {num_blocks} blocks...')
            tx_data = api.get_latest_blocks(num_blocks)
        
        progress_bar.progress(40)
        
        if tx_data.empty:
            st.error("❌ No Bitcoin transaction data found for the specified criteria.")
            st.error("This could be due to:")
            st.error("• Network connectivity issues")
            st.error("• API rate limiting (please wait a moment and try again)")
            st.error("• No transactions in the specified time period or address")
            st.error("• Invalid Bitcoin address format")
            
            st.info("💡 **Suggestions:**")
            st.info("• Try the 'Latest Blocks' option for recent transactions")
            st.info("• Use a well-known address like: `1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa`")
            st.info("• Wait 30 seconds and try again to avoid rate limiting")
            return False
        
        # Clean and filter data
        status_text.text('Cleaning and filtering data...')
        progress_bar.progress(50)
        tx_data = clean_transaction_data(tx_data)
        
        # Apply amount filter
        min_amount = local_vars.get('min_amount', MIN_TRANSACTION_VALUE)
        tx_data = tx_data[tx_data['amount'] >= min_amount]
        
        # Apply date filter if enabled
        if local_vars.get('enable_date_filter', False):
            start_datetime = datetime.combine(local_vars['start_date'], datetime.min.time())
            end_datetime = datetime.combine(local_vars['end_date'], datetime.max.time())
            tx_data = filter_transactions_by_time_range(tx_data, start_datetime, end_datetime)
        
        if tx_data.empty:
            st.error("No transactions remain after applying filters.")
            return False
        
        # Store data in session state
        status_text.text('Building transaction network...')
        progress_bar.progress(60)
        st.session_state.transaction_data = tx_data
        
        # Process data
        st.session_state.processor.process_transactions(tx_data)
        progress_bar.progress(70)
        
        # Run ML analysis if enabled
        if local_vars.get('enable_ml', False):
            status_text.text('Running ML analysis...')
            progress_bar.progress(80)
            analyzer = st.session_state.ml_analyzer
            analyzer.extract_address_features(st.session_state.processor)
            
            if not analyzer.address_features.empty:
                clustering_results = analyzer.perform_clustering(local_vars.get('num_clusters', N_CLUSTERS))
                anomaly_results = analyzer.detect_anomalies(local_vars.get('contamination', 0.1))
                suspicious_patterns = analyzer.identify_suspicious_patterns(st.session_state.processor)
                
                # Store ML results
                st.session_state.clustering_results = clustering_results
                st.session_state.anomaly_results = anomaly_results
                st.session_state.suspicious_patterns = suspicious_patterns
        
        # Complete
        status_text.text('Analysis complete!')
        progress_bar.progress(100)
        
        # Clear progress indicators after a moment
        import time
        time.sleep(1)
        progress_bar.empty()
        status_text.empty()
        
        return True
        
    except Exception as e:
        st.error(f"Error during analysis: {str(e)}")
        st.error("Please try again or select a different data source.")
        return False

def display_dashboard():
    """Display the main dashboard with visualizations and analytics"""
    
    processor = st.session_state.processor
    visualizer = st.session_state.visualizer
    tx_data = st.session_state.transaction_data
    
    # Debug information
    print(f"Dashboard: Processing {len(tx_data)} transactions")
    if not tx_data.empty:
        print(f"Transaction columns: {list(tx_data.columns)}")
        print(f"Amount column data: {tx_data['amount'].describe()}")
    
    # Network Statistics
    st.header("📊 Network Overview")
    
    # Summary metrics
    network_stats = create_network_summary_stats(processor)
    
    if network_stats:
        cols = st.columns(len(network_stats))
        for i, (metric, value) in enumerate(network_stats.items()):
            with cols[i]:
                st.metric(metric, value)
    
    # Main network visualization
    st.header("🌐 Transaction Network Graph")
    
    highlight_addresses = []
    
    # Add ML highlighting if available
    if hasattr(st.session_state, 'anomaly_results') and st.session_state.anomaly_results:
        highlight_addresses.extend(st.session_state.anomaly_results.get('anomalies', [])[:10])
    
    # Network graph
    min_edge_weight = st.sidebar.number_input(
        "Minimum Edge Weight (BTC)",
        min_value=0.0,
        value=EDGE_WEIGHT_THRESHOLD,
        step=0.01,
        format="%.6f",
        key="edge_weight_main"
    )
    
    network_fig = visualizer.create_network_graph(
        processor.graph, 
        highlight_addresses=highlight_addresses,
        min_edge_weight=min_edge_weight if min_edge_weight > 0 else None
    )
    st.plotly_chart(network_fig, use_container_width=True)
    
    # Additional visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Top Addresses by Volume")
        top_addresses = processor.get_top_addresses('total_sent', 15)
        if top_addresses:
            volume_chart = visualizer.create_address_volume_chart(
                top_addresses, 
                "Top Sending Addresses"
            )
            st.plotly_chart(volume_chart, use_container_width=True)
    
    with col2:
        st.subheader("📊 Address Metrics Analysis")
        scatter_fig = visualizer.create_address_metrics_scatter(processor)
        st.plotly_chart(scatter_fig, use_container_width=True)
    
    # Time series analysis
    if 'datetime' in tx_data.columns:
        st.subheader("⏰ Transaction Activity Over Time")
        time_series_data = processor.get_time_series_data('H')  # Hourly aggregation
        if not time_series_data.empty:
            time_fig = visualizer.create_time_series_chart(time_series_data)
            st.plotly_chart(time_fig, use_container_width=True)
    
    # Transaction distribution
    st.subheader("💰 Transaction Amount Distribution")
    
    if not tx_data.empty:
        # Quick stats display
        col1, col2, col3, col4 = st.columns(4)
        amounts = tx_data['amount'].dropna()
        amounts = amounts[amounts > 0]
        
        with col1:
            st.metric("Total Transactions", f"{len(amounts):,}")
        with col2:
            st.metric("Average Amount", f"{amounts.mean():.4f} BTC")
        with col3:
            st.metric("Total Volume", f"{amounts.sum():.4f} BTC")
        with col4:
            st.metric("USD Value (≈)", f"${amounts.sum() * 43000:,.0f}")
    
    dist_fig = visualizer.create_transaction_distribution_chart(tx_data)
    st.plotly_chart(dist_fig, use_container_width=True)
    
    # ML Analytics Results
    if hasattr(st.session_state, 'clustering_results'):
        display_ml_analytics()
    
    # Data exploration section
    display_data_exploration()

def display_ml_analytics():
    """Display ML analytics results"""
    st.header("🤖 ML Analytics & Anomaly Detection")
    
    clustering = st.session_state.clustering_results
    anomalies = st.session_state.anomaly_results
    suspicious = st.session_state.suspicious_patterns
    
    # ML Summary
    ml_summary = create_ml_summary(clustering, anomalies, suspicious)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Clusters Identified", 
            ml_summary.get('clustering', {}).get('num_clusters', 0)
        )
    
    with col2:
        st.metric(
            "Anomalous Addresses", 
            ml_summary.get('anomalies', {}).get('num_anomalies', 0)
        )
    
    with col3:
        st.metric(
            "Hub Addresses", 
            ml_summary.get('suspicious_patterns', {}).get('hub_addresses_count', 0)
        )
    
    # Detailed ML results
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 Address Clusters")
        if clustering and 'analysis' in clustering:
            for cluster_id, analysis in clustering['analysis'].items():
                with st.expander(f"Cluster {cluster_id} ({analysis['size']} addresses)"):
                    st.write(f"**Characteristics**: {analysis['characteristics']}")
                    st.write(f"**Average Volume**: {analysis['avg_total_sent'] + analysis['avg_total_received']:.6f} BTC")
                    st.write(f"**Average Transactions**: {analysis['avg_tx_count']:.1f}")
                    st.write(f"**Average Connections**: {analysis['avg_degree']:.1f}")
    
    with col2:
        st.subheader("⚠️ Suspicious Patterns")
        if suspicious:
            for pattern_type, addresses in suspicious.items():
                if addresses:
                    with st.expander(f"{pattern_type.replace('_', ' ').title()} ({len(addresses)} addresses)"):
                        for addr in addresses[:10]:  # Show first 10
                            st.code(addr)
                        if len(addresses) > 10:
                            st.write(f"... and {len(addresses) - 10} more")
    
    # Anomaly details
    if anomalies and anomalies.get('anomalies'):
        st.subheader("🚨 Anomalous Addresses")
        anomaly_df = pd.DataFrame({
            'Address': anomalies['anomalies'][:20],  # Top 20
            'Anomaly Score': [anomalies['scores'].get(addr, 0) for addr in anomalies['anomalies'][:20]]
        })
        st.dataframe(anomaly_df, use_container_width=True)

def display_data_exploration():
    """Display data exploration tools"""
    st.header("🔍 Data Exploration")
    
    tx_data = st.session_state.transaction_data
    processor = st.session_state.processor
    
    # Address lookup
    with st.expander("🔎 Address Lookup"):
        lookup_address = st.text_input("Enter address to analyze:", key="lookup_addr")
        if lookup_address and lookup_address in processor.address_metrics:
            metrics = processor.address_metrics[lookup_address]
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Sent", f"{metrics['total_sent']:.6f} BTC")
                st.metric("Total Received", f"{metrics['total_received']:.6f} BTC")
            with col2:
                st.metric("Transaction Count", metrics['tx_count'])
                st.metric("Connections", metrics['total_degree'])
            with col3:
                st.metric("Balance Change", f"{metrics['balance_change']:.6f} BTC")
                if hasattr(st.session_state, 'clustering_results'):
                    cluster_id = st.session_state.clustering_results['clusters'].get(lookup_address, 'N/A')
                    st.metric("Cluster", cluster_id)
            
            # Transaction history
            addr_history = processor.get_address_transaction_history(lookup_address)
            if not addr_history.empty:
                st.subheader("Recent Transactions")
                display_cols = ['tx_hash', 'direction', 'amount', 'datetime']
                available_cols = [col for col in display_cols if col in addr_history.columns]
                st.dataframe(addr_history[available_cols].head(10), use_container_width=True)
    
    # Raw data view
    with st.expander("📋 Raw Transaction Data"):
        st.dataframe(tx_data.head(100), use_container_width=True)
    
    # Export functionality
    st.subheader("💾 Export Data")
    export_format = st.selectbox("Export Format", ["CSV", "JSON"])
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Export Transaction Data"):
            export_transactions(tx_data, export_format)
    
    with col2:
        if st.button("Export Network Data"):
            export_network_data(processor, export_format)
    
    with col3:
        if hasattr(st.session_state, 'clustering_results') and st.button("Export ML Results"):
            export_ml_results(st.session_state.ml_analyzer, export_format)

def export_transactions(tx_data: pd.DataFrame, format_type: str):
    """Export transaction data"""
    if format_type == "CSV":
        csv_buffer = io.StringIO()
        tx_data.to_csv(csv_buffer, index=False)
        st.download_button(
            label="Download Transaction Data CSV",
            data=csv_buffer.getvalue(),
            file_name=f"bitcoin_transactions_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv"
        )
    else:  # JSON
        json_str = tx_data.to_json(orient='records', date_format='iso')
        st.download_button(
            label="Download Transaction Data JSON",
            data=json_str,
            file_name=f"bitcoin_transactions_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
            mime="application/json"
        )

def export_network_data(processor: TransactionNetworkProcessor, format_type: str):
    """Export network analysis data"""
    network_data = processor.export_network_data()
    
    if format_type == "CSV":
        # Export as multiple CSV files in a zip
        import zipfile
        zip_buffer = io.BytesIO()
        
        with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
            for data_type, df in network_data.items():
                if not df.empty:
                    csv_buffer = io.StringIO()
                    df.to_csv(csv_buffer, index=False)
                    zip_file.writestr(f"{data_type}.csv", csv_buffer.getvalue())
        
        st.download_button(
            label="Download Network Data ZIP",
            data=zip_buffer.getvalue(),
            file_name=f"bitcoin_network_{datetime.now().strftime('%Y%m%d_%H%M')}.zip",
            mime="application/zip"
        )
    else:  # JSON
        json_data = {}
        for data_type, df in network_data.items():
            if not df.empty:
                json_data[data_type] = df.to_dict(orient='records')
        
        json_str = json.dumps(json_data, indent=2, default=str)
        st.download_button(
            label="Download Network Data JSON",
            data=json_str,
            file_name=f"bitcoin_network_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
            mime="application/json"
        )

def export_ml_results(ml_analyzer: BitcoinMLAnalyzer, format_type: str):
    """Export ML analysis results"""
    if hasattr(st.session_state, 'clustering_results') and hasattr(st.session_state, 'anomaly_results'):
        ml_data = ml_analyzer.export_ml_results(
            st.session_state.clustering_results,
            st.session_state.anomaly_results
        )
        
        if format_type == "CSV":
            csv_buffer = io.StringIO()
            ml_data.to_csv(csv_buffer, index=False)
            st.download_button(
                label="Download ML Results CSV",
                data=csv_buffer.getvalue(),
                file_name=f"bitcoin_ml_analysis_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv"
            )
        else:  # JSON
            json_str = ml_data.to_json(orient='records')
            st.download_button(
                label="Download ML Results JSON",
                data=json_str,
                file_name=f"bitcoin_ml_analysis_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                mime="application/json"
            )

if __name__ == "__main__":
    main()