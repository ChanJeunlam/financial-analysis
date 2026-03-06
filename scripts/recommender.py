#!/usr/bin/env python3
"""
股票推荐脚本
根据市场情况推荐 3-5 只股票
"""

import yfinance as yf
import pandas as pd
import random
from datetime import datetime

# 美股科技股池
STOCK_POOL = [
    'AAPL',   # Apple
    'MSFT',   # Microsoft
    'GOOGL',  # Google
    'AMZN',   # Amazon
    'TSLA',   # Tesla
    'NVDA',   # NVIDIA
    'META',   # Meta
    'AMD',    # AMD
    'INTC',   # Intel
    'CRM',    # Salesforce
]

def get_market_situation():
    """获取市场概况"""
    sp500 = yf.Ticker('^GSPC')
    data = sp500.history(period='5d', interval='1d')
    
    if not data.empty:
        current = data['Close'].iloc[-1]
        prev = data['Close'].iloc[-5]
        change = ((current - prev) / prev) * 100
        return {
            'trend': 'up' if change > 0 else 'down',
            'change_percent': change
        }
    return {'trend': 'neutral', 'change_percent': 0}

def rank_stocks(num_stocks=5):
    """对股票进行排名"""
    results = []
    
    for symbol in STOCK_POOL:
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period='1mo', interval='1d')
            
            if not data.empty:
                # 计算表现
                current = data['Close'].iloc[-1]
                start = data['Close'].iloc[0]
                change = ((current - start) / start) * 100
                
                # 计算波动率
                returns = data['Close'].pct_change()
                volatility = returns.std() * 100
                
                results.append({
                    'symbol': symbol,
                    'change_percent': change,
                    'volatility': volatility,
                    'volume': data['Volume'].mean()
                })
        except Exception as e:
            print(f"获取 {symbol} 数据失败: {e}")
            continue
    
    # 排序规则：涨幅适中、波动率合理
    df = pd.DataFrame(results)
    if not df.empty:
        df['score'] = df['change_percent'] - (df['volatility'] * 0.5)
        df = df.sort_values('score', ascending=False)
    
    return df.head(num_stocks).to_dict('records')

def recommend_stocks():
    """推荐股票"""
    print("正在分析市场...")
    market = get_market_situation()
    print(f"市场趋势: {market['trend']}, S&P500 变动: {market['change_percent']:.2f}%")
    
    print("\n正在筛选股票...")
    top_stocks = rank_stocks(num_stocks=5)
    
    if not top_stocks:
        print("未能获取股票数据")
        return []
    
    print("\n推荐结果：")
    for i, stock in enumerate(top_stocks, 1):
        print(f"{i}. {stock['symbol']}: 月涨幅 {stock['change_percent']:.2f}%, 波动率 {stock['volatility']:.2f}%")
    
    return top_stocks

if __name__ == '__main__':
    stocks = recommend_stocks()
    print(f"\n共推荐 {len(stocks)} 只股票")
