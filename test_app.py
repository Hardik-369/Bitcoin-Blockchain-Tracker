"""
Basic test script for Bitcoin Transaction Flow Mapper
Run this to verify that all modules are working correctly
"""

import sys
import traceback

def test_imports():
    """Test that all required modules can be imported"""
    print("Testing module imports...")
    
    try:
        # Test standard library imports
        import pandas as pd
        import numpy as np
        import networkx as nx
        import plotly.graph_objects as go
        import streamlit as st
        from sklearn.cluster import KMeans
        print("✅ Standard libraries imported successfully")
        
        # Test custom modules
        from config import BITCOIN_API_URL, N_CLUSTERS
        from bitcoin_api import BitcoinAPI, is_valid_bitcoin_address
        from data_processor import TransactionNetworkProcessor
        from visualizations import BitcoinNetworkVisualizer
        from ml_analytics import BitcoinMLAnalyzer
        print("✅ Custom modules imported successfully")
        
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error during imports: {e}")
        return False

def test_bitcoin_address_validation():
    """Test Bitcoin address validation function"""
    print("\nTesting Bitcoin address validation...")
    
    try:
        from bitcoin_api import is_valid_bitcoin_address
        
        # Test valid addresses
        valid_addresses = [
            "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",  # Genesis block
            "17WFx2GQZUmh6Up2NDNCEDk3deYomdNCfk",    # Pizza address
            "bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4"  # Bech32 address
        ]
        
        for addr in valid_addresses:
            if not is_valid_bitcoin_address(addr):
                print(f"❌ Valid address failed validation: {addr}")
                return False
        
        # Test invalid addresses
        invalid_addresses = [
            "invalid_address",
            "1234567890",
            "",
            "0x742d35Cc6634C0532925a3b8D4C0b6F5C3b5e1f3"  # Ethereum address
        ]
        
        for addr in invalid_addresses:
            if is_valid_bitcoin_address(addr):
                print(f"❌ Invalid address passed validation: {addr}")
                return False
        
        print("✅ Bitcoin address validation working correctly")
        return True
    except Exception as e:
        print(f"❌ Address validation test failed: {e}")
        return False

def test_data_processor():
    """Test basic data processing functionality"""
    print("\nTesting data processor...")
    
    try:
        import pandas as pd
        from data_processor import TransactionNetworkProcessor
        
        # Create sample transaction data
        sample_data = pd.DataFrame({
            'tx_hash': ['tx1', 'tx2', 'tx3'],
            'sender': ['1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa', 
                      '17WFx2GQZUmh6Up2NDNCEDk3deYomdNCfk',
                      '1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa'],
            'receiver': ['17WFx2GQZUmh6Up2NDNCEDk3deYomdNCfk',
                        '1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2',
                        '1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2'],
            'amount': [0.1, 0.05, 0.02],
            'timestamp': [1234567890, 1234567900, 1234567910]
        })
        
        # Initialize processor and process data
        processor = TransactionNetworkProcessor()
        processor.process_transactions(sample_data)
        
        # Check that graph was created
        if processor.graph.number_of_nodes() == 0:
            print("❌ No nodes in processed graph")
            return False
        
        if processor.graph.number_of_edges() == 0:
            print("❌ No edges in processed graph")
            return False
        
        # Check address metrics
        if not processor.address_metrics:
            print("❌ No address metrics calculated")
            return False
        
        print(f"✅ Data processor working correctly ({processor.graph.number_of_nodes()} nodes, {processor.graph.number_of_edges()} edges)")
        return True
    except Exception as e:
        print(f"❌ Data processor test failed: {e}")
        traceback.print_exc()
        return False

def test_visualizer():
    """Test visualization component"""
    print("\nTesting visualizer...")
    
    try:
        import networkx as nx
        from visualizations import BitcoinNetworkVisualizer
        
        # Create simple graph
        test_graph = nx.DiGraph()
        test_graph.add_edge("A", "B", weight=0.1, tx_count=1)
        test_graph.add_node("A", total_sent=0.1, total_received=0, tx_count=1)
        test_graph.add_node("B", total_sent=0, total_received=0.1, tx_count=1)
        
        visualizer = BitcoinNetworkVisualizer()
        
        # Test network graph creation
        fig = visualizer.create_network_graph(test_graph)
        if fig is None:
            print("❌ Failed to create network graph")
            return False
        
        # Test empty chart creation
        empty_fig = visualizer._create_empty_chart("Test Chart")
        if empty_fig is None:
            print("❌ Failed to create empty chart")
            return False
        
        print("✅ Visualizer working correctly")
        return True
    except Exception as e:
        print(f"❌ Visualizer test failed: {e}")
        traceback.print_exc()
        return False

def test_ml_analyzer():
    """Test ML analytics component"""
    print("\nTesting ML analyzer...")
    
    try:
        import pandas as pd
        from data_processor import TransactionNetworkProcessor
        from ml_analytics import BitcoinMLAnalyzer
        
        # Create sample processor with data
        processor = TransactionNetworkProcessor()
        sample_data = pd.DataFrame({
            'tx_hash': ['tx1', 'tx2', 'tx3', 'tx4'],
            'sender': ['addr1', 'addr2', 'addr1', 'addr3'], 
            'receiver': ['addr2', 'addr3', 'addr3', 'addr1'],
            'amount': [0.1, 0.05, 0.02, 0.08],
            'timestamp': [1234567890, 1234567900, 1234567910, 1234567920]
        })
        processor.process_transactions(sample_data)
        
        # Test ML analyzer
        ml_analyzer = BitcoinMLAnalyzer()
        features = ml_analyzer.extract_address_features(processor)
        
        if features.empty:
            print("❌ No features extracted")
            return False
        
        # Test clustering (only if we have enough data)
        if len(features) >= 2:
            clustering_results = ml_analyzer.perform_clustering(2)
            if not clustering_results or 'clusters' not in clustering_results:
                print("❌ Clustering failed")
                return False
        
        print("✅ ML analyzer working correctly")
        return True
    except Exception as e:
        print(f"❌ ML analyzer test failed: {e}")
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("Bitcoin Transaction Flow Mapper - Component Tests")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_bitcoin_address_validation,
        test_data_processor,
        test_visualizer,
        test_ml_analyzer
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()  # Add spacing between tests
    
    print("=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The application should work correctly.")
        print("You can now run: streamlit run app.py")
    else:
        print("⚠️ Some tests failed. Please check the error messages above.")
        print("Make sure all dependencies are installed: pip install -r requirements.txt")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)