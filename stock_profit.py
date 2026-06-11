import pandas as pd
import sys
import argparse
from collections import deque
from datetime import datetime

def clean_column_names(df):
    """清理列名：去除可能的前导等号和引号"""
    new_cols = []
    for col in df.columns:
        col = str(col).strip()
        if col.startswith('='):
            col = col[1:]
        if col.startswith('"') and col.endswith('"'):
            col = col[1:-1]
        new_cols.append(col)
    df.columns = new_cols
    return df

def parse_excel(file_path):
    """读取 Excel，筛选买卖记录，返回 DataFrame"""
    df = pd.read_excel(file_path, header=0, dtype=str)
    df = clean_column_names(df)
    
    # 根据示例，列名应为：成交日期,证券代码,证券名称,简称,成交价格,成交数量,业务名称,发生金额,剩余金额,股东代码,币种,备注
    # 如果实际列名不同，请在此处修改映射
    required_cols = ['成交日期', '证券代码', '业务名称', '成交数量', '发生金额']
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"文件缺少必需列: {col}，实际列名: {list(df.columns)}")
    
    # 转换数据类型
    df['成交日期'] = pd.to_datetime(df['成交日期'], format='%Y%m%d', errors='coerce')
    df['成交数量'] = pd.to_numeric(df['成交数量'], errors='coerce')
    df['发生金额'] = pd.to_numeric(df['发生金额'], errors='coerce')
    
    # 筛选买卖记录
    mask = df['业务名称'].isin(['证券买入', '证券卖出'])
    trades = df[mask].copy()
    trades = trades.sort_values(['证券代码', '成交日期'])
    return trades

def calculate_fifo_profit(trades):
    """
    按 FIFO 计算每笔卖出的已实现盈亏。
    返回: list of dicts，每个 dict 包含 卖出日期,证券代码,卖出数量,盈亏金额,月份
    """
    profits = []
    # 按股票代码分组
    for code, group in trades.groupby('证券代码'):
        queue = deque()  # 每个元素: [剩余数量, 买入成本总额(负值)]
        for _, row in group.iterrows():
            qty = row['成交数量']
            amount = row['发生金额']
            biz = row['业务名称']
            date = row['成交日期']
            
            if biz == '证券买入':
                # 买入：数量正，金额负
                if qty > 0 and amount < 0:
                    queue.append([qty, amount])  # 保存成本为负值
                else:
                    print(f"警告: 异常买入记录 {code} {date} 数量={qty} 金额={amount}")
            
            elif biz == '证券卖出':
                sell_qty = -qty if qty < 0 else qty  # 原始卖出数量为负，转为正
                sell_amount = amount  # 卖出收入为正
                remaining = sell_qty
                matched_cost = 0.0
                
                while remaining > 0 and queue:
                    buy_qty, buy_cost = queue[0]
                    if buy_qty <= remaining:
                        # 完全消耗这一笔买入
                        matched_cost += buy_cost  # 负值
                        remaining -= buy_qty
                        queue.popleft()
                    else:
                        # 部分消耗
                        portion = remaining / buy_qty
                        matched_cost += buy_cost * portion
                        queue[0][0] -= remaining
                        remaining = 0
                
                if remaining > 0:
                    # 卖出数量无法完全匹配历史买入（缺少成本数据）
                    print(f"警告: 股票 {code} 于 {date.strftime('%Y-%m-%d')} 卖出 {sell_qty} 股，"
                          f"其中 {remaining} 股无对应买入成本，已忽略这部分的盈亏计算")
                    # 已匹配部分按比例计算
                    matched_sell_qty = sell_qty - remaining
                    if matched_sell_qty > 0:
                        sell_amount_matched = sell_amount * (matched_sell_qty / sell_qty)
                        profit = sell_amount_matched + matched_cost  # matched_cost 为负值
                        profits.append({
                            '卖出日期': date,
                            '证券代码': code,
                            '卖出数量': matched_sell_qty,
                            '盈亏金额': profit,
                            '月份': date.strftime('%Y-%m')
                        })
                    # 未匹配部分忽略
                else:
                    # 完全匹配
                    profit = sell_amount + matched_cost  # matched_cost 为负值，所以是收入-成本
                    profits.append({
                        '卖出日期': date,
                        '证券代码': code,
                        '卖出数量': sell_qty,
                        '盈亏金额': profit,
                        '月份': date.strftime('%Y-%m')
                    })
    return profits

def aggregate_monthly_profit(profits):
    """按月汇总盈亏"""
    df_profit = pd.DataFrame(profits)
    if df_profit.empty:
        return pd.DataFrame(columns=['月份', '已实现盈亏(元)'])
    monthly = df_profit.groupby('月份')['盈亏金额'].sum().reset_index()
    monthly.columns = ['月份', '已实现盈亏(元)']
    monthly = monthly.sort_values('月份')
    return monthly

def main():
    parser = argparse.ArgumentParser(description='计算股票资金流水的每月已实现盈亏 (FIFO)')
    parser.add_argument('input_file', help='输入的 Excel 文件路径')
    parser.add_argument('--output', '-o', help='输出 CSV 文件路径 (可选)')
    args = parser.parse_args()
    
    print(f"正在读取文件: {args.input_file}")
    try:
        trades = parse_excel(args.input_file)
        if trades.empty:
            print("未找到任何证券买入或卖出记录，退出。")
            return
        print(f"共找到 {len(trades)} 条买卖记录")
        
        profits = calculate_fifo_profit(trades)
        if not profits:
            print("没有产生任何已实现盈亏（可能所有卖出均缺少成本数据）")
            return
        
        monthly = aggregate_monthly_profit(profits)
        print("\n===== 每月实际盈亏 (先进先出) =====")
        print(monthly.to_string(index=False))
        
        if args.output:
            monthly.to_csv(args.output, index=False, encoding='utf-8-sig')
            print(f"\n结果已保存至: {args.output}")
    except Exception as e:
        print(f"处理出错: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()