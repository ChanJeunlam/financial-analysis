#!/usr/bin/env python3
"""
美国天然气分析报告生成器
生成包含图表和分析结论的专业 Word 报告
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
import json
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
    if '看涨' in sentiment or '偏多' in sentiment or '反弹' in sentiment:
        return RGBColor(34, 139, 34)  # 绿色
    elif '看跌' in sentiment or '偏空' in sentiment or '回调' in sentiment:
        return RGBColor(220, 20, 60)  # 红色
    else:
        return RGBColor(128, 128, 128)  # 灰色

def natural_gas_word_report(json_report_path, price_chart_path, rsi_chart_path, output_path):
    """
    生成天然气分析 Word 报告
    
    Args:
        json_report_path: JSON 报告路径
        price_chart_path: 价格图表路径
        rsi_chart_path: RSI 图表路径
        output_path: 输出 Word 文档路径
    """
    
    # 读取 JSON 报告
    with open(json_report_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 创建文档
    doc = Document()
    
    # 设置页面边距
    sections = doc.sections
    for section in sections:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(2.54)
        section.right_margin = Cm(2.54)
    
    # ==================== 报告标题 ====================
    title = doc.add_heading('美国天然气价格分析报告', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.runs[0].bold = True
    
    # 报告信息
    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    info.add_run(f'报告日期: {data["analysis_date"]}').font.size = Pt(10)
    info.add_run('\n分析师: AI 金融市场分析师').font.size = Pt(10)
    info.add_run('\n数据来源: Yahoo Finance').font.size = Pt(10)
    
    doc.add_paragraph()  # 空行
    
    # ==================== 执行摘要 ====================
    doc.add_heading('📊 执行摘要', level=1)
    
    summary = doc.add_paragraph()
    summary.add_run('标的: ').bold = True
    summary.add_run(f'{data["symbol"]}\n')
    summary.add_run('当前价格: ').bold = True
    summary.add_run(f'${data["current_price"]:.4f}/MMBtu\n')
    summary.add_run('前收盘价: ').bold = True
    summary.add_run(f'${data["previous_close"]:.4f}/MMBtu\n')
    summary.add_run('当日涨跌: ').bold = True
    
    change_run = summary.add_run(f'{data["change"]:+.4f} ({data["change_percent"]:+.2f}%)\n')
    change_run.font.color.rgb = get_change_color(data["change_percent"])
    
    summary.add_run('成交量: ').bold = True
    summary.add_run(f'{data["volume"]:,} 手\n')
    summary.add_run('趋势判断: ').bold = True
    
    sentiment_run = summary.add_run(f'{data["trend_analysis"]}\n')
    sentiment_run.font.color.rgb = get_sentiment_color(data["trend_analysis"])
    
    doc.add_paragraph()  # 空行
    
    # ==================== 价格走势分析 ====================
    doc.add_heading('📈 价格走势分析', level=1)
    
    # 插入价格图表
    if os.path.exists(price_chart_path):
        doc.add_picture(price_chart_path, width=Inches(6.5))
        last_paragraph = doc.paragraphs[-1]
        last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_paragraph()  # 空行
    
    # 技术指标
    doc.add_heading('技术指标', level=2)
    
    tech = doc.add_paragraph()
    tech.add_run('• 当前价格: ').bold = True
    tech.add_run(f'${data["current_price"]:.4f}/MMBtu\n')
    tech.add_run('• 5日均线 (MA5): ').bold = True
    
    if data.get('ma5'):
        tech.add_run(f'${data["ma5"]:.4f}/MMBtu\n')
    else:
        tech.add_run('N/A\n')
    
    tech.add_run('• 20日均线 (MA20): ').bold = True
    
    if data.get('ma20'):
        tech.add_run(f'${data["ma20"]:.4f}/MMBtu\n')
        # 判断与 MA20 的关系
        if data["current_price"] > data["ma20"]:
            ma20_status = "高于20日均线，短期偏多"
            ma20_color = RGBColor(34, 139, 34)
        else:
            ma20_status = "低于20日均线，短期偏空"
            ma20_color = RGBColor(220, 20, 60)
        tech.add_run('  → ').bold = True
        ma20_run = tech.add_run(f'{ma20_status}\n')
        ma20_run.font.color.rgb = ma20_color
    else:
        tech.add_run('N/A\n')
    
    tech.add_run('• RSI (相对强弱指数): ').bold = True
    
    if data.get('rsi'):
        rsi_val = data['rsi']
        tech.add_run(f'{rsi_val:.2f}\n')
        
        if rsi_val > 70:
            rsi_status = "超买区域，短期可能回调"
            rsi_color = RGBColor(255, 165, 0)  # 橙色
        elif rsi_val < 30:
            rsi_status = "超卖区域，短期可能反弹"
            rsi_color = RGBColor(34, 139, 34)  # 绿色
        else:
            rsi_status = "中性区域，观望为主"
            rsi_color = RGBColor(128, 128, 128)  # 灰色
        
        tech.add_run('  → ').bold = True
        rsi_run = tech.add_run(f'{rsi_status}\n')
        rsi_run.font.color.rgb = rsi_color
    else:
        tech.add_run('N/A\n')
    
    doc.add_paragraph()  # 空行
    
    # ==================== RSI 技术分析 ====================
    doc.add_heading('📉 RSI 技术分析', level=1)
    
    # 插入 RSI 图表
    if os.path.exists(rsi_chart_path):
        doc.add_picture(rsi_chart_path, width=Inches(6.5))
        last_paragraph = doc.paragraphs[-1]
        last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_paragraph()  # 空行
    
    # RSI 解读
    doc.add_heading('RSI 指标解读', level=2)
    
    rsi_interpretation = doc.add_paragraph()
    if data.get('rsi'):
        rsi_val = data['rsi']
        
        if rsi_val > 70:
            rsi_interpretation.add_run('当前 RSI 值为 ').bold = True
            rsi_interpretation.add_run(f'{rsi_val:.2f}，')
            rsi_interpretation.add_run('处于超买区域（>70）。这表明天然气价格近期上涨过快，短期内可能出现回调或横盘整理。建议谨慎追高，等待价格回落或技术指标转好。').font.color.rgb = RGBColor(255, 165, 0)
        elif rsi_val < 30:
            rsi_interpretation.add_run('当前 RSI 值为 ').bold = True
            rsi_interpretation.add_run(f'{rsi_val:.2f}，')
            rsi_interpretation.add_run('处于超卖区域（<30）。这表明天然气价格近期下跌过度，短期内可能出现技术性反弹。可以考虑逢低吸纳，但需注意整体趋势和基本面因素。').font.color.rgb = RGBColor(34, 139, 34)
        else:
            rsi_interpretation.add_run('当前 RSI 值为 ').bold = True
            rsi_interpretation.add_run(f'{rsi_val:.2f}，')
            rsi_interpretation.add_run('处于中性区域（30-70）。市场没有明显的超买或超卖信号。建议结合其他技术指标和基本面因素进行综合判断，可以继续持有或根据交易计划操作。')
    else:
        rsi_interpretation.add_run('RSI 数据暂不可用。')
    
    doc.add_paragraph()  # 空行
    
    # ==================== 价格区间分析 ====================
    doc.add_heading('📊 价格区间分析', level=1)
    
    range_analysis = doc.add_paragraph()
    range_analysis.add_run('30日价格区间: ').bold = True
    range_analysis.add_run(f'${data["low_30d"]:.4f} - ${data["high_30d"]:.4f}/MMBtu\n')
    range_analysis.add_run('30日平均价格: ').bold = True
    range_analysis.add_run(f'${data["avg_30d"]:.4f}/MMBtu\n')
    range_analysis.add_run('当前价格在30日区间位置: ').bold = True
    
    # 计算当前价格在30日区间中的位置
    position_pct = ((data["current_price"] - data["low_30d"]) / 
                    (data["high_30d"] - data["low_30d"])) * 100
    
    if position_pct < 20:
        position_desc = "接近区间底部（低位区域）"
        position_color = RGBColor(34, 139, 34)
    elif position_pct > 80:
        position_desc = "接近区间顶部（高位区域）"
        position_color = RGBColor(220, 20, 60)
    else:
        position_desc = "区间中位（中性区域）"
        position_color = RGBColor(128, 128, 128)
    
    pos_run = range_analysis.add_run(f'{position_desc} (约 {position_pct:.1f}% 位置)\n')
    pos_run.font.color.rgb = position_color
    
    doc.add_paragraph()  # 空行
    
    # ==================== 投资建议 ====================
    doc.add_heading('💡 投资建议', level=1)
    
    advice = doc.add_paragraph()
    advice.add_run('风险等级: ').bold = True
    
    # 根据数据给出风险等级
    volatility = (data["high_30d"] - data["low_30d"]) / data["avg_30d"] * 100
    
    if volatility > 50:
        risk_level = "高风险 (高波动)"
        risk_color = RGBColor(220, 20, 60)
    elif volatility > 30:
        risk_level = "中等风险 (中等波动)"
        risk_color = RGBColor(255, 165, 0)
    else:
        risk_level = "低风险 (低波动)"
        risk_color = RGBColor(34, 139, 34)
    
    risk_run = advice.add_run(f'{risk_level}\n')
    risk_run.font.color.rgb = risk_color
    
    advice.add_run('操作建议: ').bold = True
    
    # 综合建议
    if data.get('rsi') and data['rsi'] < 30:
        operation_advice = "低位关注。RSI显示超卖，价格接近区间底部，可考虑逢低布局。注意控制仓位，设置止损。"
    elif data.get('rsi') and data['rsi'] > 70:
        operation_advice = "高位谨慎。RSI显示超买，价格接近区间顶部，建议减仓或观望，等待回调信号。"
    elif data["current_price"] < data.get('ma20', 0) and data.get('rsi', 50) < 40:
        operation_advice = "趋势偏空但接近底部。价格低于20日均线且RSI不高，可能存在反弹机会，但需确认趋势反转信号。"
    elif data["current_price"] > data.get('ma20', 0):
        operation_advice = "趋势偏多。价格站上20日均线，短期趋势向上，可继续持有或逢低加仓。"
    else:
        operation_advice = "观望为主。市场方向不明确，建议等待更明确的技术信号或基本面变化。"
    
    advice.add_run(f'{operation_advice}\n')
    
    # 关注要点
    doc.add_heading('关注要点', level=2)
    points = doc.add_paragraph()
    points.add_run('• 天气预报: ').bold = True
    points.add_run('寒潮或热浪会影响供暖/制冷需求\n')
    points.add_run('• 库存数据: ').bold = True
    points.add_run('EIA每周库存报告对价格影响较大\n')
    points.add_run('• 产量变化: ').bold = True
    points.add_run('美国页岩油/气产量变化\n')
    points.add_run('• 出口需求: ').bold = True
    points.add_run('LNG出口需求和全球市场供需\n')
    points.add_run('• 宏观经济: ').bold = True
    points.add_run('美元汇率和整体经济环境')
    
    doc.add_paragraph()  # 空行
    
    # ==================== 免责声明 ====================
    doc.add_page_break()
    
    doc.add_heading('⚠️ 免责声明', level=1)
    
    disclaimer = doc.add_paragraph()
    disclaimer.add_run('本报告由 AI 分析生成，仅供参考，不构成投资建议。').bold = True
    disclaimer.add_run('\n\n')
    disclaimer.add_run('1. 数据来源: 报告所使用的数据来自公开的金融数据源，可能存在延迟或误差。\n\n')
    disclaimer.add_run('2. 技术分析: 技术指标仅基于历史价格数据计算，不能保证未来表现。\n\n')
    disclaimer.add_run('3. 风险提示: 天然气价格受天气、库存、产量、出口、宏观经济等多种因素影响，波动性较大。\n\n')
    disclaimer.add_run('4. 投资决策: 请结合自身风险承受能力、投资目标和资金状况做出独立的投资决策。\n\n')
    disclaimer.add_run('5. 损失承担: 任何基于本报告做出的投资决策，风险和损失由投资者自行承担。')
    
    # 保存文档
    doc.save(output_path)
    print(f"✅ Word 报告已生成: {output_path}")
    print(f"   文件大小: {os.path.getsize(output_path) / 1024:.1f} KB")
    
    return output_path

def main():
    """主函数"""
    base_dir = "/home/timi/.openclaw/workspace/skills/financial-analysis/output"
    output_dir = "/home/timi/.openclaw/workspace/skills/financial-analysis/output"
    
    # 文件路径
    json_report = f"{base_dir}/natural_gas_report.json"
    price_chart = f"{base_dir}/natural_gas_price_chart.png"
    rsi_chart = f"{base_dir}/natural_gas_rsi_chart.png"
    word_report = f"{output_dir}/美国天然气分析报告_{datetime.now().strftime('%Y%m%d_%H%M')}.docx"
    
    # 检查文件是否存在
    if not os.path.exists(json_report):
        print(f"❌ 报告文件不存在: {json_report}")
        print("请先运行 analyze_natural_gas.py 生成数据")
        return
    
    if not os.path.exists(price_chart):
        print(f"❌ 价格图表不存在: {price_chart}")
        return
    
    if not os.path.exists(rsi_chart):
        print(f"❌ RSI 图表不存在: {rsi_chart}")
        return
    
    # 生成报告
    print("📝 正在生成 Word 报告...")
    try:
        result = natural_gas_word_report(json_report, price_chart, rsi_chart, word_report)
        print(f"\n🎉 报告生成成功！")
        print(f"📄 文件位置: {result}")
    except Exception as e:
        print(f"❌ 生成报告时出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
