#!/usr/bin/env python3
"""
美国市值前10股票 Word 报告生成器
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
import json
import csv
import os
from datetime import datetime

def get_change_color(change_percent):
    """根据涨跌返回颜色"""
    if change_percent > 0:
        return RGBColor(34, 139, 34)  # 绿色
    elif change_percent < 0:
        return RGBColor(220, 20, 60)  # 红色
    else:
        return RGBColor(128, 128, 128)  # 灰色

def get_sentiment_color(sentiment):
    """根据情绪返回颜色"""
    if '看涨' in sentiment or '偏多' in sentiment:
        return RGBColor(34, 139, 34)  # 绿色
    elif '看跌' in sentiment or '偏空' in sentiment:
        return RGBColor(220, 20, 60)  # 红色
    else:
        return RGBColor(128, 128, 128)  # 灰色

def generate_top10_word_report(json_report_path, csv_path, comparison_chart_path, output_path):
    """生成 Word 报告"""
    
    # 读取 JSON 报告
    with open(json_report_path, 'r', encoding='utf-8') as f:
        stocks_data = json.load(f)
    
    # 读取 CSV 汇总表
    summary_data = []
    with open(csv_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            summary_data.append(row)
    
    # 创建文档
    doc = Document()
    
    # 设置页面边距
    for section in doc.sections:
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.0)
        section.right_margin = Cm(2.0)
    
    # ==================== 报告标题 ====================
    title = doc.add_heading('美国市值前10股票投资分析报告', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.runs[0].bold = True
    
    # 报告信息
    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    info.add_run(f'报告日期: {datetime.now().strftime("%Y年%m月%d日 %H:%M")}').font.size = Pt(10)
    info.add_run('\n分析师: AI 投资分析师').font.size = Pt(10)
    info.add_run('\n数据来源: Yahoo Finance').font.size = Pt(10)
    
    doc.add_paragraph()
    
    # ==================== 执行摘要 ====================
    doc.add_heading('📊 执行摘要', level=1)
    
    summary = doc.add_paragraph()
    summary.add_run('本报告分析了美国股市市值排名前10的公司，涵盖科技、司、制造、医药等多个行业。')
    summary.add_run(f'成功分析了 {len(stocks_data)} 只股票，从市值、技术面、基本面等多维度进行综合评估。')
    
    doc.add_paragraph()
    
    # 汇总统计
    doc.add_heading('市场概览', level=2)
    
    total_market_cap = sum(s['market_cap'] for s in stocks_data)
    avg_change = sum(s['change_percent'] for s in stocks_data) / len(stocks_data)
    positive_count = sum(1 for s in stocks_data if s['change_percent'] > 0)
    negative_count = sum(1 for s in stocks_data if s['change_percent'] < 0)
    
    stats = doc.add_paragraph()
    stats.add_run('• 总市值: ').bold = True
    stats.add_run(f'${total_market_cap:.2f} 万亿美元\n')
    stats.add_run('• 平均涨跌幅: ').bold = True
    avg_change_run = stats.add_run(f'{avg_change:+.2f}%\n')
    avg_change_run.font.color.rgb = get_change_color(avg_change)
    stats.add_run('• 上涨股票数: ').bold = True
    stats.add_run(f'{positive_count} 只\n')
    stats.add_run('• 下跌股票数: ').bold = True
    stats.add_run(f'{negative_count} 只\n')
    stats.add_run('• 领涨股票: ').bold = True
    top_gainer = max(stocks_data, key=lambda x: x['change_percent'])
    stats.add_run(f"{top_gainer['symbol']} ({top_gainer['change_percent']:+.2f}%)\n")
    stats.add_run('• 领跌股票: ').bold = True
    top_loser = min(stocks_data, key=lambda x: x['change_percent'])
    stats.add_run(f"{top_loser['symbol']} ({top_loser['change_percent']:+.2f}%)")
    
    doc.add_paragraph()
    
    # ==================== 对比分析 ====================
    doc.add_heading('📈 综合对比分析', level=1)
    
    if os.path.exists(comparison_chart_path):
        doc.add_picture(comparison_chart_path, width=Inches(6.5))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_paragraph()
    
    # ==================== 股票详细分析 ====================
    doc.add_page_break()
    
    for i, stock in enumerate(stocks_data, 1):
        # 股票标题
        stock_title = doc.add_heading(f'{i}. {stock["symbol"]} - {stock["company_name"]}', level=1)
        stock_title.runs[0].font.color.rgb = RGBColor(0, 51, 102)
        
        # 基本信息
        doc.add_heading('基本信息', level=2)
        
        basic = doc.add_paragraph()
        basic.add_run('股票代码: ').bold = True
        basic.add_run(f'{stock["symbol"]}\n')
        basic.add_run('公司全名: ').bold = True
        basic.add_run(f'{stock["company_name"]}\n')
        basic.add_run('所属行业: ').bold = True
        basic.add_run(f'{stock["sector"]}\n')
        basic.add_run('当前价格: ').bold = True
        basic.add_run(f'${stock["current_price"]:.2f}\n')
        basic.add_run('前收盘价: ').bold = True
        basic.add_run(f'${stock["previous_close"]:.2f}\n')
        basic.add_run('市值: ').bold = True
        basic.add_run(f'${stock["market_cap"]:.2f} 万亿美元\n')
        basic.add_run('涨跌幅: ').bold = True
        
        change_run = basic.add_run(f'{stock["change"]:+.2f} ({stock["change_percent"]:+.2f}%)\n')
        change_run.font.color.rgb = get_change_color(stock["change_percent"])
        
        basic.add_run('成交量: ').bold = True
        basic.add_run(f'{stock["volume"]:,} 手\n')
        
        doc.add_paragraph()
        
        # 技术面分析
        doc.add_heading('技术面分析', level=2)
        
        tech = doc.add_paragraph()
        tech.add_run('RSI (相对强弱指数): ').bold = True
        if stock.get('rsi'):
            rsi_val = stock['rsi']
            tech.add_run(f'{rsi_val:.2f}\n')
            
            if rsi_val > 70:
                rsi_status = "超买区域，短期可能回调"
                rsi_color = RGBColor(255, 165, 0)
            elif rsi_val < 30:
                rsi_status = "超卖区域，短期可能反弹"
                rsi_color = RGBColor(34, 139, 34)
            else:
                rsi_status = "中性区域，观望为主"
                rsi_color = RGBColor(128, 128, 128)
            
            tech.add_run('  → ').bold = True
            rsi_run = tech.add_run(f'{rsi_status}\n')
            rsi_run.font.color.rgb = rsi_color
        else:
            tech.add_run('N/A\n')
        
        tech.add_run('5日均线 (MA5): ').bold = True
        tech.add_run(f'${stock["ma5"]:.2f}\n' if stock.get('ma5') else 'N/A\n')
        
        tech.add_run('20日均线 (MA20): ').bold = True
        tech.add_run(f'${stock["ma20"]:.2f}\n' if stock.get('ma20') else 'N/A\n')
        
        tech.add_run('50日均线 (MA50): ').bold = True
        tech.add_run(f'${stock["ma50"]:.2f}\n' if stock.get('ma50') else 'N/A\n')
        
        tech.add_run('MACD信号: ').bold = True
        if stock.get('macd_signal'):
            macd_color = RGBColor(34, 139, 34) if stock['macd_signal'] == '金叉' else RGBColor(220, 20, 60)
            macd_run = tech.add_run(f'{stock["macd_signal"]}\n')
            macd_run.font.color.rgb = macd_color
        else:
            tech.add_run('N/A\n')
        
        tech.add_run('趋势判断: ').bold = True
        sentiment_run = tech.add_run(f'{stock["trend_analysis"]}\n')
        sentiment_run.font.color.rgb = get_sentiment_color(stock["sentiment"])
        
        # 52周区间
        tech.add_run('52周区间: ').bold = True
        tech.add_run(f'${stock["low_52w"]:.2f} - ${stock["high_52w"]:.2f}\n')
        
        doc.add_paragraph()
        
        # 基本面分析
        doc.add_heading('基本面分析', level=2)
        
        fund = doc.add_paragraph()
        fund.add_run('市盈率 (PE): ').bold = True
        if stock.get('pe_ratio'):
            pe_val = stock['pe_ratio']
            fund.add_run(f'{pe_val:.1f}\n')
            
            if pe_val < 20:
                pe_comment = "估值偏低"
            elif pe_val < 30:
                pe_comment = "估值合理"
            elif pe_val < 50:
                pe_comment = "估值偏高"
            else:
                pe_comment = "估值过高"
            
            fund.add_run('  → ').bold = True
            fund.add_run(f'{pe_comment}\n')
        else:
            fund.add_run('N/A\n')
        
        fund.add_run('股息率: ').bold = True
        if stock.get('dividend_yield') and stock['dividend_yield'] > 0:
            fund.add_run(f'{stock["dividend_yield"]:.2f}%\n')
        else:
            fund.add_run('0% (无股息)\n')
        
        doc.add_paragraph()
        
        # 投资建议
        doc.add_heading('投资建议', level=2)
        
        advice = doc.add_paragraph()
        advice.add_run('风险等级: ').bold = True
        
        # 综合判断
        rsi = stock.get('rsi', 50)
        pe = stock.get('pe_ratio', 30)
        
        if rsi > 70 and pe > 50:
            risk_level = "高风险 (技术超买 + 估值偏高)"
            risk_color = RGBColor(220, 20, 60)
            suggestion = "建议观望或减仓。技术指标显示超买，估值偏高，短期回调风险较大。"
        elif rsi < 30:
            risk_level = "中等风险 (技术超卖，可能反弹)"
            risk_color = RGBColor(255, 165, 0)
            suggestion = "逢低关注。RSI显示超卖，可能出现技术性反弹，但需确认趋势。"
        elif stock['change_percent'] < 0 and stock['current_price'] < stock.get('ma20', 0):
            risk_level = "中等风险 (价格下跌，跌破MA20)"
            risk_color = RGBColor(255, 165, 0)
            suggestion = "谨慎观望。价格处于下跌趋势，建议等待企稳信号。"
        else:
            risk_level = "中等风险 (趋势平稳)"
            risk_color = RGBColor(128, 128, 128)
            suggestion = "可继续持有。技术面和基本面相对稳定，按交易计划操作。"
        
        risk_run = advice.add_run(f'{risk_level}\n')
        risk_run.font.color.rgb = risk_color
        
        advice.add_run('操作建议: ').bold = True
        advice.add_run(f'{suggestion}\n')
        
        # 分页（最后一只股票不分页）
        if i < len(stocks_data):
            doc.add_page_break()
    
    # ==================== 投资建议汇总 ====================
    doc.add_page_break()
    
    doc.add_heading('💡 投资策略建议', level=1)
    
    strategy = doc.add_paragraph()
    strategy.add_run('1. 分散投资: ').bold = True
    strategy.add_run('前10大公司涵盖了多个行业，建议根据个人风险偏好进行适当配置。\n\n')
    strategy.add_run('2. 技术优先: ').bold = True
    strategy.add_run('关注技术突破股票（如MACD金叉、RSI从超卖回升），把握短期交易机会。\n\n')
    strategy.add_run('3. 价值投资: ').bold = True
    strategy.add_run('关注PE合理、股息稳定的公司，适合长期持有。\n\n')
    strategy.add_run('4. 风险管理: ').bold = True
    strategy.add_run('对于RSI超买的股票，建议减仓或设置止盈点。\n\n')
    strategy.add_run('5. 动态调整: ').bold = True
    strategy.add_run('根据市场环境和公司基本面变化，动态调整持仓。')
    
    # ==================== 免责声明 ====================
    doc.add_page_break()
    
    doc.add_heading('⚠️ 免责声明', level=1)
    
    disclaimer = doc.add_paragraph()
    disclaimer.add_run('本报告由 AI 分析生成，仅供参考，不构成投资建议。').bold = True
    disclaimer.add_run('\n\n')
    disclaimer.add_run('1. 数据来源: 报告所使用的数据来自公开的金融数据源，可能存在延迟或误差。\n\n')
    disclaimer.add_run('2. 技术分析: 技术指标仅基于历史价格数据计算，不能保证未来表现。\n\n')
    disclaimer.add_run('3. 基本面分析: 基本面数据可能存在更新滞后，需结合最新财报分析。\n\n')
    disclaimer.add_run('4. 风险提示: 股票投资存在本金损失风险，波动性较大，请谨慎决策。\n\n')
    disclaimer.add_run('5. 投资决策: 请结合自身风险承受能力、投资目标和资金状况做出独立的投资决策。\n\n')
    disclaimer.add_run('6. 损失承担: 任何基于本报告做出的投资决策，风险和损失由投资者自行承担。')
    
    # 保存文档
    doc.save(output_path)
    print(f"✓ Word 报告已生成: {output_path}")
    print(f"   文件大小: {os.path.getsize(output_path) / 1024:.1f} KB")
    
    return output_path

def main():
    """主函数"""
    output_dir = "/home/timi/.openclaw/workspace/skills/financial-analysis/output"
    
    # 查找最新文件
    json_files = [f for f in os.listdir(output_dir) if f.startswith('top10_report_') and f.endswith('.json')]
    csv_files = [f for f in os.listdir(output_dir) if f.startswith('top10_summary_') and f.endswith('.csv')]
    chart_files = [f for f in os.listdir(output_dir) if f.startswith('top10_comparison_') and f.endswith('.png')]
    
    if not json_files or not csv_files or not chart_files:
        print("❌ 找不到必要的分析文件")
        print("请先运行 top10_market_cap_analysis.py 生成数据")
        return
    
    json_report = f"{output_dir}/{sorted(json_files)[-1]}"
    csv_report = f"{output_dir}/{sorted(csv_files)[-1]}"
    comparison_chart = f"{output_dir}/{sorted(chart_files)[-1]}"
    word_report = f"{output_dir}/美国市值前10股票投资分析报告_{datetime.now().strftime('%Y%m%d_%H%M')}.docx"
    
    print("📝 正在生成 Word 报告...")
    try:
        result = generate_top10_word_report(json_report, csv_report, comparison_chart, word_report)
        print(f"\n🎉 报告生成成功！")
        print(f"📄 文件位置: {result}")
    except Exception as e:
        print(f"❌ 生成报告时出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
