"""
Interactive Plotly visualizations for Bitcoin transaction analysis
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import networkx as nx
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import math
from config import *

class BitcoinNetworkVisualizer:
    def __init__(self):
        self.color_palette = px.colors.qualitative.Set3
        
    def create_network_graph(self, graph: nx.DiGraph, 
                           highlight_addresses: List[str] = None,
                           min_edge_weight: float = None) -> go.Figure:
        """
        Create interactive network graph visualization
        """
        if graph.number_of_nodes() == 0:
            return self._create_empty_graph()
        
        # Filter edges if minimum weight specified
        if min_edge_weight:
            filtered_edges = [(u, v, d) for u, v, d in graph.edges(data=True) 
                            if d['weight'] >= min_edge_weight]
            display_graph = nx.DiGraph()
            display_graph.add_edges_from([(u, v, d) for u, v, d in filtered_edges])
        else:
            display_graph = graph
        
        if display_graph.number_of_nodes() == 0:
            return self._create_empty_graph()
        
        # Create layout
        pos = self._calculate_layout(display_graph)
        
        # Create edges
        edge_traces = self._create_edge_traces(display_graph, pos)
        
        # Create nodes
        node_trace = self._create_node_trace(display_graph, pos, highlight_addresses)
        
        # Create figure
        fig = go.Figure(data=edge_traces + [node_trace],
                       layout=self._get_network_layout())
        
        return fig
    
    def _create_empty_graph(self) -> go.Figure:
        """Create empty graph placeholder"""
        fig = go.Figure()
        fig.add_annotation(
            text="No transaction data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, xanchor='center', yanchor='middle',
            showarrow=False,
            font=dict(size=16, color="gray")
        )
        fig.update_layout(
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            showlegend=False
        )
        return fig
    
    def _calculate_layout(self, graph: nx.DiGraph) -> Dict:
        """Calculate node positions using spring layout"""
        try:
            if graph.number_of_nodes() <= 50:
                return nx.spring_layout(graph, k=1, iterations=50)
            else:
                return nx.spring_layout(graph, k=0.5, iterations=30)
        except:
            # Fallback to circular layout if spring layout fails
            return nx.circular_layout(graph)
    
    def _create_edge_traces(self, graph: nx.DiGraph, pos: Dict) -> List[go.Scatter]:
        """Create edge traces for network visualization"""
        edge_traces = []
        
        for sender, receiver, data in graph.edges(data=True):
            if sender not in pos or receiver not in pos:
                continue
                
            weight = data.get('weight', 0)
            tx_count = data.get('tx_count', 1)
            
            # Calculate edge width based on transaction volume
            edge_width = max(1, min(8, math.log10(weight * 10 + 1)))
            
            # Create arrow
            x0, y0 = pos[sender]
            x1, y1 = pos[receiver]
            
            edge_trace = go.Scatter(
                x=[x0, x1, None],
                y=[y0, y1, None],
                mode='lines',
                line=dict(width=edge_width, color='rgba(125, 125, 125, 0.6)'),
                hoverinfo='text',
                hovertext=f'From: {sender[:16]}...<br>' +
                         f'To: {receiver[:16]}...<br>' +
                         f'Volume: {weight:.6f} BTC<br>' +
                         f'Transactions: {tx_count}',
                showlegend=False
            )
            
            edge_traces.append(edge_trace)
        
        return edge_traces
    
    def _create_node_trace(self, graph: nx.DiGraph, pos: Dict, 
                          highlight_addresses: List[str] = None) -> go.Scatter:
        """Create node trace for network visualization"""
        highlight_addresses = highlight_addresses or []
        
        node_x = []
        node_y = []
        node_text = []
        node_info = []
        node_size = []
        node_color = []
        
        for node in graph.nodes():
            if node not in pos:
                continue
                
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            
            # Get node data
            node_data = graph.nodes[node]
            total_sent = node_data.get('total_sent', 0)
            total_received = node_data.get('total_received', 0)
            tx_count = node_data.get('tx_count', 0)
            
            # Node size based on transaction volume
            total_volume = total_sent + total_received
            size = max(10, min(50, math.log10(total_volume * 10 + 1) * 5))
            node_size.append(size)
            
            # Node color
            if node in highlight_addresses:
                node_color.append('red')
            elif total_sent > total_received:
                node_color.append('lightblue')  # More sending (potential exchange/hub)
            else:
                node_color.append('lightgreen')  # More receiving
            
            # Hover text
            node_text.append(node[:16] + '...' if len(node) > 16 else node)
            node_info.append(
                f'Address: {node}<br>' +
                f'Total Sent: {total_sent:.6f} BTC<br>' +
                f'Total Received: {total_received:.6f} BTC<br>' +
                f'Transactions: {tx_count}<br>' +
                f'Connections: {graph.degree(node)}'
            )
        
        return go.Scatter(
            x=node_x,
            y=node_y,
            mode='markers+text',
            marker=dict(
                size=node_size,
                color=node_color,
                line=dict(width=1, color='black'),
                opacity=0.8
            ),
            text=node_text,
            textposition="middle center",
            hoverinfo='text',
            hovertext=node_info,
            name='Bitcoin Addresses'
        )
    
    def _get_network_layout(self) -> Dict:
        """Get layout configuration for network graph"""
        return dict(
            title=dict(text="Bitcoin Transaction Network", font=dict(size=16)),
            showlegend=True,
            hovermode='closest',
            margin=dict(b=20, l=5, r=5, t=40),
            annotations=[
                dict(
                    text="Hover over nodes and edges for details. " +
                         "Red nodes = highlighted, Blue = more sending, Green = more receiving",
                    showarrow=False,
                    xref="paper", yref="paper",
                    x=0.005, y=-0.002,
                    xanchor='left', yanchor='bottom',
                    font=dict(size=12, color="gray")
                )
            ],
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            plot_bgcolor='white'
        )
    
    def create_address_volume_chart(self, address_data: List[Tuple[str, float]], 
                                  title: str = "Top Addresses by Volume") -> go.Figure:
        """
        Create bar chart showing top addresses by transaction volume
        """
        if not address_data:
            return self._create_empty_chart(title)
        
        addresses, volumes = zip(*address_data)
        
        # Truncate long addresses for display
        display_addresses = [addr[:16] + '...' if len(addr) > 16 else addr for addr in addresses]
        
        fig = go.Figure(data=[
            go.Bar(
                x=volumes,
                y=display_addresses,
                orientation='h',
                marker=dict(
                    color=volumes,
                    colorscale='Viridis',
                    showscale=True,
                    colorbar=dict(title="BTC Volume")
                ),
                hovertemplate='<b>%{y}</b><br>Volume: %{x:.6f} BTC<extra></extra>',
                text=[f'{v:.4f}' for v in volumes],
                textposition='auto'
            )
        ])
        
        fig.update_layout(
            title=title,
            xaxis_title="Transaction Volume (BTC)",
            yaxis_title="Bitcoin Address",
            height=max(400, len(address_data) * 25),
            margin=dict(l=150),
            showlegend=False
        )
        
        return fig
    
    def create_time_series_chart(self, time_series_df: pd.DataFrame) -> go.Figure:
        """
        Create time series chart showing transaction volume over time
        """
        if time_series_df.empty:
            return self._create_empty_chart("Transaction Volume Over Time")
        
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Transaction Volume', 'Transaction Count'),
            shared_xaxes=True,
            vertical_spacing=0.1
        )
        
        # Volume chart
        fig.add_trace(
            go.Scatter(
                x=time_series_df['datetime'],
                y=time_series_df['total_volume'],
                mode='lines+markers',
                name='Volume (BTC)',
                line=dict(color='blue', width=2),
                hovertemplate='Date: %{x}<br>Volume: %{y:.6f} BTC<extra></extra>'
            ),
            row=1, col=1
        )
        
        # Transaction count chart
        fig.add_trace(
            go.Scatter(
                x=time_series_df['datetime'],
                y=time_series_df['tx_count'],
                mode='lines+markers',
                name='Transaction Count',
                line=dict(color='red', width=2),
                hovertemplate='Date: %{x}<br>Count: %{y}<extra></extra>'
            ),
            row=2, col=1
        )
        
        fig.update_layout(
            title="Bitcoin Transaction Activity Over Time",
            height=600,
            showlegend=True
        )
        
        fig.update_xaxes(title_text="Date", row=2, col=1)
        fig.update_yaxes(title_text="Volume (BTC)", row=1, col=1)
        fig.update_yaxes(title_text="Count", row=2, col=1)
        
        return fig
    
    def create_transaction_distribution_chart(self, df: pd.DataFrame) -> go.Figure:
        """
        Create histogram showing distribution of transaction amounts
        """
        if df.empty:
            return self._create_empty_chart("Transaction Amount Distribution")
        
        # Get amounts and filter out any invalid values
        amounts = df['amount'].dropna()
        amounts = amounts[amounts > 0]  # Only positive amounts
        
        if amounts.empty:
            return self._create_empty_chart("Transaction Amount Distribution - No Valid Data")
        
        print(f"Creating distribution chart with {len(amounts)} transactions")
        print(f"Amount range: {amounts.min():.6f} to {amounts.max():.6f} BTC")
        
        # Sort amounts for better visualization
        amounts_sorted = amounts.sort_values().reset_index(drop=True)
        
        # Create bins manually for better control
        min_amount = amounts.min()
        max_amount = amounts.max()
        
        # Determine if we should use log scale based on range
        use_log_scale = (max_amount / min_amount) > 50
        
        if use_log_scale:
            # Create log-spaced bins
            import numpy as np
            log_min = np.log10(min_amount)
            log_max = np.log10(max_amount)
            num_bins = min(15, len(amounts) // 2)
            bin_edges = np.logspace(log_min, log_max, num_bins + 1)
        else:
            # Create linear bins
            num_bins = min(15, len(amounts) // 2)
            bin_edges = None
        
        # Create simple histogram without problematic parameters
        fig = go.Figure()
        
        fig.add_trace(go.Histogram(
            x=amounts.tolist(),  # Convert to regular Python list
            nbinsx=num_bins,
            marker=dict(
                color='rgba(30, 144, 255, 0.8)',
                line=dict(color='rgba(30, 144, 255, 1)', width=1.5)
            ),
            name='Bitcoin Transactions',
            hovertemplate='<b>Amount:</b> %{x:.6f} BTC<br>' +
                         '<b>Count:</b> %{y}<br>' +
                         '<b>USD Value (≈$43k/BTC):</b> $%{customdata:,.0f}<extra></extra>'
        ))
        
        # Update hover data after creation
        fig.data[0].customdata = [x * 43000 for x in amounts]
        
        # Update layout with better formatting
        fig.update_layout(
            title=dict(
                text=f"<b>Bitcoin Transaction Amount Distribution</b><br><span style='font-size:12px'>{len(amounts)} real transactions from blockchain.info</span>",
                x=0.5,
                font=dict(size=18)
            ),
            xaxis=dict(
                title="Transaction Amount (BTC)" + (" (Log Scale)" if use_log_scale else ""),
                type='log' if use_log_scale else 'linear',
                showgrid=True,
                gridcolor='rgba(128,128,128,0.2)',
                showline=True,
                linewidth=1,
                linecolor='black',
                tickformat='.4f' if not use_log_scale else None
            ),
            yaxis=dict(
                title="Number of Transactions",
                showgrid=True,
                gridcolor='rgba(128,128,128,0.2)',
                showline=True,
                linewidth=1,
                linecolor='black'
            ),
            showlegend=False,
            height=500,
            margin=dict(l=80, r=20, t=100, b=80),
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(size=12, color='black')
        )
        
        # Add statistics in a more visible way
        total_btc = amounts.sum()
        total_usd = total_btc * 43000
        
        # Add text annotations for key statistics
        fig.add_annotation(
            x=0.02,
            y=0.98,
            xref='paper',
            yref='paper',
            text=f"<b>Key Statistics:</b><br>" +
                 f"• Min: {min_amount:.6f} BTC (${min_amount*43000:.0f})<br>" +
                 f"• Max: {max_amount:.6f} BTC (${max_amount*43000:.0f})<br>" +
                 f"• Average: {amounts.mean():.6f} BTC<br>" +
                 f"• Median: {amounts.median():.6f} BTC<br>" +
                 f"• <b>Total Volume: {total_btc:.4f} BTC</b><br>" +
                 f"• <b>USD Value: ${total_usd:,.0f}</b>",
            showarrow=False,
            align='left',
            bgcolor='rgba(255, 255, 255, 0.95)',
            bordercolor='rgba(30, 144, 255, 0.5)',
            borderwidth=2,
            font=dict(size=11, color='black')
        )
        
        # If the histogram is still not showing properly, try alternative approach
        try:
            # Force a simple bar chart as backup
            if len(amounts) < 100:  # For smaller datasets, create manual bins
                import pandas as pd
                bins = pd.cut(amounts, bins=min(10, len(amounts)//2), include_lowest=True)
                bin_counts = bins.value_counts().sort_index()
                
                if bin_counts.empty:
                    print("Warning: Bin counts are empty, using raw values")
                    # Create a simple frequency chart
                    value_counts = amounts.value_counts().sort_index().head(20)
                    
                    fig_alt = go.Figure(data=[
                        go.Bar(
                            x=[f"{v:.6f}" for v in value_counts.index],
                            y=value_counts.values,
                            marker_color='rgba(30, 144, 255, 0.8)',
                            name='Transaction Count'
                        )
                    ])
                    
                    fig_alt.update_layout(
                        title=f"Bitcoin Transaction Amounts ({len(amounts)} transactions)",
                        xaxis_title="Transaction Amount (BTC)",
                        yaxis_title="Count",
                        height=400
                    )
                    
                    print("Using alternative bar chart visualization")
                    return fig_alt
        except Exception as e:
            print(f"Error creating alternative visualization: {e}")
        
        return fig
    
    def create_address_metrics_scatter(self, processor) -> go.Figure:
        """
        Create scatter plot showing relationship between different address metrics
        """
        if not processor.address_metrics:
            return self._create_empty_chart("Address Metrics Analysis")
        
        addresses = list(processor.address_metrics.keys())
        total_sent = [processor.address_metrics[addr]['total_sent'] for addr in addresses]
        total_received = [processor.address_metrics[addr]['total_received'] for addr in addresses]
        tx_counts = [processor.address_metrics[addr]['tx_count'] for addr in addresses]
        
        # Truncate addresses for display
        display_addresses = [addr[:16] + '...' if len(addr) > 16 else addr for addr in addresses]
        
        fig = go.Figure(data=go.Scatter(
            x=total_sent,
            y=total_received,
            mode='markers',
            marker=dict(
                size=[max(5, min(20, tx/5)) for tx in tx_counts],
                color=tx_counts,
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title="Transaction Count"),
                line=dict(width=1, color='black'),
                opacity=0.7
            ),
            text=display_addresses,
            hovertemplate='Address: %{text}<br>' +
                         'Sent: %{x:.6f} BTC<br>' +
                         'Received: %{y:.6f} BTC<br>' +
                         'Transactions: %{marker.color}<extra></extra>'
        ))
        
        # Add diagonal line (equal sent/received)
        max_val = max(max(total_sent) if total_sent else 0, 
                     max(total_received) if total_received else 0)
        fig.add_shape(
            type="line",
            x0=0, y0=0, x1=max_val, y1=max_val,
            line=dict(color="red", width=2, dash="dash"),
        )
        
        fig.update_layout(
            title="Address Activity Analysis: Sent vs Received",
            xaxis_title="Total Sent (BTC)",
            yaxis_title="Total Received (BTC)",
            annotations=[
                dict(
                    text="Diagonal line: Equal sent/received",
                    x=max_val*0.7, y=max_val*0.3,
                    showarrow=False,
                    font=dict(color="red", size=10)
                )
            ]
        )
        
        return fig
    
    def _create_empty_chart(self, title: str) -> go.Figure:
        """Create empty chart placeholder"""
        fig = go.Figure()
        fig.add_annotation(
            text="No data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, xanchor='center', yanchor='middle',
            showarrow=False,
            font=dict(size=16, color="gray")
        )
        fig.update_layout(
            title=title,
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            showlegend=False
        )
        return fig

def create_network_summary_stats(processor) -> Dict[str, any]:
    """
    Create summary statistics for the network
    """
    stats = processor.get_network_statistics()
    
    if not stats:
        return {}
    
    return {
        'Total Volume': f"{stats.get('total_volume', 0):.6f} BTC",
        'Total Transactions': f"{stats.get('total_transactions', 0):,}",
        'Unique Addresses': f"{stats.get('unique_addresses', 0):,}",
        'Unique Connections': f"{stats.get('unique_connections', 0):,}",
        'Average Transaction': f"{stats.get('avg_transaction_size', 0):.6f} BTC",
        'Network Density': f"{stats.get('network_density', 0):.4f}",
        'Time Range': f"{stats.get('time_range', ('N/A', 'N/A'))[0]} to {stats.get('time_range', ('N/A', 'N/A'))[1]}"
    }