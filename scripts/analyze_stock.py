#!/usr/bin/env python3
"""
单只股票分析脚本
获取股价数据、计算技术指标、生成图表和分析报告
"""

import argparse
import yfinance as yf
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from report_generator import generate_report

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def calculate_technical_indicators(df):
    """计算技术指标"""
    # 移动平均线
    df['MA5'] = df['Close'].rolling(window=5).mean()
    df['MA20'] = df['Close'].rolling(window=20).mean()
    df['MA60'] = df['Close'].rolling(window=60).mean()
    
    # RSI (相对强弱指标)
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    
    return df

def analyze_fundamental(symbol):
    """基本面分析（简化版）"""
    stock = yf.Ticker(symbol)
    info = stock.info
    
    return {
        'company_name': info.get('longName', 'Unknown'),
        'sector': info.get('sector', 'Unknown'),
        'market_cap': info.get('marketCap', 0),
        'pe_ratio': info.get('forwardPE', 0),
        'pb_ratio': info.get('priceToBook', 0),
        'dividend_yield': info.get('dividendYield', 0),
    }

def generate_charts(df, symbol, output_dir='output'):
    """生成图表"""
    # 股价走势图
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
    
    # K 线
    ax1.plot(df.index, df['Close'], label='收盘价', linewidth=1.5)
    ax1.plot(df.index, df['MA20'], label='MA20', linewidth=1, alpha=0.7)
    ax1.plot(df.index, df['MA60'], label='MA60', linewidth=1, alpha=0.7)
    ax1.set_title(f'{symbol} 股价走势')
    ax1.set_ylabel('价格 ($)')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 成交量
    ax2.bar(df.index, df['Volume'], color='skyblue', alpha=0.6)
    ax2.set_title('成交量')
    ax2.set_ylabel('成交量')
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    price_chart_path = f'{output_dir}/{symbol}_price_chart.png'
    plt.savefig(price_chart_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    # RSI 图
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(df.index, df['RSI'], label='RSI', linewidth=1.5)
    ax.axhline(y=70, color='r', linestyle='--', alpha=0.5, label='超买区')
    ax.axhline(y=30, color='g', linestyle='--', alpha=0.5, label='超卖区')
    ax.set_title(f'{symbol} RSI 指标')
    ax.set_ylabel('RSI')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    rsi_chart_path = f'{output_dir}/{symbol}_rsi_chart.png'
    plt.savefig(rsi_chart_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    return price_chart_path, rsi_chart_path

def analyze_stock(symbol, period='1y'):
    """分析单只股票"""
    print(f"正在分析 {symbol}...")
    
    # 获取数据
    ticker = yf.Ticker(symbol)
    df = ticker.history(period=period, interval='1d')
    
    if df.empty:
        print(f"无法获取 {symbol} 的数据")
        return None
    
    # 计算技术指标
    df = calculate_technical_indicators(df)
    
    # 基本面分析
    fundamental = analyze_fundamental(symbol)
    
    # 生成图表
    import os
    os.makedirs('output', exist_ok=True)
    price_chart, rsi_chart = generate_charts(df, symbol)
    
    # 当前价格和涨跌
    current_price = df['Close'].iloc[-1]
    prev_price = df['Close'].iloc[-2]
    change_percent = ((current_price - prev_price) / prev_price) * 100
    
    # 分析结论
    latest_rsi = df['RSI'].iloc[-1]
    
    if latest_rsi > 70:
        technical_signal = '超买区，注意风险'
    elif latest_rsi < 30:
        technical_signal = '超卖区，可能反弹'
    else:
        technical_signal = '中性区，观望'
    
    return {
        'symbol': symbol,
        'company_name': fundamental['company_name'],
        'sector': fundamental['sector'],
        'current_price': current_price,
        'change_percent': change_percent,
        'fundamental': fundamental,
        'technical_signal': technical_signal,
        'latest_rsi': latest_rsi,
        'price_chart': price_chart,
        'rsi_chart': rsi_chart,
        'data': df
    }

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='分析单只股票')
    parser.add_argument('--symbol', required=True, help='股票代码（如 AAPL）')
    parser.add_argument('--period', default='1y', help='数据周期（1y, 6mo, 3mo）')
    parser.add_argument('--output', default='stock_report.docx', help='输出 Word 文档路径')
    
    args = parser.parse_args()
    
    # 分析
    result = analyze_stock(args.symbol, args.period)
    
    if result:
        # 生成报告
        generate_report([result], args.output)
        print(f"分析完成！报告已保存到 {args.output}")
