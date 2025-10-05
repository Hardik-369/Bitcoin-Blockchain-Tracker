"""
Data processing module for Bitcoin transaction network analysis
"""

import pandas as pd
import networkx as nx
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
from collections import defaultdict
from config import *

class TransactionNetworkProcessor:
    def __init__(self):
        self.graph = nx.DiGraph()
        self.transaction_data = pd.DataFrame()
        self.address_metrics = {}
    
    def process_transactions(self, df: pd.DataFrame) -> None:
        """
        Process transaction DataFrame and build network graph
        """
        if df.empty:
            return
            
        self.transaction_data = df.copy()
        self._build_network_graph()
        self._calculate_address_metrics()
    
    def _build_network_graph(self) -> None:
        """
        Build NetworkX graph from transaction data
        """
        self.graph.clear()
        
        for _, row in self.transaction_data.iterrows():
            sender = row['sender']
            receiver = row['receiver']
            amount = row['amount']
            timestamp = row['timestamp']
            
            # Add nodes if they don't exist
            if sender not in self.graph:
                self.graph.add_node(sender, total_sent=0, total_received=0, tx_count=0)
            if receiver not in self.graph:
                self.graph.add_node(receiver, total_sent=0, total_received=0, tx_count=0)
            
            # Update node attributes
            self.graph.nodes[sender]['total_sent'] += amount
            self.graph.nodes[sender]['tx_count'] += 1
            self.graph.nodes[receiver]['total_received'] += amount
            self.graph.nodes[receiver]['tx_count'] += 1
            
            # Add or update edge
            if self.graph.has_edge(sender, receiver):
                self.graph[sender][receiver]['weight'] += amount
                self.graph[sender][receiver]['tx_count'] += 1
                self.graph[sender][receiver]['last_timestamp'] = max(
                    self.graph[sender][receiver]['last_timestamp'], timestamp
                )
            else:
                self.graph.add_edge(
                    sender, receiver,
                    weight=amount,
                    tx_count=1,
                    first_timestamp=timestamp,
                    last_timestamp=timestamp
                )
    
    def _calculate_address_metrics(self) -> None:
        """
        Calculate comprehensive metrics for each address
        """
        self.address_metrics = {}
        
        for node in self.graph.nodes():
            node_data = self.graph.nodes[node]
            
            # Basic metrics
            total_sent = node_data.get('total_sent', 0)
            total_received = node_data.get('total_received', 0)
            tx_count = node_data.get('tx_count', 0)
            
            # Network metrics
            in_degree = self.graph.in_degree(node)
            out_degree = self.graph.out_degree(node)
            
            # Centrality metrics (computed on subgraph if too large)
            if len(self.graph.nodes()) <= MAX_NODES:
                betweenness = nx.betweenness_centrality(self.graph).get(node, 0)
                closeness = nx.closeness_centrality(self.graph).get(node, 0)
                pagerank = nx.pagerank(self.graph).get(node, 0)
            else:
                betweenness = 0
                closeness = 0
                pagerank = 0
            
            self.address_metrics[node] = {
                'total_sent': total_sent,
                'total_received': total_received,
                'balance_change': total_received - total_sent,
                'tx_count': tx_count,
                'in_degree': in_degree,
                'out_degree': out_degree,
                'total_degree': in_degree + out_degree,
                'betweenness_centrality': betweenness,
                'closeness_centrality': closeness,
                'pagerank': pagerank,
                'activity_ratio': total_sent / (total_received + 1e-10)  # Avoid division by zero
            }
    
    def get_top_addresses(self, metric: str = 'tx_count', top_n: int = 20) -> List[Tuple[str, float]]:
        """
        Get top addresses by specified metric
        """
        if not self.address_metrics:
            return []
        
        sorted_addresses = sorted(
            self.address_metrics.items(),
            key=lambda x: x[1].get(metric, 0),
            reverse=True
        )
        
        return [(addr, metrics[metric]) for addr, metrics in sorted_addresses[:top_n]]
    
    def get_network_statistics(self) -> Dict:
        """
        Get overall network statistics
        """
        if self.graph.number_of_nodes() == 0:
            return {}
        
        total_volume = sum(data['weight'] for _, _, data in self.graph.edges(data=True))
        total_transactions = len(self.transaction_data)
        unique_addresses = self.graph.number_of_nodes()
        unique_edges = self.graph.number_of_edges()
        
        # Time range
        if not self.transaction_data.empty and 'datetime' in self.transaction_data.columns:
            time_range = (
                self.transaction_data['datetime'].min(),
                self.transaction_data['datetime'].max()
            )
        else:
            time_range = (None, None)
        
        return {
            'total_volume': total_volume,
            'total_transactions': total_transactions,
            'unique_addresses': unique_addresses,
            'unique_connections': unique_edges,
            'avg_transaction_size': total_volume / max(total_transactions, 1),
            'network_density': nx.density(self.graph),
            'time_range': time_range
        }
    
    def filter_graph_by_value(self, min_value: float) -> nx.DiGraph:
        """
        Create filtered graph showing only high-value connections
        """
        filtered_graph = nx.DiGraph()
        
        for sender, receiver, data in self.graph.edges(data=True):
            if data['weight'] >= min_value:
                # Add nodes with their attributes
                if sender not in filtered_graph:
                    filtered_graph.add_node(sender, **self.graph.nodes[sender])
                if receiver not in filtered_graph:
                    filtered_graph.add_node(receiver, **self.graph.nodes[receiver])
                
                # Add edge
                filtered_graph.add_edge(sender, receiver, **data)
        
        return filtered_graph
    
    def get_time_series_data(self, frequency: str = 'H') -> pd.DataFrame:
        """
        Aggregate transaction data by time periods
        frequency: 'H' for hourly, 'D' for daily, 'W' for weekly
        """
        if self.transaction_data.empty or 'datetime' not in self.transaction_data.columns:
            return pd.DataFrame()
        
        # Remove rows with None datetime
        df_clean = self.transaction_data.dropna(subset=['datetime'])
        if df_clean.empty:
            return pd.DataFrame()
        
        # Set datetime as index and resample
        df_clean = df_clean.set_index('datetime')
        
        time_series = df_clean.resample(frequency).agg({
            'amount': ['sum', 'count', 'mean'],
            'sender': 'nunique',
            'receiver': 'nunique'
        }).round(6)
        
        # Flatten column names
        time_series.columns = ['total_volume', 'tx_count', 'avg_tx_size', 'unique_senders', 'unique_receivers']
        
        return time_series.reset_index()
    
    def detect_hub_addresses(self, threshold_percentile: float = 90) -> List[str]:
        """
        Detect hub addresses based on transaction volume and connectivity
        """
        if not self.address_metrics:
            return []
        
        # Calculate composite hub score
        hub_scores = {}
        for addr, metrics in self.address_metrics.items():
            volume_score = metrics['total_sent'] + metrics['total_received']
            connectivity_score = metrics['total_degree']
            hub_scores[addr] = volume_score * connectivity_score
        
        if not hub_scores:
            return []
        
        # Find threshold
        scores = list(hub_scores.values())
        threshold = np.percentile(scores, threshold_percentile)
        
        hubs = [addr for addr, score in hub_scores.items() if score >= threshold]
        return sorted(hubs, key=lambda x: hub_scores[x], reverse=True)
    
    def get_address_transaction_history(self, address: str) -> pd.DataFrame:
        """
        Get transaction history for a specific address
        """
        if self.transaction_data.empty:
            return pd.DataFrame()
        
        address_txs = self.transaction_data[
            (self.transaction_data['sender'] == address) | 
            (self.transaction_data['receiver'] == address)
        ].copy()
        
        if address_txs.empty:
            return pd.DataFrame()
        
        # Add direction column
        address_txs['direction'] = address_txs.apply(
            lambda row: 'sent' if row['sender'] == address else 'received', axis=1
        )
        
        return address_txs.sort_values('timestamp', ascending=False)
    
    def export_network_data(self) -> Dict[str, pd.DataFrame]:
        """
        Export network data for analysis or visualization
        """
        export_data = {}
        
        # Node data
        if self.address_metrics:
            nodes_df = pd.DataFrame.from_dict(self.address_metrics, orient='index')
            nodes_df.index.name = 'address'
            export_data['nodes'] = nodes_df.reset_index()
        
        # Edge data
        if self.graph.number_of_edges() > 0:
            edges_data = []
            for sender, receiver, data in self.graph.edges(data=True):
                edges_data.append({
                    'sender': sender,
                    'receiver': receiver,
                    **data
                })
            export_data['edges'] = pd.DataFrame(edges_data)
        
        # Transaction data
        if not self.transaction_data.empty:
            export_data['transactions'] = self.transaction_data
        
        return export_data

def aggregate_transactions_by_address_pair(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate multiple transactions between same address pairs
    """
    if df.empty:
        return df
    
    aggregated = df.groupby(['sender', 'receiver']).agg({
        'amount': 'sum',
        'tx_hash': 'count',
        'timestamp': ['min', 'max'],
        'datetime': ['min', 'max']
    }).round(6)
    
    # Flatten column names
    aggregated.columns = ['total_amount', 'tx_count', 'first_timestamp', 'last_timestamp', 
                         'first_datetime', 'last_datetime']
    
    return aggregated.reset_index()

def filter_transactions_by_time_range(df: pd.DataFrame, start_date: datetime, 
                                    end_date: datetime) -> pd.DataFrame:
    """
    Filter transactions by date range
    """
    if df.empty or 'datetime' not in df.columns:
        return df
    
    # Remove rows with None datetime
    df_clean = df.dropna(subset=['datetime'])
    
    if df_clean.empty:
        return df_clean
    
    # Filter by date range
    mask = (df_clean['datetime'] >= start_date) & (df_clean['datetime'] <= end_date)
    return df_clean[mask].reset_index(drop=True)

def calculate_flow_metrics(df: pd.DataFrame) -> Dict[str, float]:
    """
    Calculate transaction flow metrics
    """
    if df.empty:
        return {}
    
    return {
        'total_volume': df['amount'].sum(),
        'transaction_count': len(df),
        'average_transaction': df['amount'].mean(),
        'median_transaction': df['amount'].median(),
        'max_transaction': df['amount'].max(),
        'min_transaction': df['amount'].min(),
        'std_transaction': df['amount'].std(),
        'unique_senders': df['sender'].nunique(),
        'unique_receivers': df['receiver'].nunique(),
        'unique_addresses': pd.concat([df['sender'], df['receiver']]).nunique()
    }