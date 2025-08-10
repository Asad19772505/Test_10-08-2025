import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import numpy as np
from data_loader import DataLoader
from visualization import FinancialVisualizer

# Page configuration
st.set_page_config(
    page_title="Financial Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    """Main application function"""
    st.title("📊 Financial Data Visualization Dashboard")
    st.markdown("Interactive dashboard for analyzing revenue, profit margins, and expenses data")
    
    # Initialize data loader and visualizer
    data_loader = DataLoader()
    visualizer = FinancialVisualizer()
    
    # Sidebar for controls
    st.sidebar.header("📅 Date Range Filter")
    st.sidebar.markdown("Select the date range for data analysis")
    
    # Load data
    try:
        df = data_loader.load_financial_data()
        
        if df.empty:
            st.error("❌ No financial data available. Please ensure data sources are properly configured.")
            st.info("💡 This dashboard requires access to financial data sources. Please configure your data connections.")
            return
            
        # Date range selection
        min_date = df['date'].min().date()
        max_date = df['date'].max().date()
        
        col1, col2 = st.sidebar.columns(2)
        with col1:
            start_date = st.date_input(
                "Start Date",
                value=min_date,
                min_value=min_date,
                max_value=max_date
            )
        with col2:
            end_date = st.date_input(
                "End Date",
                value=max_date,
                min_value=min_date,
                max_value=max_date
            )
        
        # Validate date range
        if start_date > end_date:
            st.sidebar.error("Start date must be before end date")
            return
        
        # Filter data based on date range
        filtered_df = df[
            (df['date'].dt.date >= start_date) & 
            (df['date'].dt.date <= end_date)
        ]
        
        if filtered_df.empty:
            st.warning("⚠️ No data available for the selected date range")
            return
        
        # Display summary metrics
        st.header("📈 Key Performance Indicators")
        display_summary_metrics(filtered_df)
        
        # Chart type selection
        st.sidebar.header("📊 Chart Configuration")
        chart_types = {
            'Revenue': st.sidebar.selectbox(
                "Revenue Chart Type",
                ['Bar Chart', 'Line Chart', 'Area Chart'],
                index=0
            ),
            'Profit Margins': st.sidebar.selectbox(
                "Profit Margins Chart Type",
                ['Line Chart', 'Bar Chart', 'Area Chart'],
                index=0
            ),
            'Expenses': st.sidebar.selectbox(
                "Expenses Chart Type",
                ['Bar Chart', 'Line Chart', 'Stacked Bar'],
                index=0
            )
        }
        
        # Create visualizations
        st.header("📊 Financial Visualizations")
        
        # Revenue visualization
        st.subheader("💰 Revenue Analysis")
        revenue_chart = visualizer.create_revenue_chart(
            filtered_df, 
            chart_types['Revenue']
        )
        if revenue_chart:
            st.plotly_chart(revenue_chart, use_container_width=True)
        
        # Profit margins visualization
        st.subheader("📊 Profit Margins Analysis")
        profit_chart = visualizer.create_profit_margin_chart(
            filtered_df,
            chart_types['Profit Margins']
        )
        if profit_chart:
            st.plotly_chart(profit_chart, use_container_width=True)
        
        # Expenses visualization
        st.subheader("💸 Expenses Analysis")
        expenses_chart = visualizer.create_expenses_chart(
            filtered_df,
            chart_types['Expenses']
        )
        if expenses_chart:
            st.plotly_chart(expenses_chart, use_container_width=True)
        
        # Combined overview
        st.header("🔍 Combined Financial Overview")
        combined_chart = visualizer.create_combined_overview(filtered_df)
        if combined_chart:
            st.plotly_chart(combined_chart, use_container_width=True)
        
        # Data table
        if st.checkbox("📋 Show Raw Data"):
            st.subheader("Raw Financial Data")
            st.dataframe(
                filtered_df.sort_values('date', ascending=False),
                use_container_width=True
            )
            
            # Download button
            csv = filtered_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Data as CSV",
                data=csv,
                file_name=f"financial_data_{start_date}_to_{end_date}.csv",
                mime="text/csv"
            )
    
    except Exception as e:
        st.error(f"❌ Error loading financial data: {str(e)}")
        st.info("💡 Please ensure your data sources are properly configured and accessible.")

def display_summary_metrics(df):
    """Display key financial metrics"""
    try:
        # Calculate metrics
        total_revenue = df['revenue'].sum()
        avg_profit_margin = df['profit_margin'].mean()
        total_expenses = df['expenses'].sum()
        net_profit = total_revenue - total_expenses
        
        # Display metrics in columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="💰 Total Revenue",
                value=f"${total_revenue:,.2f}",
                delta=f"{((df['revenue'].iloc[-1] - df['revenue'].iloc[0]) / df['revenue'].iloc[0] * 100):.1f}%" if len(df) > 1 else None
            )
        
        with col2:
            st.metric(
                label="📊 Avg Profit Margin",
                value=f"{avg_profit_margin:.1f}%",
                delta=f"{(df['profit_margin'].iloc[-1] - df['profit_margin'].iloc[0]):.1f}%" if len(df) > 1 else None
            )
        
        with col3:
            st.metric(
                label="💸 Total Expenses",
                value=f"${total_expenses:,.2f}",
                delta=f"{((df['expenses'].iloc[-1] - df['expenses'].iloc[0]) / df['expenses'].iloc[0] * 100):.1f}%" if len(df) > 1 else None
            )
        
        with col4:
            st.metric(
                label="💵 Net Profit",
                value=f"${net_profit:,.2f}",
                delta=f"{(net_profit / total_revenue * 100):.1f}% margin"
            )
    
    except Exception as e:
        st.error(f"Error calculating summary metrics: {str(e)}")

if __name__ == "__main__":
    main()
