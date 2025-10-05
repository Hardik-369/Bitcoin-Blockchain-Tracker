"""
Machine Learning analytics for Bitcoin transaction pattern analysis and anomaly detection
"""

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.ensemble import IsolationForest
from sklearn.decomposition import PCA
from typing import Dict, List, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')
from config import *

class BitcoinMLAnalyzer:
    def __init__(self):
        self.scaler = StandardScaler()
        self.kmeans = None
        self.isolation_forest = None
        self.feature_columns = []
        self.address_features = pd.DataFrame()
        
    def extract_address_features(self, processor) -> pd.DataFrame:
        """
        Extract features for each address from transaction network data
        """
        if not processor.address_metrics:
            return pd.DataFrame()
        
        # Convert address metrics to DataFrame
        features_df = pd.DataFrame.from_dict(processor.address_metrics, orient='index')
        
        # Add additional derived features
        features_df['volume_ratio'] = features_df['total_sent'] / (features_df['total_received'] + 1e-10)
        features_df['avg_tx_sent'] = features_df['total_sent'] / (features_df['out_degree'] + 1e-10)
        features_df['avg_tx_received'] = features_df['total_received'] / (features_df['in_degree'] + 1e-10)
        features_df['degree_ratio'] = features_df['out_degree'] / (features_df['in_degree'] + 1e-10)
        
        # Calculate temporal features if transaction data is available
        if not processor.transaction_data.empty:
            temporal_features = self._calculate_temporal_features(processor.transaction_data)
            features_df = features_df.join(temporal_features, how='left')
        
        # Fill NaN values
        features_df = features_df.fillna(0)
        
        # Select relevant features for ML
        self.feature_columns = [
            'total_sent', 'total_received', 'tx_count', 'in_degree', 'out_degree',
            'betweenness_centrality', 'closeness_centrality', 'pagerank',
            'volume_ratio', 'avg_tx_sent', 'avg_tx_received', 'degree_ratio'
        ]
        
        # Add temporal features if available
        temporal_cols = [col for col in features_df.columns if col.startswith('temporal_')]
        self.feature_columns.extend(temporal_cols)
        
        # Filter to available columns
        available_cols = [col for col in self.feature_columns if col in features_df.columns]
        self.feature_columns = available_cols
        
        self.address_features = features_df[self.feature_columns].copy()
        return self.address_features
    
    def _calculate_temporal_features(self, transaction_df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate temporal features for addresses
        """
        if transaction_df.empty or 'datetime' not in transaction_df.columns:
            return pd.DataFrame()
        
        # Remove rows with None datetime
        df_clean = transaction_df.dropna(subset=['datetime'])
        if df_clean.empty:
            return pd.DataFrame()
        
        temporal_features = {}
        
        # Group by address (both sender and receiver)
        all_addresses = set(df_clean['sender'].unique()) | set(df_clean['receiver'].unique())
        
        for address in all_addresses:
            address_txs = df_clean[
                (df_clean['sender'] == address) | (df_clean['receiver'] == address)
            ]
            
            if address_txs.empty:
                continue
            
            timestamps = address_txs['datetime']
            
            # Calculate temporal features
            time_span = (timestamps.max() - timestamps.min()).total_seconds() / 3600  # hours
            tx_frequency = len(address_txs) / max(time_span, 1)  # transactions per hour
            
            # Activity pattern (hour of day)
            hours = address_txs['datetime'].dt.hour
            hour_std = hours.std() if len(hours) > 1 else 0
            
            temporal_features[address] = {
                'temporal_time_span_hours': time_span,
                'temporal_tx_frequency': tx_frequency,
                'temporal_hour_std': hour_std,
                'temporal_unique_days': address_txs['datetime'].dt.date.nunique()
            }
        
        return pd.DataFrame.from_dict(temporal_features, orient='index')
    
    def perform_clustering(self, n_clusters: int = None) -> Dict[str, any]:
        """
        Perform KMeans clustering on address features
        """
        if self.address_features.empty:
            return {'clusters': {}, 'cluster_centers': [], 'labels': []}
        
        n_clusters = n_clusters or N_CLUSTERS
        n_clusters = min(n_clusters, len(self.address_features))
        
        # Scale features
        features_scaled = self.scaler.fit_transform(self.address_features)
        
        # Perform KMeans clustering
        self.kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        cluster_labels = self.kmeans.fit_predict(features_scaled)
        
        # Create cluster assignments
        addresses = self.address_features.index.tolist()
        cluster_assignments = dict(zip(addresses, cluster_labels))
        
        # Analyze clusters
        cluster_analysis = self._analyze_clusters(cluster_labels)
        
        return {
            'clusters': cluster_assignments,
            'cluster_centers': self.kmeans.cluster_centers_,
            'labels': cluster_labels,
            'analysis': cluster_analysis,
            'n_clusters': n_clusters
        }
    
    def _analyze_clusters(self, labels: np.ndarray) -> Dict[int, Dict]:
        """
        Analyze characteristics of each cluster
        """
        cluster_analysis = {}
        
        for cluster_id in np.unique(labels):
            cluster_mask = labels == cluster_id
            cluster_data = self.address_features[cluster_mask]
            
            if cluster_data.empty:
                continue
            
            analysis = {
                'size': int(cluster_mask.sum()),
                'avg_total_sent': float(cluster_data['total_sent'].mean()),
                'avg_total_received': float(cluster_data['total_received'].mean()),
                'avg_tx_count': float(cluster_data['tx_count'].mean()),
                'avg_degree': float((cluster_data['in_degree'] + cluster_data['out_degree']).mean()),
                'characteristics': self._identify_cluster_characteristics(cluster_data)
            }
            
            cluster_analysis[int(cluster_id)] = analysis
        
        return cluster_analysis
    
    def _identify_cluster_characteristics(self, cluster_data: pd.DataFrame) -> str:
        """
        Identify the main characteristics of a cluster
        """
        avg_sent = cluster_data['total_sent'].mean()
        avg_received = cluster_data['total_received'].mean()
        avg_degree = (cluster_data['in_degree'] + cluster_data['out_degree']).mean()
        avg_tx_count = cluster_data['tx_count'].mean()
        
        characteristics = []
        
        # Volume characteristics
        if avg_sent + avg_received > 10:  # High volume threshold
            characteristics.append("High Volume")
        elif avg_sent + avg_received < 0.1:
            characteristics.append("Low Volume")
        
        # Activity characteristics  
        if avg_tx_count > 50:
            characteristics.append("High Activity")
        elif avg_tx_count < 5:
            characteristics.append("Low Activity")
        
        # Network characteristics
        if avg_degree > 20:
            characteristics.append("Hub/Exchange")
        elif avg_degree < 3:
            characteristics.append("Simple User")
        
        # Behavioral characteristics
        if avg_sent > avg_received * 2:
            characteristics.append("Primarily Sender")
        elif avg_received > avg_sent * 2:
            characteristics.append("Primarily Receiver")
        else:
            characteristics.append("Balanced Activity")
        
        return ", ".join(characteristics) if characteristics else "Standard User"
    
    def detect_anomalies(self, contamination: float = 0.1) -> Dict[str, any]:
        """
        Detect anomalous addresses using Isolation Forest
        """
        if self.address_features.empty:
            return {'anomalies': [], 'scores': {}, 'threshold': 0}
        
        # Scale features
        features_scaled = self.scaler.fit_transform(self.address_features)
        
        # Fit Isolation Forest
        self.isolation_forest = IsolationForest(
            contamination=contamination,
            random_state=42,
            n_estimators=100
        )
        
        # Predict anomalies (-1 for anomaly, 1 for normal)
        anomaly_labels = self.isolation_forest.fit_predict(features_scaled)
        
        # Get anomaly scores (more negative = more anomalous)
        anomaly_scores = self.isolation_forest.score_samples(features_scaled)
        
        # Get addresses and their scores
        addresses = self.address_features.index.tolist()
        anomaly_dict = dict(zip(addresses, anomaly_labels))
        score_dict = dict(zip(addresses, anomaly_scores))
        
        # Get anomalous addresses
        anomalous_addresses = [addr for addr, label in anomaly_dict.items() if label == -1]
        
        # Calculate threshold
        threshold = np.percentile(anomaly_scores, contamination * 100)
        
        return {
            'anomalies': anomalous_addresses,
            'scores': score_dict,
            'labels': anomaly_dict,
            'threshold': threshold,
            'contamination': contamination
        }
    
    def identify_suspicious_patterns(self, processor) -> Dict[str, List[str]]:
        """
        Identify potentially suspicious transaction patterns
        """
        suspicious_patterns = {
            'high_frequency': [],
            'unusual_amounts': [],
            'hub_addresses': [],
            'mixing_patterns': []
        }
        
        if not processor.address_metrics:
            return suspicious_patterns
        
        # High frequency trading patterns
        for addr, metrics in processor.address_metrics.items():
            tx_count = metrics['tx_count']
            total_degree = metrics['total_degree']
            
            # High frequency addresses
            if tx_count > 100 and total_degree > 50:
                suspicious_patterns['high_frequency'].append(addr)
            
            # Hub addresses (potential exchanges or mixers)
            if total_degree > 100 or metrics['betweenness_centrality'] > 0.1:
                suspicious_patterns['hub_addresses'].append(addr)
        
        # Unusual amount patterns
        if not processor.transaction_data.empty:
            amounts = processor.transaction_data['amount']
            amount_mean = amounts.mean()
            amount_std = amounts.std()
            
            # Find addresses with consistently unusual amounts
            for addr in processor.address_metrics.keys():
                addr_txs = processor.get_address_transaction_history(addr)
                if not addr_txs.empty:
                    addr_amounts = addr_txs['amount']
                    
                    # Check for round number patterns (potential automated/mixing)
                    round_numbers = addr_amounts.apply(lambda x: x == round(x, 2))
                    if round_numbers.mean() > 0.8 and len(addr_amounts) > 10:
                        suspicious_patterns['mixing_patterns'].append(addr)
                    
                    # Check for unusually large amounts
                    unusual_amounts = addr_amounts > (amount_mean + 3 * amount_std)
                    if unusual_amounts.any():
                        suspicious_patterns['unusual_amounts'].append(addr)
        
        return suspicious_patterns
    
    def generate_risk_scores(self) -> Dict[str, float]:
        """
        Generate risk scores for addresses based on multiple factors
        """
        if self.address_features.empty:
            return {}
        
        risk_scores = {}
        
        for address in self.address_features.index:
            features = self.address_features.loc[address]
            
            # Initialize risk score
            risk = 0.0
            
            # Volume-based risk
            total_volume = features['total_sent'] + features['total_received']
            if total_volume > 100:  # High volume addresses
                risk += 0.3
            
            # Connectivity-based risk
            total_degree = features['in_degree'] + features['out_degree']
            if total_degree > 50:  # Hub addresses
                risk += 0.2
            
            # Activity pattern risk
            if features['tx_count'] > 100:  # High frequency
                risk += 0.2
            
            # Behavioral risk
            volume_ratio = features.get('volume_ratio', 1)
            if volume_ratio > 10 or volume_ratio < 0.1:  # Extreme ratios
                risk += 0.2
            
            # Centrality-based risk
            if features['betweenness_centrality'] > 0.05:
                risk += 0.1
            
            # Normalize risk score to 0-1 range
            risk_scores[address] = min(1.0, risk)
        
        return risk_scores
    
    def get_feature_importance(self) -> Dict[str, float]:
        """
        Get feature importance from clustering analysis
        """
        if self.kmeans is None or self.address_features.empty:
            return {}
        
        # Calculate variance of cluster centers for each feature
        centers = self.kmeans.cluster_centers_
        feature_variance = np.var(centers, axis=0)
        
        # Normalize to get importance scores
        total_variance = np.sum(feature_variance)
        importance_scores = feature_variance / (total_variance + 1e-10)
        
        return dict(zip(self.feature_columns, importance_scores))
    
    def export_ml_results(self, clustering_results: Dict, anomaly_results: Dict) -> pd.DataFrame:
        """
        Export ML analysis results to DataFrame
        """
        if self.address_features.empty:
            return pd.DataFrame()
        
        results_df = self.address_features.copy()
        
        # Add cluster information
        if clustering_results and 'clusters' in clustering_results:
            cluster_map = clustering_results['clusters']
            results_df['cluster'] = results_df.index.map(cluster_map)
        
        # Add anomaly information
        if anomaly_results and 'labels' in anomaly_results:
            anomaly_map = anomaly_results['labels']
            score_map = anomaly_results['scores']
            
            results_df['is_anomaly'] = results_df.index.map(
                lambda x: anomaly_map.get(x, 1) == -1
            )
            results_df['anomaly_score'] = results_df.index.map(
                lambda x: score_map.get(x, 0)
            )
        
        # Add risk scores
        risk_scores = self.generate_risk_scores()
        results_df['risk_score'] = results_df.index.map(lambda x: risk_scores.get(x, 0))
        
        return results_df.reset_index().rename(columns={'index': 'address'})

def create_ml_summary(clustering_results: Dict, anomaly_results: Dict, 
                     suspicious_patterns: Dict) -> Dict[str, any]:
    """
    Create summary of ML analysis results
    """
    summary = {}
    
    # Clustering summary
    if clustering_results and 'analysis' in clustering_results:
        cluster_analysis = clustering_results['analysis']
        summary['clustering'] = {
            'num_clusters': len(cluster_analysis),
            'largest_cluster_size': max([c['size'] for c in cluster_analysis.values()]) if cluster_analysis else 0,
            'cluster_characteristics': {k: v['characteristics'] for k, v in cluster_analysis.items()}
        }
    
    # Anomaly summary
    if anomaly_results and 'anomalies' in anomaly_results:
        summary['anomalies'] = {
            'num_anomalies': len(anomaly_results['anomalies']),
            'contamination_rate': anomaly_results.get('contamination', 0),
            'anomalous_addresses': anomaly_results['anomalies'][:10]  # Top 10
        }
    
    # Suspicious patterns summary
    if suspicious_patterns:
        summary['suspicious_patterns'] = {
            'high_frequency_count': len(suspicious_patterns.get('high_frequency', [])),
            'hub_addresses_count': len(suspicious_patterns.get('hub_addresses', [])),
            'unusual_amounts_count': len(suspicious_patterns.get('unusual_amounts', [])),
            'mixing_patterns_count': len(suspicious_patterns.get('mixing_patterns', []))
        }
    
    return summary