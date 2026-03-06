#!/usr/bin/env python3
"""
美国市值前10股票分析脚本
生成综合投资报告
"""

import yfinance as yf
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import pandas as pd
import json
import os
import sys

plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 美国市值前10股票（2026年）
TOP10_STOCKS = {
    'AAPL': 'Apple Inc.',
    'MSFT': 'Microsoft Corporation',
    'GOOGL': 'Alphabet Inc.',
    'AMZN': 'Amazon.com Inc.',
    'NVDA': 'NVIDIA Corporation',
    'TSLA': 'Tesla Inc.',
    'META': 'Meta Platforms Inc.',
    'BRK.B': 'Berkshire Hathaway Inc.',
    'LLY': 'Eli Lilly and Company',
    'AVGO': 'Broadcom Inc.'
}

def fetch_stock_data(symbol, period='3mo'):
    """获取股票历史数据"""
    ticker = yf.Ticker(symbol)
    hist = ticker.history(period=period, interval="1d")
    return hist

def calculate_technical_indicators(df):
    """计算技术指标"""
    # 移动平均线
    df['MA5'] = df['Close'].rolling(window=5).mean()
    df['MA10'] = df['Close'].rolling(window=10).mean()
    df['MA20'] = df['Close'].rolling(window=20).mean()
    df['MA50'] = df['Close'].rolling(window=50).mean()
    
    # RSI
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    
    # MACD
    df['EMA12'] = df['Close'].ewm(span=12).mean()
    df['EMA26'] = df['Close'].ewm(span=26).mean()
    df['MACD'] = df['EMA12'] - df['EMA26']
    df['Signal'] = df['MACD'].ewm(span=9).mean()
    df['Histogram'] = df['MACD'] - df['Signal']
    
    return df

def analyze_stock(symbol, company_name):
    """分析单只股票"""
    print(f"📊 分析 {symbol} - {company_name}...")
    
    df = fetch_stock_data(symbol, '3mo')
    
    if df.empty:
        print(f"❌ 无法获取 {symbol} 数据")
        return None
    
    df = calculate_technical_indicators(df)
    
    latest = df.iloc[-1]
    prev = df.iloc[-2] if len(df) >= 2 else None
    
    change = latest['Close'] - prev['Close'] if prev is not None else 0
    change_pct = (change / prev['Close']) * 100 if prev is not None else 0
    
    # 获取市值等信息
    ticker = yf.Ticker(symbol)
    info = ticker.info
    
    market_cap = info.get('marketCap', 0) / 1e12  # 转换为万亿美元
    pe_ratio = info.get('trailingPE', None)
    dividend_yield = info.get('dividendYield', 0) * 100 if info.get('dividendYield') else 0
    sector = info.get('sector', 'Unknown')
    current_price = latest['Close']
    
    # 趋势分析
    rsi_val = df['RSI'].iloc[-1] if 'RSI' in df.columns else 50
    
    if rsi_val > 70:
        trend = "超买区域，短期可能回调"
        sentiment = "看跌"
    elif rsi_val < 30:
        trend = "超卖区域，短期可能反弹"
        sentiment = "看涨"
    else:
        if current_price > df['MA20'].iloc[-1]:
            trend = "价格站上20日均线，趋势偏多"
            sentiment = "偏多"
        else:
            trend = "价格跌破20日均线，趋势偏空"
            sentiment = "偏空"
    
    # 52周区间
    high_52w = df['Close'].tail(252).max() if len(df) >= 252 else df['Close'].max()
    low_52w = df['Close'].tail(252).min() if len(df) >= 252 else df['Close'].min()
    
    # MACD信号
    macd = df['MACD'].iloc[-1] if 'MACD' in df.columns else 0
    signal = df['Signal'].iloc[-1] if 'Signal' in df.columns else 0
    macd_signal = "金叉" if macd > signal else "死叉"
    
    return {
        'symbol': symbol,
        'company_name': company_name,
        'sector': sector,
        'market_cap': market_cap,
        'current_price': current_price,
        'previous_close': prev['Close'] if prev is not None else None,
        'change': change,
        'change_percent': change_pct,
        'volume': int(latest['Volume']) if pd.notna(latest['Volume']) else 0,
        'rsi': rsi_val if pd.notna(rsi_val) else None,
        'ma5': df['MA5'].iloc[-1] if pd.notna(df['MA5'].iloc[-1]) else None,
        'ma20': df['MA20'].iloc[-1] if pd.notna(df['MA20'].iloc[-1]) else None,
        'ma50': df['MA50'].iloc[-1] if pd.notna(df['MA50'].iloc[-1]) else None,
        'macd': macd if pd.notna(macd) else None,
        'signal': signal if pd.notna(signal) else None,
        'macd_signal': macd_signal,
        'trend_analysis': trend,
        'sentiment': sentiment,
        'high_52w': high_52w,
        'low_52w': low_52w,
        'pe_ratio': pe_ratio,
        'dividend_yield': dividend_yield,
        'data': df
    }

def generate_summary_table(all_data, output_path):
    """生成汇总表格"""
    # 创建表格数据
    table_data = []
    for stock in all_data:
        table_data.append({
            '排名': len(table_data) + 1,
            '代码': stock['symbol'],
            '公司名': stock['company_name'],
            '行业': stock['sector'],
            '市值(万亿美元)': f"{stock['market_cap']:.2f}",
            '价格': f"${stock['current_price']:.2f}",
            '涨跌幅': f"{stock['change_percent']:+.2f}%",
            'PE': f"{stock['pe_ratio']:.1f}" if stock['pe_ratio'] else 'N/A',
            '股息率': f"{stock['dividend_yield']:.2f}%" if stock['dividend_yield'] > 0 else '-',
            'RSI': f"{stock['rsi']:.1f}" if stock['rsi'] else 'N/A',
            '趋势': stock['sentiment']
        })
    
    df = pd.DataFrame(table_data)
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"✅ 汇总表格已生成: {output_path}")
    
    return df

def generate_comparison_chart(all_data, output_path):
    """生成对比图"""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('美国市值前10股票对比分析', fontsize=16, fontweight='bold')
    
    # 1. 市值对比
    symbols = [s['symbol'] for s in all_data]
    market_caps = [s['market_cap'] for s in all_data]
    
    axes[0, 0].barh(symbols, market_caps, color='steelblue')
    axes[0, 0].set_xlabel('市值 (万亿美元)')
    axes[0, 0].set_title('市值对比')
    axes[0, 0].invert_yaxis()
    axes[0, 0].grid(axis='x', alpha=0.3)
    
    # 2. 涨跌幅对比
    changes = [s['change_percent'] for s in all_data]
    colors = ['green' if c > 0 else 'red' for c in changes]
    
    axes[0, 1].barh(symbols, changes, color=colors)
    axes[0, 1].set_xlabel('涨跌幅 (%)')
    axes[0, 1].set_title('涨跌幅对比')
    axes[0, 1].invert_yaxis()
    axes[0, 1].axvline(x=0, color='black', linestyle='-', alpha=0.5)
    axes[0, 1].grid(axis='x', alpha=0.3)
    
    # 3. PE比率对比
    pes = [s['pe_ratio'] if s['pe_ratio'] else 0 for s in all_data]
    
    axes[1, 0].barh(symbols, pes, color='coral')
    axes[1, 0].set_xlabel('PE 比率')
    axes[1, 0].set_title('PE比率对比')
    axes[1, 0].invert_yaxis()
    axes[1, 0].grid(axis='x', alpha=0.3)
    
    # 4. RSI对比
    rsis = [s['rsi'] if s['rsi'] else 50 for s in all_data]
    rsi_colors = ['red' if r > 70 else 'green' if r < 30 else 'orange' for r in rsis]
    
    axes[1, 1].barh(symbols, rsis, color=rsi_colors)
    axes[1, 1].set_xlabel('RSI')
    axes[1, 1].set_title('RSI对比')
    axes[1, 1].invert_yaxis()
    axes[1, 1].axvline(x=70, color='red', linestyle='--', alpha=0.5, label='超买(70)')
    axes[1, 1].axvline(x=30, color='green', linestyle='--', alpha=0.5, label='超卖(30)')
    axes[1, 1].legend()
    axes[1, 1].grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✅ 对比图已生成: {output_path}")

def save_json_report(all_data, output_path):
    """保存JSON报告"""
    # 移除data字段（太大）
    clean_data = []
    for stock in all_data:
        clean_stock = {k: v for k, v in stock.items() if k != 'data'}
        clean_data.append(clean_stock)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(clean_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ JSON报告已生成: {output_path}")

def main():
    output_dir = "/home/timi/.openclaw/workspace/skills/financial-analysis/output"
    os.makedirs(output_dir, exist_ok=True)
    
    print("🔍 开始分析美国市值前10股票...")
    print("="*60)
    
    all_data = []
    
    for symbol, company_name in TOP10_STOCKS.items():
        data = analyze_stock(symbol, company_name)
        if data:
            all_data.append(data)
            print(f"✅ {symbol}: ${data['current_price']:.2f} ({data['change_percent']:+.2f}%) | 市值: ${data['market_cap']:.2f}万亿")
    
    print("="*60)
    print(f"\n📊 成功分析 {len(all_data)} 只股票\n")
    
    if not all_data:
        print("❌ 没有成功获取任何数据")
        sys.exit(1)
    
    # 生成文件
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    
    csv_path = f"{output_dir}/top10_summary_{timestamp}.csv"
    chart_path = f"{output_dir}/top10_comparison_{timestamp}.png"
    json_path = f"{output_dir}/top10_report_{timestamp}.json"
    
    print("📊 正在生成汇总表格...")
    df = generate_summary_table(all_data, csv_path)
    
    print("📈 正在生成对比图...")
    generate_comparison_chart(all_data, chart_path)
    
    print("📝 正在生成JSON报告...")
    save_json_report(all_data, json_path)
    
    print("\n" + "="*60)
    print("📋 分析摘要")
    print("="*60)
    print("\n排名 | 代码 | 公司 | 价格 | 涨跌幅 | 市值(万亿) | PE | RSI | 趋势")
    print("-" * 80)
    
    for i, stock in enumerate(all_data, 1):
        pe_str = f"{stock['pe_ratio']:.1f}" if stock['pe_ratio'] else "N/A"
        rsi_str = f"{stock['rsi']:.1f}" if stock['rsi'] else "N/A"
        print(f"{i:2d} | {stock['symbol']:6s} | {stock['company_name'][:25]:25s} | "
              f"${stock['current_price']:6.2f} | {stock['change_percent']:+6.2f}% | "
              f"${stock['market_cap']:5.2f} | {pe_str:5s} | {rsi_str:5s} | {stock['sentiment']}")
    
    print("="*60)
    print(f"\n📁 所有文件已保存至: {output_dir}")

if __name__ == "__main__":
    main()
