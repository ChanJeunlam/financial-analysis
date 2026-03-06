#!/usr/bin/env python3
"""
Word 报告生成器
生成包含图表和分析结论的专业金融分析报告
"""

from docx import Document
from docx.shared import Inches, Pt, RGB
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os
import pandas as pd

def generate_report(stocks_data, output_path):
    """
    生成 Word 报告
    
    Args:
        stocks_data: 股票分析数据列表
        output_path: 输出文件路径
    """
    doc = Document()
    
    # 标题
    title = doc.add_heading('美股分析报告', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # 日期
    current_time = pd.Timestamp.now().strftime('%Y年%m月%d日 %H:%M')
    doc.add_paragraph(f'报告时间: {current_time}')
    doc.add_paragraph(f'分析师: AI 金融分析师')
    doc.add_paragraph('')  # 空行
    
    # 摘要
    doc.add_heading('摘要', level=1)
    doc.add_paragraph(f'本报告分析了 {len(stocks_data)} 只美股的技术面和基本面情况，并提供投资建议供参考。')
    doc.add_paragraph('')
    
    # 股票分析
    for i, stock in enumerate(stocks_data, 1):
        # 股票标题
        doc.add_heading(f'{i}. {stock["symbol"]} - {stock["company_name"]}', level=1)
        
        # 基本信息
        doc.add_heading('基本信息', level=2)
        p = doc.add_paragraph()
        p.add_run('股票代码: ').bold = True
        p.add_run(f'{stock["symbol"]}\n')
        p.add_run('公司名称: ').bold = True
        p.add_run(f'{stock["company_name"]}\n')
        p.add_run('当前价格: ').bold = True
        p.add_run(f'${stock["current_price"]:.2f}\n')
        p.add_run('涨跌幅: ').bold = True
        
        change = stock['change_percent']
        if change > 0:
            p.add_run(f'+{change:.2f}%', color=RGB(0, 128, 0))
        else:
            p.add_run(f'{change:.2f}%', color=RGB(255, 0, 0))
        
        # 技术面分析
        doc.add_heading('技术面分析', level=2)
        
        if 'price_chart' in stock and os.path.exists(stock['price_chart']):
            doc.add_picture(stock['price_chart'], width=Inches(6.0))
        
        p = doc.add_paragraph()
        p.add_run('RSI 指标: ').bold = True
        p.add_run(f'{stock.get("latest_rsi", 0):.2f}\n')
        p.add_run('技术信号: ').bold = True
        p.add_run(f'{stock.get("technical_signal", "中性")}\n')
        
        # 基本面分析
        doc.add_heading('基本面分析', level=2)
        fund = stock.get('fundamental', {})
        
        p = doc.add_paragraph()
        p.add_run('所属行业: ').bold = True
        p.add_run(f'{fund.get("sector", "未知")}\n')
        p.add_run('市值: ').bold = True
        p.add_run(f'${fund.get("market_cap", 0) / 1e9:.2f} 十亿\n')
        p.add_run('PE 比率: ').bold = True
        p.add_run(f'{fund.get("pe_ratio", 0):.2f}\n')
        p.add_run('股息率: ').bold = True
        p.add_run(f'{fund.get("dividend_yield", 0) * 100:.2f}%\n')
        
        # 投资建议
        doc.add_heading('投资建议', level=2)
        p = doc.add_paragraph()
        
        rsi = stock.get('latest_rsi', 50)
        if rsi > 70:
            advice = '建议: 高位谨慎，考虑减仓或观望'
            color = RGB(255, 165, 0)
        elif rsi < 30:
            advice = '建议: 低位关注，可能反弹'
            color = RGB(0, 128, 0)
        else:
            advice = '建议: 中性区域，可继续持有'
            color = RGB(100, 100, 100)
        
        p.add_run(advice, color=color)
        
        # 分页
        doc.add_page_break()
    
    # 风险提示
    doc.add_heading('风险提示', level=1)
    p = doc.add_paragraph()
    p.add_run('⚠️ 本报告仅供参考，不构成投资建议。', bold=True)
    p.add_run('\n投资有风险，入市需谨慎。')
    p.add_run('\n请结合自身风险承受能力和投资目标做出决策。')
    
    # 保存
    doc.save(output_path)
    print(f"报告已生成: {output_path}")
