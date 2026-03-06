#!/usr/bin/env python3
"""
美国天然气价格分析脚本
生成图表和简要分析报告
"""

import yfinance as yf
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import pandas as pd
import json
import sys

plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def fetch_natural_gas_data(period='3mo'):
    """获取天然气期货历史数据"""
    ticker = yf.Ticker("NG=F")
    hist = ticker.history(period=period, interval="1d")
    return hist

def fetch_ung_data(period='3mo'):
    """获取UNG ETF历史数据"""
    ticker = yf.Ticker("UNG")
    hist = ticker.history(period=period, interval="1d")
    return hist

def calculate_technical_indicators(df):
    """计算技术指标"""
    # 移动平均线
    df['MA5'] = df['Close'].rolling(window=5).mean()
    df['MA10'] = df['Close'].rolling(window=10).mean()
    df['MA20'] = df['Close'].rolling(window=20).mean()
    
    # RSI
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    
    return df

def generate_price_chart(df, output_path):
    """生成价格走势图"""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
    
    # 价格图
    ax1.plot(df.index, df['Close'], label='收盘价', linewidth=2, color='#2E86AB')
    if 'MA5' in df.columns:
        ax1.plot(df.index, df['MA5'], label='MA5', linestyle='--', alpha=0.7)
    if 'MA20' in df.columns:
        ax1.plot(df.index, df['MA20'], label='MA20', linestyle='--', alpha=0.7)
    
    ax1.set_title('美国天然气期货价格走势 (NG=F)', fontsize=16, fontweight='bold')
    ax1.set_ylabel('价格 ($/MMBtu)', fontsize=12)
    ax1.legend(loc='best')
    ax1.grid(True, alpha=0.3)
    
    # 成交量图
    ax2.bar(df.index, df['Volume'], color='#A23B72', alpha=0.6, label='成交量')
    ax2.set_xlabel('日期', fontsize=12)
    ax2.set_ylabel('成交量', fontsize=12)
    ax2.legend(loc='best')
    ax2.grid(True, alpha=0.3)
    
    # 格式化x轴日期
    for ax in [ax1, ax2]:
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✅ 价格图表已生成: {output_path}")

def generate_rsi_chart(df, output_path):
    """生成RSI指标图"""
    fig, ax = plt.subplots(figsize=(14, 6))
    
    if 'RSI' in df.columns:
        ax.plot(df.index, df['RSI'], label='RSI', linewidth=2, color='#F18F01')
        ax.axhline(y=70, color='r', linestyle='--', alpha=0.5, label='超买区 (70)')
        ax.axhline(y=30, color='g', linestyle='--', alpha=0.5, label='超卖区 (30)')
    
    ax.set_title('RSI 技术指标', fontsize=16, fontweight='bold')
    ax.set_ylabel('RSI 值', fontsize=12)
    ax.set_xlabel('日期', fontsize=12)
    ax.set_ylim(0, 100)
    ax.legend(loc='best')
    ax.grid(True, alpha=0.3)
    
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO))
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✅ RSI图表已生成: {output_path}")

def generate_report(df, output_path):
    """生成分析报告"""
    latest = df.iloc[-1]
    prev = df.iloc[-2] if len(df) >= 2 else None
    
    change = latest['Close'] - prev['Close'] if prev is not None else 0
    change_pct = (change / prev['Close']) * 100 if prev is not None else 0
    
    # 计算分析结论
    rsi_val = df['RSI'].iloc[-1] if 'RSI' in df.columns and latest['RSI'] is not None else 50
    
    if rsi_val > 70:
        trend = "超买区域，短期可能回调"
        sentiment = "看跌"
    elif rsi_val < 30:
        trend = "超卖区域，短期可能反弹"
        sentiment = "看涨"
    else:
        if latest['Close'] > df['MA20'].iloc[-1]:
            trend = "价格站上20日均线，趋势偏多"
            sentiment = "偏多"
        else:
            trend = "价格跌破20日均线，趋势偏空"
            sentiment = "偏空"
    
    report = {
        "symbol": "NG=F (美国天然气近月期货)",
        "analysis_date": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "current_price": round(latest['Close'], 4),
        "previous_close": round(prev['Close'], 4) if prev is not None else None,
        "change": round(change, 4),
        "change_percent": round(change_pct, 2),
        "volume": int(latest['Volume']) if latest['Volume'] is not None else 0,
        "rsi": round(rsi_val, 2) if rsi_val is not None else None,
        "ma5": round(df['MA5'].iloc[-1], 4) if 'MA5' in df.columns and pd.notna(df['MA5'].iloc[-1]) else None,
        "ma20": round(df['MA20'].iloc[-1], 4) if 'MA20' in df.columns and pd.notna(df['MA20'].iloc[-1]) else None,
        "trend_analysis": trend,
        "sentiment": sentiment,
        "high_30d": round(df['Close'].tail(30).max(), 4),
        "low_30d": round(df['Close'].tail(30).min(), 4),
        "avg_30d": round(df['Close'].tail(30).mean(), 4)
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 分析报告已生成: {output_path}")
    return report

def main():
    output_dir = "/home/timi/.openclaw/workspace/skills/financial-analysis/output"
    
    print("📊 正在获取美国天然气价格数据...")
    df = fetch_natural_gas_data('3mo')
    
    if df.empty:
        print("❌ 无法获取数据")
        sys.exit(1)
    
    print(f"✅ 获取到 {len(df)} 个交易日的数据")
    
    print("📈 正在计算技术指标...")
    df = calculate_technical_indicators(df)
    
    print("🎨 正在生成图表...")
    price_chart_path = f"{output_dir}/natural_gas_price_chart.png"
    rsi_chart_path = f"{output_dir}/natural_gas_rsi_chart.png"
    report_path = f"{output_dir}/natural_gas_report.json"
    
    generate_price_chart(df, price_chart_path)
    generate_rsi_chart(df, rsi_chart_path)
    
    print("📝 正在生成分析报告...")
    report = generate_report(df, report_path)
    
    print("\n" + "="*60)
    print("📋 分析摘要")
    print("="*60)
    print(f"当前价格: ${report['current_price']}/MMBtu")
    print(f"当日涨跌: {report['change']:+.4f} ({report['change_percent']:+.2f}%)")
    print(f"30日区间: ${report['low_30d']:.4f} - ${report['high_30d']:.4f}")
    print(f"30日均价: ${report['avg_30d']:.4f}")
    print(f"RSI: {report['rsi']:.2f}" if report['rsi'] else "RSI: N/A")
    print(f"趋势分析: {report['trend_analysis']}")
    print("="*60)
    
    print(f"\n📁 所有文件已保存至: {output_dir}")

if __name__ == "__main__":
    main()
