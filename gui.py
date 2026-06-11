import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from decimal import Decimal
from datetime import datetime
from fund.fund_manager import FundManager
from fund.fund_models import AccountStatus
from fund.fund_repository import FundRepository
from fund.fund_plan_repository import FundPlanRepository
from fund.fund_trade_record_repository import FundTradeRecordRepository
from fund.fund_actual_profit_repository import FundActualProfitRepository
from utils.db import DB_PATH
import uuid
import os
import sys
import logging

class FundGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("股票交易系统 - 资金管理")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 600)
        
        self.current_account = None
        self.user_id_var = tk.StringVar(value="user_001")
        
        self.fund_manager = FundManager()
        self.setup_logging()
        self.create_widgets()
    
    def setup_logging(self):
        self.original_stdout = sys.stdout
        self.original_stderr = sys.stderr
        
        sys.stdout = self
        sys.stderr = self
        
        self.logger = logging.getLogger()
        self.logger.setLevel(logging.DEBUG)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        handler = logging.Handler()
        handler.setFormatter(formatter)
        handler.emit = self.on_log_record
        self.logger.addHandler(handler)
    
    def write(self, text):
        self.original_stdout.write(text)
        if text.strip() and hasattr(self, 'log_text'):
            self.log_text.insert(tk.END, text)
            self.log_text.see(tk.END)
    
    def flush(self):
        self.original_stdout.flush()
    
    def on_log_record(self, record):
        if hasattr(self, 'log_text'):
            formatter = logging.Formatter(
                '%(asctime)s - %(levelname)s - %(message)s'
            )
            msg = f"{formatter.format(record)}\n"
            self.log_text.insert(tk.END, msg)
            self.log_text.see(tk.END)
    
    def create_widgets(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tab1 = ttk.Frame(notebook)
        tab2 = ttk.Frame(notebook)
        tab3 = ttk.Frame(notebook)
        tab4 = ttk.Frame(notebook)
        tab5 = ttk.Frame(notebook)
        tab6 = ttk.Frame(notebook)
        tab7 = ttk.Frame(notebook)
        tab8 = ttk.Frame(notebook)

        notebook.add(tab1, text="资金管理")
        notebook.add(tab2, text="资金计划")
        notebook.add(tab3, text="历史成交")
        notebook.add(tab4, text="统计")
        notebook.add(tab5, text="以损定量")
        notebook.add(tab6, text="实际盈亏")
        notebook.add(tab7, text="数据维护")
        notebook.add(tab8, text="日志")

        self.create_fund_management_tab(tab1)
        self.create_fund_plan_tab(tab2)
        self.create_execution_tab(tab3)
        self.create_statistics_tab(tab4)
        self.create_risk_position_tab(tab5)
        self.create_actual_profit_tab(tab6)
        self.create_data_maintenance_tab(tab7)
        self.create_log_tab(tab8)
    
    def create_fund_plan_tab(self, parent):
        main_frame = ttk.Frame(parent, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        overview_tab = ttk.Frame(notebook)
        init_tab = ttk.Frame(notebook)
        yearly_tab = ttk.Frame(notebook)
        halfyear_tab = ttk.Frame(notebook)
        quarter_tab = ttk.Frame(notebook)
        month_tab = ttk.Frame(notebook)
        day_tab = ttk.Frame(notebook)
        
        notebook.add(overview_tab, text="整体计划")
        notebook.add(init_tab, text="初始资金")
        notebook.add(yearly_tab, text="年度风控")
        notebook.add(halfyear_tab, text="上下半年")
        notebook.add(quarter_tab, text="季度分配")
        notebook.add(month_tab, text="月度分配")
        notebook.add(day_tab, text="日度分配")
        
        self.fund_plan_data = {
            'initial_fund': Decimal('100000.00'),
            'yearly_max_loss': 20,
            'halfyear': {'first': 12, 'second': 8},
            'quarter': {'q1': 7, 'q2': 5, 'q3': 5, 'q4': 3},
            'month': {str(i): 0 for i in range(1, 13)},
            'day': {}
        }
        
        self.create_overview_tab(overview_tab)
        self.create_init_fund_tab(init_tab)
        self.create_yearly_risk_tab(yearly_tab)
        self.create_halfyear_tab(halfyear_tab)
        self.create_quarter_tab(quarter_tab)
        self.create_month_tab(month_tab)
        self.create_day_tab(day_tab)
        
        self.load_fund_plan_data()
    
    def create_overview_tab(self, parent):
        main_frame = ttk.Frame(parent, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        header_frame = ttk.LabelFrame(main_frame, text="年度计划概览", padding="15")
        header_frame.pack(fill=tk.X, pady=10)
        
        year = self.fund_plan_data.get('year', datetime.now().year)
        title_label = ttk.Label(header_frame, text=f"{year}年度资金风控计划", font=('Arial', 16, 'bold'))
        title_label.pack(pady=5)
        
        info_frame = ttk.Frame(header_frame)
        info_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(info_frame, text=f"初始资金:", font=('Arial', 12)).grid(row=0, column=0, padx=20, sticky='w')
        self.overview_initial_fund = ttk.Label(info_frame, text=f"{self.fund_plan_data['initial_fund']:.2f} 元", font=('Arial', 12, 'bold'))
        self.overview_initial_fund.grid(row=0, column=1, padx=10, sticky='w')
        
        ttk.Label(info_frame, text=f"年度最大亏损:", font=('Arial', 12)).grid(row=0, column=2, padx=20, sticky='w')
        self.overview_yearly_loss = ttk.Label(info_frame, text=f"{self.fund_plan_data['yearly_max_loss']}%", font=('Arial', 12, 'bold'), foreground='red')
        self.overview_yearly_loss.grid(row=0, column=3, padx=10, sticky='w')
        
        ttk.Label(info_frame, text=f"最大亏损金额:", font=('Arial', 12)).grid(row=0, column=4, padx=20, sticky='w')
        max_loss_amount = self.fund_plan_data['initial_fund'] * Decimal(str(self.fund_plan_data['yearly_max_loss'])) / Decimal('100')
        self.overview_max_loss_amount = ttk.Label(info_frame, text=f"{max_loss_amount:.2f} 元", font=('Arial', 12, 'bold'), foreground='red')
        self.overview_max_loss_amount.grid(row=0, column=5, padx=10, sticky='w')
        
        self.halfyear_frame = ttk.LabelFrame(main_frame, text="上下半年分配", padding="15")
        self.halfyear_frame.pack(fill=tk.X, pady=10)
        
        self.halfyear_grid = ttk.Frame(self.halfyear_frame)
        self.halfyear_grid.pack(fill=tk.X)
        
        self.halfyear_labels = {}
        
        ttk.Label(self.halfyear_grid, text="上半年:", font=('Arial', 12)).grid(row=0, column=0, padx=20, sticky='w')
        self.halfyear_labels['first_value'] = ttk.Label(self.halfyear_grid, text="", font=('Arial', 14, 'bold'))
        self.halfyear_labels['first_value'].grid(row=0, column=1, padx=10, sticky='w')
        self.halfyear_labels['first_amount'] = ttk.Label(self.halfyear_grid, text="", font=('Arial', 12), foreground='blue')
        self.halfyear_labels['first_amount'].grid(row=0, column=2, padx=5, sticky='w')
        ttk.Label(self.halfyear_grid, text="实际盈亏:", font=('Arial', 11)).grid(row=0, column=3, padx=10, sticky='w')
        self.halfyear_labels['first_actual'] = ttk.Label(self.halfyear_grid, text="-", font=('Arial', 12, 'bold'), foreground='green')
        self.halfyear_labels['first_actual'].grid(row=0, column=4, padx=5, sticky='w')
        
        ttk.Label(self.halfyear_grid, text="下半年:", font=('Arial', 12)).grid(row=1, column=0, padx=20, sticky='w')
        self.halfyear_labels['second_value'] = ttk.Label(self.halfyear_grid, text="", font=('Arial', 14, 'bold'))
        self.halfyear_labels['second_value'].grid(row=1, column=1, padx=10, sticky='w')
        self.halfyear_labels['second_amount'] = ttk.Label(self.halfyear_grid, text="", font=('Arial', 12), foreground='blue')
        self.halfyear_labels['second_amount'].grid(row=1, column=2, padx=5, sticky='w')
        ttk.Label(self.halfyear_grid, text="实际盈亏:", font=('Arial', 11)).grid(row=1, column=3, padx=10, sticky='w')
        self.halfyear_labels['second_actual'] = ttk.Label(self.halfyear_grid, text="-", font=('Arial', 12, 'bold'), foreground='green')
        self.halfyear_labels['second_actual'].grid(row=1, column=4, padx=5, sticky='w')
        
        self.quarter_frame = ttk.LabelFrame(main_frame, text="季度分配", padding="15")
        self.quarter_frame.pack(fill=tk.X, pady=10)
        
        self.quarter_grid = ttk.Frame(self.quarter_frame)
        self.quarter_grid.pack(fill=tk.X)
        
        self.quarter_labels = {}
        quarter_names = [('q1', '第一季度'), ('q2', '第二季度'), ('q3', '第三季度'), ('q4', '第四季度')]
        
        for i, (code, name) in enumerate(quarter_names):
            row = i // 2
            col = (i % 2) * 6
            ttk.Label(self.quarter_grid, text=f"{name}:", font=('Arial', 11)).grid(row=row, column=col, padx=10, sticky='w')
            self.quarter_labels[f'{code}_value'] = ttk.Label(self.quarter_grid, text="", font=('Arial', 12, 'bold'))
            self.quarter_labels[f'{code}_value'].grid(row=row, column=col+1, padx=5, sticky='w')
            self.quarter_labels[f'{code}_amount'] = ttk.Label(self.quarter_grid, text="", font=('Arial', 10), foreground='blue')
            self.quarter_labels[f'{code}_amount'].grid(row=row, column=col+2, padx=5, sticky='w')
            ttk.Label(self.quarter_grid, text="实际:", font=('Arial', 10)).grid(row=row, column=col+3, padx=5, sticky='w')
            self.quarter_labels[f'{code}_actual'] = ttk.Label(self.quarter_grid, text="-", font=('Arial', 11, 'bold'), foreground='green')
            self.quarter_labels[f'{code}_actual'].grid(row=row, column=col+4, padx=5, sticky='w')
            self.quarter_labels[f'{code}_ratio'] = ttk.Label(self.quarter_grid, text="", font=('Arial', 9), foreground='purple')
            self.quarter_labels[f'{code}_ratio'].grid(row=row, column=col+5, padx=5, sticky='w')
        
        self.month_frame = ttk.LabelFrame(main_frame, text="月度分配", padding="15")
        self.month_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.month_grid = ttk.Frame(self.month_frame)
        self.month_grid.pack(fill=tk.BOTH, expand=True)
        
        self.month_labels = {}
        months = ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月']
        
        for i, month in enumerate(months):
            row = i // 4
            col = i % 4
            
            m_frame = ttk.Frame(self.month_grid)
            m_frame.grid(row=row, column=col, padx=10, pady=5, sticky='nsew')
            
            ttk.Label(m_frame, text=month, font=('Arial', 10)).pack(pady=(0, 3))
            self.month_labels[f'{month}_value'] = ttk.Label(m_frame, text="", font=('Arial', 11, 'bold'))
            self.month_labels[f'{month}_value'].pack(pady=1)
            self.month_labels[f'{month}_amount'] = ttk.Label(m_frame, text="", font=('Arial', 9), foreground='blue')
            self.month_labels[f'{month}_amount'].pack(pady=1)
            self.month_labels[f'{month}_canvas'] = tk.Canvas(m_frame, width=80, height=15, bg='white')
            self.month_labels[f'{month}_canvas'].pack(pady=2)
            self.month_labels[f'{month}_actual'] = ttk.Label(m_frame, text="-", font=('Arial', 10, 'bold'), foreground='green')
            self.month_labels[f'{month}_actual'].pack(pady=1)
            self.month_labels[f'{month}_ratio'] = ttk.Label(m_frame, text="", font=('Arial', 9), foreground='purple')
            self.month_labels[f'{month}_ratio'].pack(pady=1)
        
        for i in range(3):
            self.month_grid.grid_rowconfigure(i, weight=1)
        for i in range(4):
            self.month_grid.grid_columnconfigure(i, weight=1)
        
        ttk.Button(main_frame, text="刷新概览", command=self.update_overview, width=20).pack(pady=10)
        self.overview_hint = ttk.Label(main_frame, text="", font=('Arial', 11), foreground='orange')
        self.overview_hint.pack(pady=5)
    
    def draw_progress_bar(self, parent, value, row, column, width=200):
        canvas = tk.Canvas(parent, width=width, height=20, bg='lightgray')
        canvas.grid(row=row, column=column, padx=10, sticky='w')
        
        fill_width = min(value * 2, width)
        color = '#4CAF50' if value <= 5 else '#FF9800' if value <= 10 else '#f44336'
        canvas.create_rectangle(0, 0, fill_width, 20, fill=color, outline='')
        canvas.create_text(width//2, 10, text=f"{value}%", fill='white', font=('Arial', 10, 'bold'))
    
    def update_overview(self):
        self.overview_initial_fund.config(text=f"{self.fund_plan_data['initial_fund']:.2f} 元")
        self.overview_yearly_loss.config(text=f"{self.fund_plan_data['yearly_max_loss']}%")
        
        max_loss_amount = self.fund_plan_data['initial_fund'] * Decimal(str(self.fund_plan_data['yearly_max_loss'])) / Decimal('100')
        self.overview_max_loss_amount.config(text=f"{max_loss_amount:.2f} 元")
        
        # 从数据库获取实际盈亏数据
        user_id = self.user_id_var.get() if hasattr(self, 'user_id_var') else 'user_001'
        year = self.fund_plan_data.get('year', datetime.now().year)
        
        # 从fund_actual_profit表读取
        monthly_dict = {}
        try:
            month_profits = FundActualProfitRepository.get_month_profits(user_id, year)
            if month_profits:
                monthly_dict = month_profits
        except:
            pass
        
        # 如果没有数据，显示提示
        if not monthly_dict:
            if hasattr(self, 'overview_hint'):
                self.overview_hint.config(text="暂无实际盈亏数据，请先在【实际盈亏】标签页计算或录入")
        else:
            if hasattr(self, 'overview_hint'):
                self.overview_hint.config(text="")
        
        yearly_total = sum(monthly_dict.values()) if monthly_dict else Decimal('0')
        
        first_half = self.fund_plan_data['halfyear']['first']
        second_half = self.fund_plan_data['halfyear']['second']
        
        if first_half > 0:
            first_half_amount = self.fund_plan_data['initial_fund'] * Decimal(str(first_half)) / Decimal('100')
            self.halfyear_labels['first_value'].config(text=f"{first_half}%")
            self.halfyear_labels['first_amount'].config(text=f"({first_half_amount:.2f} 元)")
        else:
            self.halfyear_labels['first_value'].config(text="未设置", foreground='gray')
            self.halfyear_labels['first_amount'].config(text="")
        
        # 上半年实际盈亏
        first_half_total = Decimal('0')
        for m in range(1, 7):
            first_half_total += monthly_dict.get(m, Decimal('0'))
        if first_half_total != Decimal('0'):
            color = 'red' if first_half_total < 0 else 'green'
            self.halfyear_labels['first_actual'].config(text=f"{first_half_total:.2f} 元", foreground=color)
        else:
            self.halfyear_labels['first_actual'].config(text="-", foreground='green')
        
        if second_half > 0:
            second_half_amount = self.fund_plan_data['initial_fund'] * Decimal(str(second_half)) / Decimal('100')
            self.halfyear_labels['second_value'].config(text=f"{second_half}%")
            self.halfyear_labels['second_amount'].config(text=f"({second_half_amount:.2f} 元)")
        else:
            self.halfyear_labels['second_value'].config(text="未设置", foreground='gray')
            self.halfyear_labels['second_amount'].config(text="")
        
        # 下半年实际盈亏
        second_half_total = Decimal('0')
        for m in range(7, 13):
            second_half_total += monthly_dict.get(m, Decimal('0'))
        if second_half_total != Decimal('0'):
            color = 'red' if second_half_total < 0 else 'green'
            self.halfyear_labels['second_actual'].config(text=f"{second_half_total:.2f} 元", foreground=color)
        else:
            self.halfyear_labels['second_actual'].config(text="-", foreground='green')
        
        quarters = ['q1', 'q2', 'q3', 'q4']
        quarter_months = {
            'q1': [1, 2, 3],
            'q2': [4, 5, 6],
            'q3': [7, 8, 9],
            'q4': [10, 11, 12]
        }
        
        for q in quarters:
            value = self.fund_plan_data['quarter'][q]
            if value > 0:
                amount = self.fund_plan_data['initial_fund'] * Decimal(str(value)) / Decimal('100')
                self.quarter_labels[f'{q}_value'].config(text=f"{value}%")
                self.quarter_labels[f'{q}_amount'].config(text=f"({amount:.2f} 元)")
            else:
                self.quarter_labels[f'{q}_value'].config(text="未设置", foreground='gray')
                self.quarter_labels[f'{q}_amount'].config(text="")
            
            # 季度实际盈亏
            quarter_total = Decimal('0')
            for m in quarter_months[q]:
                quarter_total += monthly_dict.get(m, Decimal('0'))
            
            if quarter_total != Decimal('0'):
                color = 'red' if quarter_total < 0 else 'green'
                self.quarter_labels[f'{q}_actual'].config(text=f"{quarter_total:.2f} 元", foreground=color)
                if float(self.fund_plan_data['initial_fund']) > 0:
                    ratio = float(quarter_total) / float(self.fund_plan_data['initial_fund']) * 100
                    self.quarter_labels[f'{q}_ratio'].config(text=f"({ratio:.2f}%)")
                else:
                    self.quarter_labels[f'{q}_ratio'].config(text="")
            else:
                self.quarter_labels[f'{q}_actual'].config(text="-", foreground='green')
                self.quarter_labels[f'{q}_ratio'].config(text="")
        
        months = ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月']
        for month in months:
            month_num = int(month[:-1])
            value = self.fund_plan_data['month'].get(str(month_num), 0)
            if float(value) > 0:
                amount = self.fund_plan_data['initial_fund'] * Decimal(str(value)) / Decimal('100')
                self.month_labels[f'{month}_value'].config(text=f"{float(value):.1f}%")
                self.month_labels[f'{month}_amount'].config(text=f"({amount:.2f} 元)")
                
                canvas = self.month_labels[f'{month}_canvas']
                canvas.delete("all")
                fill_width = min(float(value) * 8, 80)
                color = '#4CAF50' if float(value) <= 2 else '#FF9800' if float(value) <= 4 else '#f44336'
                canvas.create_rectangle(0, 0, fill_width, 15, fill=color, outline='')
            else:
                self.month_labels[f'{month}_value'].config(text="未设置", foreground='gray')
                self.month_labels[f'{month}_amount'].config(text="")
                canvas = self.month_labels[f'{month}_canvas']
                canvas.delete("all")
            
            # 月度实际盈亏
            monthly_actual = monthly_dict.get(month_num, Decimal('0'))
            if monthly_actual != Decimal('0'):
                color = 'red' if monthly_actual < 0 else 'green'
                self.month_labels[f'{month}_actual'].config(text=f"实际:{monthly_actual:.2f} 元", foreground=color)
                if float(self.fund_plan_data['initial_fund']) > 0:
                    ratio = float(monthly_actual) / float(self.fund_plan_data['initial_fund']) * 100
                    self.month_labels[f'{month}_ratio'].config(text=f"{ratio:.2f}%")
                else:
                    self.month_labels[f'{month}_ratio'].config(text="")
            else:
                self.month_labels[f'{month}_actual'].config(text="-", foreground='green')
                self.month_labels[f'{month}_ratio'].config(text="")
    
    def create_init_fund_tab(self, parent):
        frame = ttk.LabelFrame(parent, text="设置初始资金", padding="20")
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        ttk.Label(frame, text="初始资金金额:", font=('Arial', 12)).pack(pady=(0, 10))
        self.init_fund_entry = ttk.Entry(frame, width=30, font=('Arial', 14))
        self.init_fund_entry.pack(pady=5)
        
        default_fund = str(self.fund_plan_data['initial_fund'])
        self.init_fund_entry.insert(0, default_fund)
        
        ttk.Label(frame, text="设置年份:", font=('Arial', 12)).pack(pady=(15, 10))
        self.year_entry = ttk.Entry(frame, width=30, font=('Arial', 14))
        self.year_entry.pack(pady=5)
        self.year_entry.insert(0, str(datetime.now().year))
        
        ttk.Button(frame, text="保存初始资金", command=self.save_initial_fund, width=25).pack(pady=20)
        
        self.init_fund_result = ttk.Label(frame, text="", font=('Arial', 12), foreground='green')
        self.init_fund_result.pack(pady=10)
    
    def create_yearly_risk_tab(self, parent):
        frame = ttk.LabelFrame(parent, text="年度风控设置", padding="20")
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        ttk.Label(frame, text="年度最大亏损限额:", font=('Arial', 12)).pack(pady=(0, 10))
        
        self.yearly_loss_scale = ttk.Scale(frame, from_=10, to=30, value=20, orient=tk.HORIZONTAL, length=400)
        self.yearly_loss_scale.pack(pady=5)
        
        self.yearly_loss_label = ttk.Label(frame, text="20%", font=('Arial', 14, 'bold'))
        self.yearly_loss_label.pack(pady=5)
        
        self.yearly_loss_scale.bind('<Motion>', self.update_yearly_label)
        
        ttk.Label(frame, text="说明：设置本年度允许的最大亏损比例", font=('Arial', 10), foreground='gray').pack(pady=10)
        
        ttk.Button(frame, text="保存年度风控设置", command=self.save_yearly_risk, width=25).pack(pady=20)
        
        self.yearly_result = ttk.Label(frame, text="", font=('Arial', 12), foreground='green')
        self.yearly_result.pack(pady=10)
    
    def create_halfyear_tab(self, parent):
        frame = ttk.LabelFrame(parent, text="上下半年亏损限额分配", padding="20")
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        top_frame = ttk.Frame(frame)
        top_frame.pack(fill=tk.X, pady=10)
        
        left_frame = ttk.Frame(top_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        
        ttk.Label(left_frame, text="上半年亏损限额:", font=('Arial', 12)).pack(pady=(0, 10))
        self.first_half_scale = ttk.Scale(left_frame, from_=8, to=12, value=12, orient=tk.HORIZONTAL, length=200)
        self.first_half_scale.pack(pady=5)
        self.first_half_label = ttk.Label(left_frame, text="12%", font=('Arial', 14, 'bold'))
        self.first_half_label.pack(pady=5)
        self.first_half_scale.bind('<Motion>', self.update_first_half_label)
        
        right_frame = ttk.Frame(top_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)
        
        ttk.Label(right_frame, text="下半年亏损限额:", font=('Arial', 12)).pack(pady=(0, 10))
        self.second_half_scale = ttk.Scale(right_frame, from_=8, to=12, value=8, orient=tk.HORIZONTAL, length=200)
        self.second_half_scale.pack(pady=5)
        self.second_half_label = ttk.Label(right_frame, text="8%", font=('Arial', 14, 'bold'))
        self.second_half_label.pack(pady=5)
        self.second_half_scale.bind('<Motion>', self.update_second_half_label)
        
        ttk.Label(frame, text=f"上半年范围: 8% - 12%", font=('Arial', 10), foreground='gray').pack(pady=5)
        ttk.Label(frame, text=f"下半年范围: 8% - 12%", font=('Arial', 10), foreground='gray').pack(pady=5)
        
        total_label = ttk.Label(frame, text="合计: 20%", font=('Arial', 12, 'bold'))
        total_label.pack(pady=10)
        
        ttk.Button(frame, text="保存半年设置", command=self.save_halfyear_settings, width=25).pack(pady=20)
        
        self.halfyear_result = ttk.Label(frame, text="", font=('Arial', 12), foreground='green')
        self.halfyear_result.pack(pady=10)
    
    def create_quarter_tab(self, parent):
        frame = ttk.LabelFrame(parent, text="季度亏损限额分配", padding="20")
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        quarters = [('Q1', '第一季度', 3, 7, 7), ('Q2', '第二季度', 3, 7, 5), 
                    ('Q3', '第三季度', 3, 7, 5), ('Q4', '第四季度', 3, 7, 3)]
        
        self.quarter_scales = {}
        self.quarter_tab_labels = {}
        
        for i, (key, name, min_val, max_val, default) in enumerate(quarters):
            q_frame = ttk.Frame(frame)
            q_frame.grid(row=i//2, column=i%2, padx=20, pady=10, sticky='nsew')
            
            ttk.Label(q_frame, text=f"{name}:", font=('Arial', 12)).pack(pady=(0, 5))
            scale = ttk.Scale(q_frame, from_=min_val, to=max_val, value=default, orient=tk.HORIZONTAL, length=150)
            scale.pack(pady=5)
            label = ttk.Label(q_frame, text=f"{default}%", font=('Arial', 12, 'bold'))
            label.pack(pady=5)
            ttk.Label(q_frame, text=f"范围: {min_val}% - {max_val}%", font=('Arial', 9), foreground='gray').pack(pady=3)
            
            self.quarter_scales[key] = scale
            self.quarter_tab_labels[key] = label
            scale.bind('<Motion>', lambda e, k=key, l=label, mn=min_val, mx=max_val: self.update_quarter_label(e, k, l, mn, mx))
        
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(1, weight=1)
        
        self.quarter_total_label = ttk.Label(frame, text="合计: 20%", font=('Arial', 14, 'bold'))
        self.quarter_total_label.grid(row=2, column=0, columnspan=2, pady=15)
        
        ttk.Button(frame, text="保存季度设置", command=self.save_quarter_settings, width=25).grid(row=3, column=0, columnspan=2, pady=10)
        
        self.quarter_result = ttk.Label(frame, text="", font=('Arial', 12), foreground='green')
        self.quarter_result.grid(row=4, column=0, columnspan=2, pady=10)
    
    def create_month_tab(self, parent):
        frame = ttk.LabelFrame(parent, text="月度亏损限额分配", padding="20")
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        self.month_entries = {}
        months = ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月']
        
        for i, month in enumerate(months):
            row = i // 4
            col = i % 4
            
            m_frame = ttk.Frame(frame)
            m_frame.grid(row=row, column=col, padx=10, pady=5, sticky='nsew')
            
            ttk.Label(m_frame, text=month, font=('Arial', 11)).pack(pady=(0, 3))
            entry = ttk.Entry(m_frame, width=10, font=('Arial', 12))
            entry.pack(pady=2)
            self.month_entries[month] = entry
        
        for i in range(3):
            frame.grid_rowconfigure(i, weight=1)
        for i in range(4):
            frame.grid_columnconfigure(i, weight=1)
        
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=3, column=0, columnspan=4, pady=10)
        
        ttk.Button(button_frame, text="自动分配月度限额", command=self.auto_allocate_monthly).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="保存月度设置", command=self.save_month_settings, width=25).pack(side=tk.LEFT, padx=10)
        
        self.month_result = ttk.Label(frame, text="", font=('Arial', 12), foreground='green')
        self.month_result.grid(row=4, column=0, columnspan=4, pady=5)
    
    def create_day_tab(self, parent):
        frame = ttk.LabelFrame(parent, text="日度亏损限额分配", padding="20")
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        top_frame = ttk.Frame(frame)
        top_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(top_frame, text="选择月份:").pack(side=tk.LEFT, padx=5)
        self.day_month_var = tk.StringVar()
        month_combo = ttk.Combobox(top_frame, textvariable=self.day_month_var, values=['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月'], width=8)
        month_combo.pack(side=tk.LEFT, padx=5)
        month_combo.current(0)
        
        ttk.Button(top_frame, text="加载日历", command=self.load_day_calendar).pack(side=tk.LEFT, padx=10)
        ttk.Button(top_frame, text="保存日度设置", command=self.save_day_settings).pack(side=tk.LEFT, padx=10)
        
        self.day_canvas = tk.Canvas(frame, bg='white')
        self.day_canvas.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.day_entries = {}
        
        self.day_result = ttk.Label(frame, text="", font=('Arial', 12), foreground='green')
        self.day_result.pack(pady=5)
    
    def update_yearly_label(self, event):
        value = int(self.yearly_loss_scale.get())
        self.yearly_loss_label.config(text=f"{value}%")
    
    def update_first_half_label(self, event):
        value = int(self.first_half_scale.get())
        self.first_half_label.config(text=f"{value}%")
        self.update_halfyear_total()
    
    def update_second_half_label(self, event):
        value = int(self.second_half_scale.get())
        self.second_half_label.config(text=f"{value}%")
        self.update_halfyear_total()
    
    def update_halfyear_total(self):
        first = int(self.first_half_scale.get())
        second = int(self.second_half_scale.get())
        total = first + second
        self.yearly_loss_scale.set(total)
        self.yearly_loss_label.config(text=f"{total}%")
    
    def update_quarter_label(self, event, key, label, min_val, max_val):
        value = int(self.quarter_scales[key].get())
        label.config(text=f"{value}%")
        self.update_quarter_total()
    
    def update_quarter_total(self):
        total = sum(int(self.quarter_scales[k].get()) for k in ['Q1', 'Q2', 'Q3', 'Q4'])
        self.quarter_total_label.config(text=f"合计: {total}%")
    
    def save_initial_fund(self):
        try:
            amount = Decimal(self.init_fund_entry.get())
            year = int(self.year_entry.get())
            
            self.fund_plan_data['initial_fund'] = amount
            self.fund_plan_data['year'] = year
            
            FundPlanRepository.save_plan(self.user_id_var.get(), self.fund_plan_data)
            
            message = f"资金计划 - 初始资金设置成功: {amount:.2f} 元 ({year}年)"
            logging.info(message)
            self.init_fund_result.config(text=message)
            self.update_overview()
        except Exception as e:
            error_msg = f"资金计划 - 初始资金设置失败: {str(e)}"
            logging.error(error_msg)
            self.init_fund_result.config(text=f"输入格式错误: {str(e)}", foreground='red')
    
    def save_yearly_risk(self):
        try:
            value = int(self.yearly_loss_scale.get())
            self.fund_plan_data['yearly_max_loss'] = value
            
            FundPlanRepository.save_plan(self.user_id_var.get(), self.fund_plan_data)
            
            message = f"资金计划 - 年度风控设置成功: 最大亏损 {value}%"
            logging.info(message)
            self.yearly_result.config(text=message)
            self.update_overview()
        except Exception as e:
            error_msg = f"资金计划 - 年度风控设置失败: {str(e)}"
            logging.error(error_msg)
            self.yearly_result.config(text=f"设置失败: {str(e)}", foreground='red')
    
    def save_halfyear_settings(self):
        try:
            first = int(self.first_half_scale.get())
            second = int(self.second_half_scale.get())
            
            self.fund_plan_data['halfyear']['first'] = first
            self.fund_plan_data['halfyear']['second'] = second
            
            FundPlanRepository.save_plan(self.user_id_var.get(), self.fund_plan_data)
            
            message = f"资金计划 - 半年设置成功: 上半年 {first}%, 下半年 {second}%, 合计 {first+second}%"
            logging.info(message)
            self.halfyear_result.config(text=message)
            self.update_overview()
        except Exception as e:
            error_msg = f"资金计划 - 半年设置失败: {str(e)}"
            logging.error(error_msg)
            self.halfyear_result.config(text=f"设置失败: {str(e)}", foreground='red')
    
    def save_quarter_settings(self):
        try:
            q1 = int(self.quarter_scales['Q1'].get())
            q2 = int(self.quarter_scales['Q2'].get())
            q3 = int(self.quarter_scales['Q3'].get())
            q4 = int(self.quarter_scales['Q4'].get())
            
            self.fund_plan_data['quarter']['q1'] = q1
            self.fund_plan_data['quarter']['q2'] = q2
            self.fund_plan_data['quarter']['q3'] = q3
            self.fund_plan_data['quarter']['q4'] = q4
            
            FundPlanRepository.save_plan(self.user_id_var.get(), self.fund_plan_data)
            
            total = q1 + q2 + q3 + q4
            message = f"资金计划 - 季度设置成功: Q1={q1}% Q2={q2}% Q3={q3}% Q4={q4}%, 合计 {total}%"
            logging.info(message)
            self.quarter_result.config(text=message)
            self.update_overview()
        except Exception as e:
            error_msg = f"资金计划 - 季度设置失败: {str(e)}"
            logging.error(error_msg)
            self.quarter_result.config(text=f"设置失败: {str(e)}", foreground='red')
    
    def auto_allocate_monthly(self):
        quarter_values = {
            'q1': int(self.quarter_scales['Q1'].get()),
            'q2': int(self.quarter_scales['Q2'].get()),
            'q3': int(self.quarter_scales['Q3'].get()),
            'q4': int(self.quarter_scales['Q4'].get())
        }
        
        monthly = []
        
        monthly.append(round(quarter_values['q1'] / 3, 1))
        monthly.append(round(quarter_values['q1'] / 3, 1))
        monthly.append(round(quarter_values['q1'] - monthly[0] - monthly[1], 1))
        
        monthly.append(round(quarter_values['q2'] / 3, 1))
        monthly.append(round(quarter_values['q2'] / 3, 1))
        monthly.append(round(quarter_values['q2'] - monthly[3] - monthly[4], 1))
        
        monthly.append(round(quarter_values['q3'] / 3, 1))
        monthly.append(round(quarter_values['q3'] / 3, 1))
        monthly.append(round(quarter_values['q3'] - monthly[6] - monthly[7], 1))
        
        monthly.append(round(quarter_values['q4'] / 3, 1))
        monthly.append(round(quarter_values['q4'] / 3, 1))
        monthly.append(round(quarter_values['q4'] - monthly[9] - monthly[10], 1))
        
        months = ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月']
        for i, month in enumerate(months):
            self.month_entries[month].delete(0, tk.END)
            self.month_entries[month].insert(0, f"{monthly[i]}")
        
        message = "资金计划 - 月度限额已自动分配"
        logging.info(message)
        self.month_result.config(text=message)
    
    def save_month_settings(self):
        months = ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月']
        
        try:
            total = Decimal('0')
            for month in months:
                val = Decimal(self.month_entries[month].get() or '0')
                self.fund_plan_data['month'][str(int(month[:-1]))] = val
                total += val
            
            FundPlanRepository.save_plan(self.user_id_var.get(), self.fund_plan_data)
            
            message = f"资金计划 - 月度设置成功, 合计: {total}%"
            logging.info(message)
            self.month_result.config(text=message)
            self.update_overview()
        except Exception as e:
            error_msg = f"资金计划 - 月度设置失败: {str(e)}"
            logging.error(error_msg)
            self.month_result.config(text=f"输入格式错误: {str(e)}", foreground='red')
    
    def load_day_calendar(self):
        month = int(self.day_month_var.get()[:-1])
        year = self.fund_plan_data.get('year', datetime.now().year)
        
        import calendar
        cal = calendar.monthcalendar(year, month)
        
        self.day_canvas.delete("all")
        
        for entry in self.day_entries.values():
            entry.destroy()
        self.day_entries = {}
        
        week_days = ['日', '一', '二', '三', '四', '五', '六']
        for i, day in enumerate(week_days):
            self.day_canvas.create_text(50 + i * 70, 30, text=day, font=('Arial', 10, 'bold'))
        
        row = 1
        
        for week in cal:
            col = 0
            for day in week:
                if day != 0:
                    x = 50 + col * 70
                    y = 60 + row * 40
                    
                    self.day_canvas.create_rectangle(x-25, y-15, x+25, y+15, fill='#f0f0f0', outline='black')
                    self.day_canvas.create_text(x, y, text=str(day), font=('Arial', 10))
                    
                    entry = ttk.Entry(self.day_canvas, width=6, font=('Arial', 9))
                    self.day_canvas.create_window(x, y+25, window=entry)
                    
                    self.day_entries[f"{year}-{month:02d}-{day:02d}"] = entry
                
                col += 1
            row += 1
    
    def save_day_settings(self):
        month = int(self.day_month_var.get()[:-1])
        year = self.fund_plan_data.get('year', datetime.now().year)
        
        try:
            count = 0
            for date_str, entry in self.day_entries.items():
                value = entry.get().strip()
                if value:
                    val = Decimal(value)
                    self.fund_plan_data['day'][date_str] = val
                    count += 1
            
            FundPlanRepository.save_plan(self.user_id_var.get(), self.fund_plan_data)
            
            message = f"资金计划 - 日度设置保存成功，共设置 {count} 天"
            logging.info(message)
            self.day_result.config(text=message)
        except Exception as e:
            error_msg = f"资金计划 - 日度设置保存失败: {str(e)}"
            logging.error(error_msg)
            self.day_result.config(text=f"输入格式错误: {str(e)}", foreground='red')
    
    def create_execution_tab(self, parent):
        main_frame = ttk.Frame(parent, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 输入表单区域
        input_frame = ttk.LabelFrame(main_frame, text="录入交易记录", padding="15")
        input_frame.pack(fill=tk.X, pady=10)
        
        form_frame = ttk.Frame(input_frame)
        form_frame.pack(fill=tk.X)
        
        # 第一行：成交日期、成交时间、证券代码
        ttk.Label(form_frame, text="成交日期:", font=('Arial', 10)).grid(row=0, column=0, padx=8, pady=5, sticky='e')
        self.exec_date_entry = ttk.Entry(form_frame, width=12)
        self.exec_date_entry.grid(row=0, column=1, padx=5, pady=5)
        default_date = datetime.now().strftime('%Y-%m-%d')
        self.exec_date_entry.insert(0, default_date)
        
        ttk.Label(form_frame, text="成交时间:", font=('Arial', 10)).grid(row=0, column=2, padx=8, pady=5, sticky='e')
        self.exec_time_entry = ttk.Entry(form_frame, width=12)
        self.exec_time_entry.grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Label(form_frame, text="证券代码:", font=('Arial', 10)).grid(row=0, column=4, padx=8, pady=5, sticky='e')
        self.exec_stock_code = ttk.Entry(form_frame, width=12)
        self.exec_stock_code.grid(row=0, column=5, padx=5, pady=5)
        
        # 第二行：证券名称、长简称、买卖方向
        ttk.Label(form_frame, text="证券名称:", font=('Arial', 10)).grid(row=1, column=0, padx=8, pady=5, sticky='e')
        self.exec_stock_name = ttk.Entry(form_frame, width=12)
        self.exec_stock_name.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="长简称:", font=('Arial', 10)).grid(row=1, column=2, padx=8, pady=5, sticky='e')
        self.exec_short_name = ttk.Entry(form_frame, width=12)
        self.exec_short_name.grid(row=1, column=3, padx=5, pady=5)
        
        ttk.Label(form_frame, text="买卖方向:", font=('Arial', 10)).grid(row=1, column=4, padx=8, pady=5, sticky='e')
        self.exec_direction = ttk.Combobox(form_frame, values=['买入', '卖出'], width=10)
        self.exec_direction.grid(row=1, column=5, padx=5, pady=5)
        self.exec_direction.set('买入')
        
        # 第三行：成交价格、成交数量、成交金额
        ttk.Label(form_frame, text="成交价格:", font=('Arial', 10)).grid(row=2, column=0, padx=8, pady=5, sticky='e')
        self.exec_price = ttk.Entry(form_frame, width=12)
        self.exec_price.grid(row=2, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="成交数量:", font=('Arial', 10)).grid(row=2, column=2, padx=8, pady=5, sticky='e')
        self.exec_quantity = ttk.Entry(form_frame, width=12)
        self.exec_quantity.grid(row=2, column=3, padx=5, pady=5)
        
        ttk.Label(form_frame, text="成交金额:", font=('Arial', 10)).grid(row=2, column=4, padx=8, pady=5, sticky='e')
        self.exec_amount = ttk.Entry(form_frame, width=12)
        self.exec_amount.grid(row=2, column=5, padx=5, pady=5)
        
        # 第四行：成交编号、委托编号、股东代码
        ttk.Label(form_frame, text="成交编号:", font=('Arial', 10)).grid(row=3, column=0, padx=8, pady=5, sticky='e')
        self.exec_trade_no = ttk.Entry(form_frame, width=15)
        self.exec_trade_no.grid(row=3, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="委托编号:", font=('Arial', 10)).grid(row=3, column=2, padx=8, pady=5, sticky='e')
        self.exec_order_no = ttk.Entry(form_frame, width=15)
        self.exec_order_no.grid(row=3, column=3, padx=5, pady=5)
        
        ttk.Label(form_frame, text="股东代码:", font=('Arial', 10)).grid(row=3, column=4, padx=8, pady=5, sticky='e')
        self.exec_shareholder_code = ttk.Entry(form_frame, width=15)
        self.exec_shareholder_code.grid(row=3, column=5, padx=5, pady=5)
        
        # 第四行：备注
        ttk.Label(form_frame, text="备注:", font=('Arial', 10)).grid(row=4, column=0, padx=8, pady=5, sticky='e')
        self.exec_remark = ttk.Entry(form_frame, width=60)
        self.exec_remark.grid(row=4, column=1, columnspan=5, padx=5, pady=5, sticky='w')
        
        # 按钮区域
        button_frame = ttk.Frame(input_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="添加记录", command=self.add_execution_record, width=15).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="刷新列表", command=self.refresh_execution_list, width=15).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="删除选中", command=self.delete_execution_record, width=15).pack(side=tk.LEFT, padx=10)
        
        self.exec_result = ttk.Label(input_frame, text="", font=('Arial', 11), foreground='green')
        self.exec_result.pack(pady=5)
        
        # 记录列表区域
        list_frame = ttk.LabelFrame(main_frame, text="历史成交记录", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # 创建表格
        columns = ('date', 'time', 'stock_code', 'stock_name', 'short_name', 'direction', 
                   'price', 'quantity', 'amount', 'trade_no', 'order_no', 'shareholder_code', 'remark')
        self.execution_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=12)
        
        headers = {
            'date': ('成交日期', 100),
            'time': ('成交时间', 80),
            'stock_code': ('证券代码', 90),
            'stock_name': ('证券名称', 120),
            'short_name': ('长简称', 80),
            'direction': ('买卖方向', 80),
            'price': ('成交价格', 80),
            'quantity': ('成交数量', 80),
            'amount': ('成交金额', 100),
            'trade_no': ('成交编号', 120),
            'order_no': ('委托编号', 120),
            'shareholder_code': ('股东代码', 120),
            'remark': ('备注', 150)
        }
        
        for col, (text, width) in headers.items():
            self.execution_tree.heading(col, text=text)
            self.execution_tree.column(col, width=width, anchor='center')
        
        self.execution_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.execution_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.execution_tree.configure(yscrollcommand=scrollbar.set)
        
        # 汇总统计
        summary_frame = ttk.LabelFrame(main_frame, text="汇总统计", padding="10")
        summary_frame.pack(fill=tk.X, pady=10)
        
        self.execution_summary = ttk.Label(summary_frame, text="", font=('Arial', 12), justify='left')
        self.execution_summary.pack(fill=tk.X)
        
        # 刷新列表
        self.refresh_execution_list()
    
    def add_execution_record(self):
        try:
            user_id = self.user_id_var.get()
            
            account = self.fund_manager.get_account_by_user_id(user_id)
            if not account:
                account = self.fund_manager.create_account(user_id)
            account_id = account.account_id
            
            trade_date = self.exec_date_entry.get().strip()
            trade_time = self.exec_time_entry.get().strip()
            
            if not trade_date:
                messagebox.showwarning("提示", "请输入成交日期")
                return
            
            # 验证日期格式
            try:
                datetime.strptime(trade_date, '%Y-%m-%d')
            except ValueError:
                messagebox.showwarning("提示", "日期格式错误，请使用 YYYY-MM-DD 格式")
                return
            
            stock_code = self.exec_stock_code.get().strip()
            stock_name = self.exec_stock_name.get().strip()
            short_name = self.exec_short_name.get().strip()
            trade_direction = self.exec_direction.get()
            
            try:
                trade_price = Decimal(self.exec_price.get().strip() or '0')
            except:
                messagebox.showwarning("提示", "成交价格格式错误")
                return
            
            try:
                trade_quantity = Decimal(self.exec_quantity.get().strip() or '0')
            except:
                messagebox.showwarning("提示", "成交数量格式错误")
                return
            
            try:
                trade_amount = Decimal(self.exec_amount.get().strip() or '0')
            except:
                messagebox.showwarning("提示", "成交金额格式错误")
                return
            
            trade_no = self.exec_trade_no.get().strip()
            order_no = self.exec_order_no.get().strip()
            shareholder_code = self.exec_shareholder_code.get().strip()
            remark = self.exec_remark.get().strip()
            
            # 计算盈亏
            profit_loss = self._calculate_profit_loss(trade_direction, trade_price, trade_quantity, trade_amount)
            
            # 添加到数据库
            record_id = FundTradeRecordRepository.add_record(
                user_id=user_id,
                account_id=account_id,
                trade_date=trade_date,
                trade_time=trade_time,
                stock_code=stock_code,
                stock_name=stock_name,
                short_name=short_name,
                trade_direction=trade_direction,
                trade_price=trade_price,
                trade_quantity=trade_quantity,
                trade_amount=trade_amount,
                trade_no=trade_no,
                order_no=order_no,
                shareholder_code=shareholder_code,
                remark=remark,
                profit_loss=profit_loss
            )
            
            message = f"资金计划 - 交易记录添加成功: {trade_date} {stock_name} {trade_direction}"
            logging.info(message)
            self.exec_result.config(text=message, foreground='green')
            
            # 清空输入框
            self.exec_time_entry.delete(0, tk.END)
            self.exec_stock_code.delete(0, tk.END)
            self.exec_stock_name.delete(0, tk.END)
            self.exec_short_name.delete(0, tk.END)
            self.exec_price.delete(0, tk.END)
            self.exec_quantity.delete(0, tk.END)
            self.exec_amount.delete(0, tk.END)
            self.exec_trade_no.delete(0, tk.END)
            self.exec_order_no.delete(0, tk.END)
            self.exec_shareholder_code.delete(0, tk.END)
            self.exec_profit_loss.delete(0, tk.END)
            self.exec_remark.delete(0, tk.END)
            
            # 刷新列表和整体计划
            self.refresh_execution_list()
            self.update_overview()
            
        except Exception as e:
            error_msg = f"资金计划 - 添加交易记录失败: {str(e)}"
            logging.error(error_msg)
            self.exec_result.config(text=f"添加失败: {str(e)}", foreground='red')
    
    def refresh_execution_list(self):
        try:
            user_id = self.user_id_var.get()
            
            if not self.current_account:
                if hasattr(self, 'execution_tree'):
                    for item in self.execution_tree.get_children():
                        self.execution_tree.delete(item)
                if hasattr(self, 'execution_summary'):
                    self.execution_summary.config(text="请先加载资金账户", foreground='orange')
                return
            
            records = FundTradeRecordRepository.get_records_by_user(user_id)
            
            # 清空现有记录
            for item in self.execution_tree.get_children():
                self.execution_tree.delete(item)
            
            total_profit = Decimal('0')
            total_records = 0
            
            for record in records:
                record_id = record[0]
                account_id = record[2]
                trade_date = record[3]
                trade_time = record[4] or '-'
                stock_code = record[5] or '-'
                stock_name = record[6] or '-'
                short_name = record[7] or '-'
                trade_direction = record[8] or '-'
                trade_price = record[9] or 0
                trade_quantity = record[10] or 0
                trade_amount = record[11] or 0
                trade_no = record[12] or '-'
                order_no = record[13] or '-'
                shareholder_code = record[14] or '-'
                remark = record[15] or ''
                profit_loss = record[16] or 0
                
                # 添加到表格（按照历史成交查询文件字段）
                self.execution_tree.insert(
                    '',
                    'end',
                    iid=record_id,
                    values=(
                        trade_date,
                        trade_time,
                        stock_code,
                        stock_name,
                        short_name,
                        trade_direction,
                        f"{trade_price:.2f}",
                        f"{trade_quantity:g}",
                        f"{trade_amount:.2f}",
                        trade_no,
                        order_no,
                        shareholder_code,
                        remark
                    )
                )
                
                total_profit += Decimal(str(profit_loss))
                total_records += 1
            
            # 更新汇总统计 - 只统计国债利息收入（含时间段）
            bond_records = 0
            bond_profit = Decimal('0')
            dates = []
            
            for record in records:
                stock_name = record[6] if len(record) > 6 else ''
                trade_date = record[3] if len(record) > 3 else ''
                
                if trade_date:
                    dates.append(trade_date)
                
                if stock_name and len(stock_name) > 0 and stock_name[0].isalpha():
                    remark = record[15] if len(record) > 15 else ''
                    
                    if '融券购回:' in remark:
                        try:
                            interest_str = remark.split('融券购回:')[1].split('实际占款')[0].strip()
                            interest = Decimal(interest_str)
                            bond_profit += interest
                            bond_records += 1
                        except:
                            pass
            
            date_range = ""
            if dates:
                min_date = min(dates)
                max_date = max(dates)
                if min_date == max_date:
                    date_range = f"日期: {min_date}"
                else:
                    date_range = f"日期范围: {min_date} 至 {max_date}"
            
            summary_text = f"国债记录: {bond_records} 条，国债利息收入: {bond_profit:.2f} 元 | {date_range}"
            if bond_profit >= 0:
                self.execution_summary.config(text=summary_text, foreground='green')
            else:
                self.execution_summary.config(text=summary_text, foreground='red')
            
            if hasattr(self, 'halfyear_labels'):
                self.update_overview()
            
        except Exception as e:
            error_msg = f"资金计划 - 刷新交易记录列表失败: {str(e)}"
            logging.error(error_msg)
            if hasattr(self, 'exec_result'):
                self.exec_result.config(text=f"刷新失败: {str(e)}", foreground='red')
    
    def delete_execution_record(self):
        try:
            selected_items = self.execution_tree.selection()
            
            if not selected_items:
                messagebox.showwarning("提示", "请选择要删除的记录")
                return
            
            if messagebox.askyesno("确认删除", f"确定要删除选中的 {len(selected_items)} 条记录吗？"):
                success_count = 0
                for record_id in selected_items:
                    if FundTradeRecordRepository.delete_record(record_id):
                        success_count += 1
                
                message = f"资金计划 - 成功删除 {success_count} 条交易记录"
                logging.info(message)
                self.exec_result.config(text=message, foreground='green')
                
                # 刷新列表和整体计划
                self.refresh_execution_list()
                self.update_overview()
            
        except Exception as e:
            error_msg = f"资金计划 - 删除交易记录失败: {str(e)}"
            logging.error(error_msg)
            self.exec_result.config(text=f"删除失败: {str(e)}", foreground='red')
    
    def load_fund_plan_data(self):
        self.init_fund_entry.delete(0, tk.END)
        self.init_fund_entry.insert(0, f"{self.fund_plan_data['initial_fund']:.2f}")
        
        self.yearly_loss_scale.set(self.fund_plan_data['yearly_max_loss'])
        self.yearly_loss_label.config(text=f"{self.fund_plan_data['yearly_max_loss']}%")
        
        self.first_half_scale.set(self.fund_plan_data['halfyear']['first'])
        self.first_half_label.config(text=f"{self.fund_plan_data['halfyear']['first']}%")
        
        self.second_half_scale.set(self.fund_plan_data['halfyear']['second'])
        self.second_half_label.config(text=f"{self.fund_plan_data['halfyear']['second']}%")
        
        self.quarter_scales['Q1'].set(self.fund_plan_data['quarter']['q1'])
        self.quarter_tab_labels['Q1'].config(text=f"{self.fund_plan_data['quarter']['q1']}%")
        
        self.quarter_scales['Q2'].set(self.fund_plan_data['quarter']['q2'])
        self.quarter_tab_labels['Q2'].config(text=f"{self.fund_plan_data['quarter']['q2']}%")
        
        self.quarter_scales['Q3'].set(self.fund_plan_data['quarter']['q3'])
        self.quarter_tab_labels['Q3'].config(text=f"{self.fund_plan_data['quarter']['q3']}%")
        
        self.quarter_scales['Q4'].set(self.fund_plan_data['quarter']['q4'])
        self.quarter_tab_labels['Q4'].config(text=f"{self.fund_plan_data['quarter']['q4']}%")
    
    def load_plan_from_db(self, user_id):
        plan_data = FundPlanRepository.load_plan(user_id)
        if plan_data:
            self.fund_plan_data['initial_fund'] = Decimal(str(plan_data['initial_fund']))
            self.fund_plan_data['year'] = plan_data['year']
            self.fund_plan_data['yearly_max_loss'] = plan_data['yearly_max_loss']
            self.fund_plan_data['halfyear'] = plan_data['halfyear']
            self.fund_plan_data['quarter'] = plan_data['quarter']
            self.fund_plan_data['month'] = plan_data['month']
            self.fund_plan_data['day'] = plan_data['day']
        elif self.current_account:
            self.fund_plan_data['initial_fund'] = self.current_account.total_assets
            self.fund_plan_data['year'] = datetime.now().year
        
        self.init_fund_entry.delete(0, tk.END)
        self.init_fund_entry.insert(0, f"{self.fund_plan_data['initial_fund']:.2f}")
        
        self.year_entry.delete(0, tk.END)
        self.year_entry.insert(0, str(self.fund_plan_data['year']))
        
        self.yearly_loss_scale.set(self.fund_plan_data['yearly_max_loss'])
        self.yearly_loss_label.config(text=f"{self.fund_plan_data['yearly_max_loss']}%")
        
        self.first_half_scale.set(self.fund_plan_data['halfyear']['first'])
        self.first_half_label.config(text=f"{self.fund_plan_data['halfyear']['first']}%")
        
        self.second_half_scale.set(self.fund_plan_data['halfyear']['second'])
        self.second_half_label.config(text=f"{self.fund_plan_data['halfyear']['second']}%")
        
        self.quarter_scales['Q1'].set(self.fund_plan_data['quarter']['q1'])
        self.quarter_tab_labels['Q1'].config(text=f"{self.fund_plan_data['quarter']['q1']}%")
        
        self.quarter_scales['Q2'].set(self.fund_plan_data['quarter']['q2'])
        self.quarter_tab_labels['Q2'].config(text=f"{self.fund_plan_data['quarter']['q2']}%")
        
        self.quarter_scales['Q3'].set(self.fund_plan_data['quarter']['q3'])
        self.quarter_tab_labels['Q3'].config(text=f"{self.fund_plan_data['quarter']['q3']}%")
        
        self.quarter_scales['Q4'].set(self.fund_plan_data['quarter']['q4'])
        self.quarter_tab_labels['Q4'].config(text=f"{self.fund_plan_data['quarter']['q4']}%")
        
        months = ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月']
        for month in months:
            val = self.fund_plan_data['month'].get(str(int(month[:-1])), 0)
            self.month_entries[month].delete(0, tk.END)
            self.month_entries[month].insert(0, str(val))
        
        self.update_overview()
    
    def create_fund_management_tab(self, parent):
        main_frame = ttk.Frame(parent, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        left_frame = ttk.Frame(main_frame, padding="10")
        left_frame.pack(side=tk.LEFT, fill=tk.Y)
        
        right_frame = ttk.Frame(main_frame, padding="10")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        right_frame.columnconfigure(0, weight=1)
        
        ttk.Label(left_frame, text="账户管理", font=('Arial', 14, 'bold')).pack(pady=(0, 10))
        
        ttk.Label(left_frame, text="用户ID:").pack(anchor=tk.W)
        self.user_id_entry = ttk.Entry(left_frame, textvariable=self.user_id_var, width=25)
        self.user_id_entry.pack(pady=5)
        
        button_frame = ttk.Frame(left_frame)
        button_frame.pack(fill=tk.X)
        ttk.Button(button_frame, text="创建账户", command=self.create_account).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="加载账户", command=self.load_account).pack(side=tk.LEFT, padx=2)
        
        self.account_info_frame = ttk.LabelFrame(left_frame, text="账户信息", padding="10")
        self.account_info_frame.pack(fill=tk.X, pady=10)
        
        self.account_id_label = ttk.Label(self.account_info_frame, text="账户ID: ")
        self.account_id_label.pack(anchor=tk.W)
        self.available_label = ttk.Label(self.account_info_frame, text="可用余额: ")
        self.available_label.pack(anchor=tk.W)
        self.frozen_label = ttk.Label(self.account_info_frame, text="冻结余额: ")
        self.frozen_label.pack(anchor=tk.W)
        self.total_label = ttk.Label(self.account_info_frame, text="总资产: ")
        self.total_label.pack(anchor=tk.W)
        self.status_label = ttk.Label(self.account_info_frame, text="状态: ")
        self.status_label.pack(anchor=tk.W)
        
        ttk.Label(left_frame, text="资金操作", font=('Arial', 14, 'bold')).pack(pady=(10, 10))
        
        ttk.Label(left_frame, text="金额:").pack(anchor=tk.W)
        self.amount_entry = ttk.Entry(left_frame, width=25)
        self.amount_entry.pack(pady=5)
        
        ttk.Label(left_frame, text="订单ID:").pack(anchor=tk.W)
        self.order_id_entry = ttk.Entry(left_frame, width=25)
        self.order_id_entry.pack(pady=5)
        
        action_frame = ttk.Frame(left_frame)
        action_frame.pack(fill=tk.X)
        ttk.Button(action_frame, text="入金", command=self.deposit, width=8).pack(side=tk.LEFT, padx=2)
        ttk.Button(action_frame, text="出金", command=self.withdraw, width=8).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(left_frame, text="冻结", command=self.freeze).pack(fill=tk.X, pady=5)
        ttk.Button(left_frame, text="解冻", command=self.unfreeze).pack(fill=tk.X, pady=5)
        ttk.Button(left_frame, text="交易结算", command=self.settle).pack(fill=tk.X, pady=5)
        
        notebook = ttk.Notebook(right_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        trans_tab = ttk.Frame(notebook)
        holding_tab = ttk.Frame(notebook)
        
        notebook.add(trans_tab, text="资金流水")
        notebook.add(holding_tab, text="持仓表")
        
        self.trans_tree = ttk.Treeview(trans_tab, columns=('日期', '证券代码', '证券名称', '业务名称', '发生金额', '成交价格', '成交数量', '剩余金额', '股东代码', '备注'), show='headings', height=12)
        self.trans_tree.heading('日期', text='成交日期')
        self.trans_tree.heading('证券代码', text='证券代码')
        self.trans_tree.heading('证券名称', text='证券名称')
        self.trans_tree.heading('业务名称', text='业务名称')
        self.trans_tree.heading('发生金额', text='发生金额')
        self.trans_tree.heading('成交价格', text='成交价格')
        self.trans_tree.heading('成交数量', text='成交数量')
        self.trans_tree.heading('剩余金额', text='剩余金额')
        self.trans_tree.heading('股东代码', text='股东代码')
        self.trans_tree.heading('备注', text='备注')
        
        for col in self.trans_tree['columns']:
            self.trans_tree.column(col, width=80, stretch=True)
        
        trans_scroll_y = ttk.Scrollbar(trans_tab, orient=tk.VERTICAL, command=self.trans_tree.yview)
        trans_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.trans_tree.configure(yscrollcommand=trans_scroll_y.set)
        
        trans_scroll_x = ttk.Scrollbar(trans_tab, orient=tk.HORIZONTAL, command=self.trans_tree.xview)
        trans_scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.trans_tree.configure(xscrollcommand=trans_scroll_x.set)
        
        self.trans_tree.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(trans_tab, text="刷新记录", command=self.load_transactions).pack(pady=5)
        
        self.holding_tree = ttk.Treeview(holding_tab, columns=('代码', '名称', '长简称', '数量', '可卖', '今买', '今卖', '成本', '现价', '市值', '盈亏', '盈亏%', '仓位%', '股东代码'), show='headings', height=12)
        self.holding_tree.heading('代码', text='证券代码')
        self.holding_tree.heading('名称', text='证券名称')
        self.holding_tree.heading('长简称', text='长简称')
        self.holding_tree.heading('数量', text='证券数量')
        self.holding_tree.heading('可卖', text='可卖数量')
        self.holding_tree.heading('今买', text='今买数量')
        self.holding_tree.heading('今卖', text='今卖数量')
        self.holding_tree.heading('成本', text='参考成本价')
        self.holding_tree.heading('现价', text='当前价')
        self.holding_tree.heading('市值', text='最新市值')
        self.holding_tree.heading('盈亏', text='参考浮动盈亏')
        self.holding_tree.heading('盈亏%', text='参考盈亏比例%')
        self.holding_tree.heading('仓位%', text='仓位(%)')
        self.holding_tree.heading('股东代码', text='股东代码')
        
        for col in self.holding_tree['columns']:
            self.holding_tree.column(col, width=60, stretch=True)
        
        holding_scroll_y = ttk.Scrollbar(holding_tab, orient=tk.VERTICAL, command=self.holding_tree.yview)
        holding_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.holding_tree.configure(yscrollcommand=holding_scroll_y.set)
        
        holding_scroll_x = ttk.Scrollbar(holding_tab, orient=tk.HORIZONTAL, command=self.holding_tree.xview)
        holding_scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.holding_tree.configure(xscrollcommand=holding_scroll_x.set)
        
        self.holding_tree.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(holding_tab, text="刷新持仓", command=self.load_holdings).pack(pady=5)
    
    def create_data_maintenance_tab(self, parent):
        main_frame = ttk.Frame(parent, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="数据导入", font=('Arial', 14, 'bold')).pack(pady=(0, 15))
        
        import_frame = ttk.LabelFrame(main_frame, text="证券数据导入", padding="15")
        import_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Label(import_frame, text="用户ID:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        ttk.Entry(import_frame, textvariable=self.user_id_var, width=25).grid(row=0, column=1, pady=5)
        
        button_frame = ttk.Frame(import_frame)
        button_frame.grid(row=1, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="导入资金流水", command=self.import_fund_flow, width=15).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="导入资金股份", command=self.import_fund_stock, width=15).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="导入历史成交", command=self.import_historical_trade, width=15).pack(side=tk.LEFT, padx=10)
        
        ttk.Label(import_frame, text="文件目录:").grid(row=2, column=0, sticky=tk.W, padx=(0, 10))
        self.data_dir_label = ttk.Label(import_frame, text="D:\\jiankongwenjian\\zijin_guanli\\data")
        self.data_dir_label.grid(row=2, column=1, sticky=tk.W)
        
        ttk.Button(import_frame, text="浏览目录", command=self.browse_data_dir).grid(row=2, column=2, padx=10)
        
        ttk.Label(main_frame, text="数据管理", font=('Arial', 14, 'bold')).pack(pady=(20, 15))
        
        manage_frame = ttk.LabelFrame(main_frame, text="数据库管理", padding="15")
        manage_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Button(manage_frame, text="清空所有数据", command=self.clear_all_data, width=20).pack(pady=5)
        ttk.Button(manage_frame, text="资金流水清洗", command=self.clean_transactions, width=20).pack(pady=5)
        ttk.Button(manage_frame, text="删除资金流水", command=self.open_delete_transaction_window, width=20).pack(pady=5)
        ttk.Button(manage_frame, text="回收站管理", command=self.open_recycle_bin_window, width=20).pack(pady=5)
        ttk.Button(manage_frame, text="查看数据库状态", command=self.check_db_status, width=20).pack(pady=5)
        
        status_frame = ttk.LabelFrame(main_frame, text="导入状态", padding="15")
        status_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.import_status_text = scrolledtext.ScrolledText(status_frame, wrap=tk.WORD, width=80, height=15)
        self.import_status_text.pack(pady=5)
        self.import_status_text.insert(tk.END, "准备就绪\n")
    
    def create_log_tab(self, parent):
        main_frame = ttk.Frame(parent, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(main_frame, wrap=tk.WORD, width=100, height=40)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        self.log_text.insert(tk.END, "=== 股票交易系统 - 资金管理日志 ===\n")
        self.log_text.insert(tk.END, "程序启动成功！\n\n")
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(button_frame, text="清空日志", command=self.clear_log).pack(side=tk.LEFT)
        ttk.Button(button_frame, text="保存日志", command=self.save_log).pack(side=tk.RIGHT)
    
    def create_account(self):
        user_id = self.user_id_var.get().strip()
        if not user_id:
            messagebox.showerror("错误", "请输入用户ID")
            return
        
        account = self.fund_manager.create_account(user_id)
        self.current_account = account
        self.update_account_display()
        messagebox.showinfo("成功", f"账户创建成功\n账户ID: {account.account_id}")
    
    def load_account(self):
        user_id = self.user_id_var.get().strip()
        if not user_id:
            messagebox.showerror("错误", "请输入用户ID")
            return
        
        account = self.fund_manager.get_account_by_user_id(user_id)
        if not account:
            messagebox.showwarning("提示", "账户不存在，请先创建")
            return
        
        self.current_account = account
        self.update_account_display()
        self.load_transactions()
        self.load_holdings()
        self.load_plan_from_db(user_id)
    
    def update_account_display(self):
        if self.current_account:
            self.account_id_label.config(text=f"账户ID: {self.current_account.account_id}")
            self.available_label.config(text=f"可用余额: {self.current_account.available_balance}")
            self.frozen_label.config(text=f"冻结余额: {self.current_account.frozen_balance}")
            self.total_label.config(text=f"总资产: {self.current_account.total_assets}")
            self.status_label.config(text=f"状态: {self.current_account.status.value}")
        else:
            self.account_id_label.config(text="账户ID: ")
            self.available_label.config(text="可用余额: ")
            self.frozen_label.config(text="冻结余额: ")
            self.total_label.config(text="总资产: ")
            self.status_label.config(text="状态: ")
    
    def get_amount(self):
        amount_str = self.amount_entry.get().strip()
        if not amount_str:
            messagebox.showerror("错误", "请输入金额")
            return None
        
        try:
            return Decimal(amount_str.replace(',', ''))
        except:
            messagebox.showerror("错误", "金额格式不正确")
            return None
    
    def deposit(self):
        if not self.current_account:
            messagebox.showerror("错误", "请先创建或加载账户")
            return
        
        amount = self.get_amount()
        if amount is None:
            return
        
        result = self.fund_manager.deposit(self.current_account.account_id, amount)
        if result.success:
            messagebox.showinfo("成功", result.message)
            self.load_account()
        else:
            messagebox.showerror("失败", result.message)
    
    def withdraw(self):
        if not self.current_account:
            messagebox.showerror("错误", "请先创建或加载账户")
            return
        
        amount = self.get_amount()
        if amount is None:
            return
        
        result = self.fund_manager.withdraw(self.current_account.account_id, amount)
        if result.success:
            messagebox.showinfo("成功", result.message)
            self.load_account()
        else:
            messagebox.showerror("失败", result.message)
    
    def freeze(self):
        if not self.current_account:
            messagebox.showerror("错误", "请先创建或加载账户")
            return
        
        amount = self.get_amount()
        if amount is None:
            return
        
        order_id = self.order_id_entry.get().strip()
        if not order_id:
            messagebox.showerror("错误", "请输入订单ID")
            return
        
        result = self.fund_manager.freeze_funds(self.current_account.account_id, amount, order_id)
        if result.success:
            messagebox.showinfo("成功", result.message)
            self.load_account()
        else:
            messagebox.showerror("失败", result.message)
    
    def unfreeze(self):
        if not self.current_account:
            messagebox.showerror("错误", "请先创建或加载账户")
            return
        
        amount = self.get_amount()
        if amount is None:
            return
        
        order_id = self.order_id_entry.get().strip()
        if not order_id:
            messagebox.showerror("错误", "请输入订单ID")
            return
        
        result = self.fund_manager.unfreeze_funds(self.current_account.account_id, amount, order_id)
        if result.success:
            messagebox.showinfo("成功", result.message)
            self.load_account()
        else:
            messagebox.showerror("失败", result.message)
    
    def settle(self):
        if not self.current_account:
            messagebox.showerror("错误", "请先创建或加载账户")
            return
        
        amount = self.get_amount()
        if amount is None:
            return
        
        order_id = self.order_id_entry.get().strip()
        if not order_id:
            messagebox.showerror("错误", "请输入订单ID")
            return
        
        result = self.fund_manager.settle_trade(self.current_account.account_id, amount, order_id)
        if result.success:
            messagebox.showinfo("成功", result.message)
            self.load_account()
        else:
            messagebox.showerror("失败", result.message)
    
    def load_transactions(self):
        if not self.current_account:
            return
        
        for item in self.trans_tree.get_children():
            self.trans_tree.delete(item)
        
        transactions = self.fund_manager.get_transactions(self.current_account.account_id)
        for t in transactions:
            self.trans_tree.insert('', tk.END, values=(
                t.created_at.strftime('%Y-%m-%d') if t.created_at else '',
                t.stock_code or '',
                t.stock_name or '',
                t.business_name or '',
                str(t.amount) if t.amount else '',
                t.price or '',
                t.quantity or '',
                t.remaining_balance or '',
                t.shareholder_code or '',
                t.remark or ''
            ))
    
    def load_holdings(self):
        if not self.current_account:
            return
        
        for item in self.holding_tree.get_children():
            self.holding_tree.delete(item)
        
        holdings = self.fund_manager.get_holdings(self.current_account.account_id)
        for h in holdings:
            self.holding_tree.insert('', tk.END, values=(
                h['stock_code'],
                h['stock_name'],
                h.get('short_name', ''),
                str(h['quantity']),
                str(h['sellable_quantity']),
                str(h.get('today_buy_quantity', '0')),
                str(h.get('today_sell_quantity', '0')),
                str(h['cost_price']),
                str(h['current_price']),
                str(h['market_value']),
                str(h['profit_loss']),
                str(h['profit_ratio']),
                str(h['position_ratio']),
                h.get('shareholder_code', '')
            ))
    
    def browse_data_dir(self):
        path = filedialog.askdirectory(title="选择数据目录")
        if path:
            self.data_dir_label.config(text=path)
    
    def import_historical_trade(self):
        user_id = self.user_id_var.get().strip()
        if not user_id:
            messagebox.showerror("错误", "请输入用户ID")
            return
        
        account = self.fund_manager.get_account_by_user_id(user_id)
        if not account:
            account = self.fund_manager.create_account(user_id)
        
        file_path = filedialog.askopenfilename(
            title="选择历史成交文件",
            filetypes=[("Excel文件", "*.xls"), ("Excel文件", "*.xlsx"), ("所有文件", "*.*")],
            initialdir=r'D:\jiankongwenjian\zijin_guanli\data'
        )
        
        if not file_path:
            return
        
        if not os.path.exists(file_path):
            messagebox.showerror("错误", "文件不存在")
            return
        
        self._import_historical_trade_file(user_id, account.account_id, file_path)
        
        self.refresh_execution_list()
        
        self.import_status_text.insert(tk.END, f"[{datetime.now()}] 历史成交导入完成\n")
        self.import_status_text.see(tk.END)
        
        messagebox.showinfo("成功", "历史成交导入完成")
    
    def _import_historical_trade_file(self, user_id, account_id, file_path):
        status = self.import_status_text
        
        encodings = ['gbk', 'utf-8-sig', 'utf-8']
        content = None
        for enc in encodings:
            try:
                with open(file_path, 'r', encoding=enc, errors='replace') as f:
                    content = f.read()
                status.insert(tk.END, f"[{datetime.now()}] 使用编码 {enc} 读取历史成交文件\n")
                status.see(tk.END)
                break
            except:
                continue
        
        if content is None:
            status.insert(tk.END, f"[{datetime.now()}] 无法读取历史成交文件\n")
            status.see(tk.END)
            return
        
        lines = content.splitlines()
        
        processed_count = 0
        skipped_duplicate_count = 0
        skipped_error_count = 0
        
        for line in lines:
            line = line.strip()
            if not line or '\t' not in line:
                continue
            
            parts = [self._clean_excel_value(p) for p in line.split('\t')]
            if len(parts) < 13:
                continue
            
            if '成交日期' in parts[0]:
                continue
            
            try:
                trade_date_str = str(parts[0]).strip()
                trade_date_str = ''.join(filter(str.isdigit, trade_date_str))
                if len(trade_date_str) >= 8:
                    trade_date_str = trade_date_str[:8]
                    trade_date = f"{trade_date_str[:4]}-{trade_date_str[4:6]}-{trade_date_str[6:8]}"
                else:
                    trade_date = datetime.now().strftime('%Y-%m-%d')
                
                trade_time = str(parts[1]).strip()
                stock_code = str(parts[2]).strip()
                stock_name = str(parts[3]).strip()
                short_name = str(parts[4]).strip()
                trade_direction = str(parts[5]).strip()
                trade_price = float(parts[6]) if parts[6].strip() else 0
                trade_quantity = float(parts[7]) if parts[7].strip() else 0
                trade_amount = float(parts[8]) if parts[8].strip() else 0
                trade_no = str(parts[9]).strip()
                order_no = str(parts[10]).strip()
                shareholder_code = str(parts[11]).strip()
                remark = str(parts[12]).strip() if len(parts) > 12 else ''
                
                unique_key = f"{trade_date}_{trade_time}_{stock_code}_{trade_no}"
                
                if FundTradeRecordRepository.record_exists(account_id, unique_key):
                    skipped_duplicate_count += 1
                    continue
                
                profit_loss = self._calculate_profit_loss(trade_direction, trade_price, trade_quantity, trade_amount)
                
                FundTradeRecordRepository.add_record(
                    user_id=user_id,
                    account_id=account_id,
                    trade_date=trade_date,
                    trade_time=trade_time,
                    stock_code=stock_code,
                    stock_name=stock_name,
                    short_name=short_name,
                    trade_direction=trade_direction,
                    trade_price=trade_price,
                    trade_quantity=trade_quantity,
                    trade_amount=trade_amount,
                    trade_no=trade_no,
                    order_no=order_no,
                    shareholder_code=shareholder_code,
                    remark=remark,
                    profit_loss=profit_loss,
                    unique_key=unique_key
                )
                
                processed_count += 1
            except Exception as e:
                skipped_error_count += 1
                status.insert(tk.END, f"[{datetime.now()}] 跳过错误行: {str(e)}\n")
                status.see(tk.END)
        
        status.insert(tk.END, f"[{datetime.now()}] 历史成交导入完成: 新增 {processed_count} 条, 跳过重复 {skipped_duplicate_count} 条, 跳过错误 {skipped_error_count} 条\n")
        status.see(tk.END)
    
    def _calculate_profit_loss(self, direction, price, quantity, amount):
        if direction == '买入':
            return -abs(amount)
        elif direction == '卖出':
            return abs(amount)
        return 0
    
    def import_fund_flow(self):
        user_id = self.user_id_var.get().strip()
        if not user_id:
            messagebox.showerror("错误", "请输入用户ID")
            return
        
        account = self.fund_manager.get_account_by_user_id(user_id)
        if not account:
            account = self.fund_manager.create_account(user_id)
        
        file_path = filedialog.askopenfilename(
            title="选择资金流水文件",
            filetypes=[("Excel文件", "*.xls"), ("Excel文件", "*.xlsx"), ("所有文件", "*.*")],
            initialdir=r'D:\jiankongwenjian\zijin_guanli\data'
        )
        
        if not file_path:
            return
        
        if not os.path.exists(file_path):
            messagebox.showerror("错误", "文件不存在")
            return
        
        self._import_fund_flow_file(account, file_path)
        
        self.current_account = self.fund_manager.get_account(account.account_id)
        self.update_account_display()
        self.load_transactions()
        
        self.import_status_text.insert(tk.END, f"[{datetime.now()}] 资金流水导入完成（不改变资金总额）\n")
        self.import_status_text.see(tk.END)
        
        messagebox.showinfo("成功", "资金流水导入完成（不改变资金总额）")
    
    def _import_fund_flow_file(self, account, file_path):
        status = self.import_status_text
        
        encodings = ['gbk', 'utf-8-sig', 'utf-8']
        content = None
        for enc in encodings:
            try:
                with open(file_path, 'r', encoding=enc, errors='replace') as f:
                    content = f.read()
                status.insert(tk.END, f"[{datetime.now()}] 使用编码 {enc} 读取资金流水文件\n")
                status.see(tk.END)
                break
            except:
                continue
        
        if content is None:
            status.insert(tk.END, f"[{datetime.now()}] 无法读取资金流水文件\n")
            status.see(tk.END)
            return
        
        lines = content.splitlines()
        
        processed_count = 0
        skipped_count = 0
        
        for line in lines:
            line = line.strip()
            if not line or '\t' not in line:
                continue
            
            parts = [self._clean_excel_value(p) for p in line.split('\t')]
            if len(parts) < 7:
                continue
            
            if '成交日期' in parts[0]:
                continue
            
            trade_date_str = str(parts[0]).strip()
            trade_time = datetime.now()
            if len(trade_date_str) >= 8:
                trade_date_str_clean = ''.join(filter(str.isdigit, trade_date_str))
                if len(trade_date_str_clean) >= 8:
                    trade_date_str_clean = trade_date_str_clean[:8]
                    try:
                        trade_time = datetime.strptime(trade_date_str_clean, '%Y%m%d')
                    except:
                        pass
            
            stock_code = str(parts[1]).strip() if len(parts) > 1 else ''
            stock_name = str(parts[2]).strip() if len(parts) > 2 else ''
            short_name = str(parts[3]).strip() if len(parts) > 3 else ''
            
            price = ''
            if len(parts) > 4:
                try:
                    price = str(Decimal(str(parts[4]).replace(',', '')))
                except:
                    price = str(parts[4]).strip()
            
            quantity = ''
            if len(parts) > 5:
                try:
                    quantity = str(Decimal(str(parts[5]).replace(',', '')))
                except:
                    quantity = str(parts[5]).strip()
            
            business_name = str(parts[6]).strip() if len(parts) > 6 else ''
            
            amount_val = None
            if len(parts) > 7:
                try:
                    val = Decimal(str(parts[7]).replace(',', ''))
                    if abs(val) > 0.01 and abs(val) < Decimal('100000000'):
                        amount_val = val
                except:
                    pass
            
            if amount_val is None and len(parts) > 5:
                try:
                    val = Decimal(str(parts[5]).replace(',', ''))
                    if abs(val) > 0.01 and abs(val) < Decimal('100000000'):
                        amount_val = val
                except:
                    pass
            
            if amount_val is not None:
                t_type = 'DEPOSIT' if amount_val > 0 else 'WITHDRAW'
                
                remaining_balance = ''
                if len(parts) > 8:
                    try:
                        remaining_balance = str(Decimal(str(parts[8]).replace(',', '')))
                    except:
                        remaining_balance = str(parts[8]).strip()
                
                shareholder_code = str(parts[9]).strip() if len(parts) > 9 else ''
                currency = str(parts[10]).strip() if len(parts) > 10 else ''
                remark = str(parts[11]).strip() if len(parts) > 11 else ''
                
                unique_key = f"{trade_time.strftime('%Y%m%d')}_{stock_code}_{business_name}_{abs(amount_val)}"
                
                if self.fund_manager.transaction_exists(account.account_id, unique_key):
                    skipped_count += 1
                    continue
                
                self.fund_manager.record_transaction(
                    account.account_id,
                    abs(amount_val),
                    t_type,
                    business_name,
                    trade_time,
                    stock_code,
                    stock_name,
                    short_name,
                    price,
                    quantity,
                    business_name,
                    remaining_balance,
                    shareholder_code,
                    currency,
                    remark,
                    unique_key
                )
                processed_count += 1
        
        status.insert(tk.END, f"[{datetime.now()}] 资金流水导入完成: 新增 {processed_count} 条, 跳过重复 {skipped_count} 条\n")
        status.see(tk.END)
    
    def import_fund_stock(self):
        user_id = self.user_id_var.get().strip()
        if not user_id:
            messagebox.showerror("错误", "请输入用户ID")
            return
        
        account = self.fund_manager.get_account_by_user_id(user_id)
        if not account:
            account = self.fund_manager.create_account(user_id)
        
        file_path = filedialog.askopenfilename(
            title="选择资金股份文件",
            filetypes=[("Excel文件", "*.xls"), ("Excel文件", "*.xlsx"), ("所有文件", "*.*")],
            initialdir=r'D:\jiankongwenjian\zijin_guanli\data'
        )
        
        if not file_path:
            return
        
        if not os.path.exists(file_path):
            messagebox.showerror("错误", "文件不存在")
            return
        
        self._import_fund_stock_file(account, file_path)
        
        self.current_account = self.fund_manager.get_account(account.account_id)
        self.update_account_display()
        self.load_holdings()
        
        self.import_status_text.insert(tk.END, f"[{datetime.now()}] 资金股份导入完成\n")
        self.import_status_text.see(tk.END)
        
        messagebox.showinfo("成功", "资金股份导入完成")
    
    def _clean_excel_value(self, value):
        s = str(value).strip()
        if s.startswith('="') and s.endswith('"'):
            return s[2:-1].strip()
        if s.startswith('='):
            return s[1:].strip()
        if s.startswith('"') and s.endswith('"'):
            return s[1:-1].strip()
        return s
    
    def _import_fund_stock_file(self, account, file_path):
        status = self.import_status_text
        lines = None
        
        encodings = ['gbk', 'utf-8-sig', 'utf-8']
        for enc in encodings:
            try:
                with open(file_path, 'r', encoding=enc, errors='replace') as f:
                    content = f.read()
                lines = content.splitlines()
                status.insert(tk.END, f"[{datetime.now()}] 使用编码 {enc} 读取成功，共 {len(lines)} 行\n")
                status.see(tk.END)
                break
            except Exception as e:
                continue
        
        if lines is None:
            status.insert(tk.END, f"[{datetime.now()}] 无法读取文件\n")
            status.see(tk.END)
            return
        
        balance_found = False
        holding_count = 0
        
        in_balance_header = False
        in_holding_header = False
        
        for idx, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            
            if '\t' in line:
                parts = [self._clean_excel_value(p) for p in line.split('\t')]
            else:
                parts = [self._clean_excel_value(p) for p in line.split()]
            
            if not parts or len(parts) == 0:
                continue
            
            first = str(parts[0])
            
            if '币种' in first and not balance_found:
                in_balance_header = True
                status.insert(tk.END, f"[{datetime.now()}] 找到资金表头: {first}\n")
                status.see(tk.END)
                continue
            
            if in_balance_header and not balance_found:
                if len(parts) >= 6:
                    try:
                        balance_val = Decimal(str(parts[1]).replace(',', ''))
                        available_val = Decimal(str(parts[2]).replace(',', ''))
                        market_val = Decimal(str(parts[4]).replace(',', ''))
                        total_val = Decimal(str(parts[5]).replace(',', ''))
                        
                        account.available_balance = available_val
                        account.frozen_balance = market_val
                        account.total_assets = total_val
                        
                        if FundRepository.update_account(account):
                            status.insert(tk.END, f"[{datetime.now()}] 账户资金更新成功: 可用={available_val}, 市值={market_val}, 总资产={total_val}\n")
                        else:
                            status.insert(tk.END, f"[{datetime.now()}] 账户资金更新失败\n")
                        status.see(tk.END)
                        balance_found = True
                        in_balance_header = False
                    except Exception as e:
                        status.insert(tk.END, f"[{datetime.now()}] 解析资金数据行失败: {e} - 数据: {parts[:6]}\n")
                        status.see(tk.END)
                        in_balance_header = False
                continue
            
            if '证券代码' in first:
                self.fund_manager.clear_holdings(account.account_id)
                in_holding_header = True
                status.insert(tk.END, f"[{datetime.now()}] 找到持仓表头，清空原有持仓\n")
                status.see(tk.END)
                continue
            
            if in_holding_header:
                if len(parts) < 2:
                    continue
                
                try:
                    stock_code = str(parts[0]).strip()
                    stock_name = str(parts[1]).strip() if len(parts) > 1 else ''
                    short_name = str(parts[2]).strip() if len(parts) > 2 else ''
                    
                    quantity = Decimal(str(parts[3]).replace(',', '')) if len(parts) > 3 else Decimal('0')
                    sellable_quantity = Decimal(str(parts[4]).replace(',', '')) if len(parts) > 4 else Decimal('0')
                    today_buy_quantity = Decimal(str(parts[5]).replace(',', '')) if len(parts) > 5 else Decimal('0')
                    today_sell_quantity = Decimal(str(parts[6]).replace(',', '')) if len(parts) > 6 else Decimal('0')
                    cost_price = Decimal(str(parts[7]).replace(',', '')) if len(parts) > 7 else Decimal('0')
                    current_price = Decimal(str(parts[8]).replace(',', '')) if len(parts) > 8 else Decimal('0')
                    market_value = Decimal(str(parts[9]).replace(',', '')) if len(parts) > 9 else Decimal('0')
                    profit_loss = Decimal(str(parts[10]).replace(',', '')) if len(parts) > 10 else Decimal('0')
                    profit_ratio = Decimal(str(parts[11]).replace(',', '')) if len(parts) > 11 else Decimal('0')
                    position_ratio = Decimal(str(parts[12]).replace(',', '')) if len(parts) > 12 else Decimal('0')
                    shareholder_code = str(parts[13]).strip() if len(parts) > 13 else None
                    
                    self.fund_manager.save_holding(
                        account.account_id,
                        stock_code,
                        stock_name,
                        short_name,
                        quantity,
                        sellable_quantity,
                        today_buy_quantity,
                        today_sell_quantity,
                        cost_price,
                        current_price,
                        market_value,
                        profit_loss,
                        profit_ratio,
                        position_ratio,
                        shareholder_code
                    )
                    holding_count += 1
                except Exception as e:
                    status.insert(tk.END, f"[{datetime.now()}] 解析持仓行失败: {line[:50]}... - {e}\n")
                    status.see(tk.END)
                    continue
        
        if balance_found:
            status.insert(tk.END, f"[{datetime.now()}] ✓ 资金信息更新完成\n")
        else:
            status.insert(tk.END, f"[{datetime.now()}] ⚠️ 未找到有效的资金数据（'币种'后的数据行）\n")
        
        if holding_count > 0:
            status.insert(tk.END, f"[{datetime.now()}] ✓ 持仓数据导入完成，共 {holding_count} 条\n")
        else:
            status.insert(tk.END, f"[{datetime.now()}] ⚠️ 未找到任何持仓数据（'证券代码'后的数据行）\n")
        
        status.see(tk.END)
    
    def clear_all_data(self):
        if messagebox.askyesno("确认", "确定要清空所有数据吗？此操作不可恢复！"):
            if os.path.exists(DB_PATH):
                os.remove(DB_PATH)
                messagebox.showinfo("成功", "数据库已清空")
                self.import_status_text.insert(tk.END, f"[{datetime.now()}] 数据库已清空\n")
                self.import_status_text.see(tk.END)
            else:
                messagebox.showinfo("提示", "数据库文件不存在")
    
    def clean_transactions(self):
        user_id = self.user_id_var.get().strip()
        if not user_id:
            messagebox.showwarning("警告", "请先输入用户ID")
            return
        
        account = self.fund_manager.get_account_by_user_id(user_id)
        if not account:
            messagebox.showwarning("警告", "账户不存在，请先创建账户")
            return
        
        if messagebox.askyesno("确认", "确定要清洗交易记录（删除重复）吗？"):
            deleted_count = self.fund_manager.clean_duplicate_transactions(account.account_id)
            messagebox.showinfo("成功", f"已删除 {deleted_count} 条重复交易记录")
            self.import_status_text.insert(tk.END, f"[{datetime.now()}] 交易记录清洗完成，删除重复 {deleted_count} 条\n")
            self.import_status_text.see(tk.END)
    
    def open_delete_transaction_window(self):
        user_id = self.user_id_var.get().strip()
        if not user_id:
            messagebox.showwarning("警告", "请先输入用户ID")
            return
        
        account = self.fund_manager.get_account_by_user_id(user_id)
        if not account:
            messagebox.showwarning("警告", "账户不存在，请先创建账户")
            return
        
        self.delete_trans_window = tk.Toplevel(self.root)
        self.delete_trans_window.title("删除交易记录")
        self.delete_trans_window.geometry("1000x600")
        self.delete_trans_window.minsize(800, 400)
        
        main_frame = ttk.Frame(self.delete_trans_window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.delete_trans_tree = ttk.Treeview(main_frame, columns=('日期', '证券代码', '证券名称', '业务名称', '发生金额', '成交价格', '成交数量', '剩余金额', '股东代码', '备注'), show='headings', height=15)
        self.delete_trans_tree.heading('日期', text='成交日期')
        self.delete_trans_tree.heading('证券代码', text='证券代码')
        self.delete_trans_tree.heading('证券名称', text='证券名称')
        self.delete_trans_tree.heading('业务名称', text='业务名称')
        self.delete_trans_tree.heading('发生金额', text='发生金额')
        self.delete_trans_tree.heading('成交价格', text='成交价格')
        self.delete_trans_tree.heading('成交数量', text='成交数量')
        self.delete_trans_tree.heading('剩余金额', text='剩余金额')
        self.delete_trans_tree.heading('股东代码', text='股东代码')
        self.delete_trans_tree.heading('备注', text='备注')
        
        for col in self.delete_trans_tree['columns']:
            self.delete_trans_tree.column(col, width=80, stretch=True)
        
        scroll_y = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.delete_trans_tree.yview)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.delete_trans_tree.configure(yscrollcommand=scroll_y.set)
        
        scroll_x = ttk.Scrollbar(main_frame, orient=tk.HORIZONTAL, command=self.delete_trans_tree.xview)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.delete_trans_tree.configure(xscrollcommand=scroll_x.set)
        
        self.delete_trans_tree.pack(fill=tk.BOTH, expand=True)
        
        self.delete_trans_tree.bind('<Double-1>', self.on_transaction_double_click)
        
        button_frame = ttk.Frame(self.delete_trans_window, padding="10")
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="刷新记录", command=lambda: self.load_delete_transactions(account.account_id)).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="删除选中", command=lambda: self.delete_selected_transaction(account.account_id)).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="关闭", command=self.delete_trans_window.destroy).pack(side=tk.RIGHT, padx=5)
        
        self.delete_transaction_map = {}
        self.load_delete_transactions(account.account_id)
    
    def load_delete_transactions(self, account_id):
        for item in self.delete_trans_tree.get_children():
            self.delete_trans_tree.delete(item)
        
        transactions = self.fund_manager.get_transactions(account_id)
        
        for t in transactions:
            date_str = t.created_at.strftime('%Y-%m-%d %H:%M:%S') if t.created_at else ''
            values = (
                date_str,
                t.stock_code or '',
                t.stock_name or '',
                t.business_name or '',
                str(t.amount),
                t.price or '',
                t.quantity or '',
                t.remaining_balance or '',
                t.shareholder_code or '',
                t.remark or ''
            )
            item_id = self.delete_trans_tree.insert('', tk.END, values=values)
            self.delete_transaction_map[item_id] = t.transaction_id
    
    def on_transaction_double_click(self, event):
        selected = self.delete_trans_tree.selection()
        if selected:
            user_id = self.user_id_var.get().strip()
            account = self.fund_manager.get_account_by_user_id(user_id)
            if account:
                self.delete_selected_transaction(account.account_id)
    
    def delete_selected_transaction(self, account_id):
        selected = self.delete_trans_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选中要删除的记录")
            return
        
        transaction_ids = []
        for item_id in selected:
            transaction_id = self.delete_transaction_map.get(item_id)
            if transaction_id:
                transaction_ids.append(transaction_id)
        
        if not transaction_ids:
            messagebox.showerror("错误", "无法获取交易记录ID")
            return
        
        count = len(transaction_ids)
        if messagebox.askyesno("确认删除", f"确定要删除选中的 {count} 条交易记录吗？删除后可在回收站恢复！"):
            success_count = 0
            for transaction_id in transaction_ids:
                if self.fund_manager.delete_transaction(transaction_id):
                    success_count += 1
            
            messagebox.showinfo("成功", f"已将 {success_count} 条交易记录移至回收站")
            self.load_delete_transactions(account_id)
    
    def open_recycle_bin_window(self):
        user_id = self.user_id_var.get().strip()
        if not user_id:
            messagebox.showwarning("警告", "请先输入用户ID")
            return
        
        account = self.fund_manager.get_account_by_user_id(user_id)
        if not account:
            messagebox.showwarning("警告", "账户不存在，请先创建账户")
            return
        
        self.recycle_bin_window = tk.Toplevel(self.root)
        self.recycle_bin_window.title("回收站管理")
        self.recycle_bin_window.geometry("1000x600")
        self.recycle_bin_window.minsize(800, 400)
        
        main_frame = ttk.Frame(self.recycle_bin_window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.recycle_tree = ttk.Treeview(main_frame, columns=('删除时间', '成交日期', '证券代码', '证券名称', '业务名称', '发生金额', '股东代码'), show='headings', height=15)
        self.recycle_tree.heading('删除时间', text='删除时间')
        self.recycle_tree.heading('成交日期', text='成交日期')
        self.recycle_tree.heading('证券代码', text='证券代码')
        self.recycle_tree.heading('证券名称', text='证券名称')
        self.recycle_tree.heading('业务名称', text='业务名称')
        self.recycle_tree.heading('发生金额', text='发生金额')
        self.recycle_tree.heading('股东代码', text='股东代码')
        
        for col in self.recycle_tree['columns']:
            self.recycle_tree.column(col, width=100, stretch=True)
        
        scroll_y = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.recycle_tree.yview)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.recycle_tree.configure(yscrollcommand=scroll_y.set)
        
        scroll_x = ttk.Scrollbar(main_frame, orient=tk.HORIZONTAL, command=self.recycle_tree.xview)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.recycle_tree.configure(xscrollcommand=scroll_x.set)
        
        self.recycle_tree.pack(fill=tk.BOTH, expand=True)
        
        button_frame = ttk.Frame(self.recycle_bin_window, padding="10")
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="刷新", command=lambda: self.load_recycle_bin(account.account_id)).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="恢复选中", command=lambda: self.restore_selected_from_recycle(account.account_id)).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="永久删除选中", command=lambda: self.permanently_delete_from_recycle()).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="清空回收站", command=lambda: self.clear_all_recycle_bin(account.account_id)).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="关闭", command=self.recycle_bin_window.destroy).pack(side=tk.RIGHT, padx=5)
        
        self.recycle_map = {}
        self.load_recycle_bin(account.account_id)
    
    def load_recycle_bin(self, account_id):
        for item in self.recycle_tree.get_children():
            self.recycle_tree.delete(item)
        
        records = self.fund_manager.get_recycle_bin_records(account_id)
        
        for row in records:
            recycle_id = row[0]
            deleted_at = row[11]
            created_at = row[10]
            stock_code = row[12]
            stock_name = row[13]
            business_name = row[16]
            amount = row[4]
            shareholder_code = row[19]
            
            deleted_str = deleted_at.strftime('%Y-%m-%d %H:%M:%S') if hasattr(deleted_at, 'strftime') else str(deleted_at)
            created_str = created_at.strftime('%Y-%m-%d %H:%M:%S') if hasattr(created_at, 'strftime') else str(created_at)
            
            values = (
                deleted_str,
                created_str,
                stock_code or '',
                stock_name or '',
                business_name or '',
                str(amount),
                shareholder_code or ''
            )
            item_id = self.recycle_tree.insert('', tk.END, values=values)
            self.recycle_map[item_id] = recycle_id
    
    def restore_selected_from_recycle(self, account_id):
        selected = self.recycle_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选中要恢复的记录")
            return
        
        recycle_ids = [self.recycle_map.get(item_id) for item_id in selected if self.recycle_map.get(item_id)]
        
        if not recycle_ids:
            messagebox.showerror("错误", "无法获取回收站记录ID")
            return
        
        count = len(recycle_ids)
        if messagebox.askyesno("确认恢复", f"确定要恢复选中的 {count} 条记录吗？"):
            success_count = 0
            for recycle_id in recycle_ids:
                if self.fund_manager.restore_from_recycle_bin(recycle_id):
                    success_count += 1
            
            messagebox.showinfo("成功", f"成功恢复 {success_count} 条记录")
            self.load_recycle_bin(account_id)
    
    def permanently_delete_from_recycle(self):
        selected = self.recycle_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选中要永久删除的记录")
            return
        
        recycle_ids = [self.recycle_map.get(item_id) for item_id in selected if self.recycle_map.get(item_id)]
        
        if not recycle_ids:
            messagebox.showerror("错误", "无法获取回收站记录ID")
            return
        
        count = len(recycle_ids)
        if messagebox.askyesno("确认永久删除", f"确定要永久删除选中的 {count} 条记录吗？此操作不可恢复！"):
            success_count = 0
            for recycle_id in recycle_ids:
                if self.fund_manager.delete_from_recycle_bin(recycle_id):
                    success_count += 1
            
            messagebox.showinfo("成功", f"已永久删除 {success_count} 条记录")
            user_id = self.user_id_var.get().strip()
            if user_id:
                account = self.fund_manager.get_account_by_user_id(user_id)
                if account:
                    self.load_recycle_bin(account.account_id)
    
    def clear_all_recycle_bin(self, account_id):
        if messagebox.askyesno("确认清空", "确定要清空回收站吗？此操作不可恢复！"):
            deleted_count = self.fund_manager.clear_recycle_bin(account_id)
            messagebox.showinfo("成功", f"已清空回收站，共删除 {deleted_count} 条记录")
            self.load_recycle_bin(account_id)
    
    def check_db_status(self):
        if os.path.exists(DB_PATH):
            size = os.path.getsize(DB_PATH)
            self.import_status_text.insert(tk.END, f"[{datetime.now()}] 数据库存在，大小: {size} 字节\n")
        else:
            self.import_status_text.insert(tk.END, f"[{datetime.now()}] 数据库不存在\n")
        self.import_status_text.see(tk.END)

    def create_actual_profit_tab(self, parent):
        main_frame = ttk.Frame(parent, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 操作按钮区
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(btn_frame, text="年份:", font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        self.ap_year_entry = ttk.Entry(btn_frame, width=8)
        self.ap_year_entry.pack(side=tk.LEFT, padx=5)
        self.ap_year_entry.insert(0, str(datetime.now().year))

        ttk.Button(btn_frame, text="一键计算全部", command=self.calculate_all_profit, width=15).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="刷新列表", command=self.refresh_actual_profit, width=12).pack(side=tk.LEFT, padx=5)

        # 使用子标签页
        ap_notebook = ttk.Notebook(main_frame)
        ap_notebook.pack(fill=tk.BOTH, expand=True)

        month_tab = ttk.Frame(ap_notebook)
        quarter_tab = ttk.Frame(ap_notebook)
        halfyear_tab = ttk.Frame(ap_notebook)
        year_tab = ttk.Frame(ap_notebook)

        ap_notebook.add(month_tab, text="月度盈亏")
        ap_notebook.add(quarter_tab, text="季度盈亏")
        ap_notebook.add(halfyear_tab, text="半年盈亏")
        ap_notebook.add(year_tab, text="年度盈亏")

        # === 月度盈亏 ===
        month_frame = ttk.Frame(month_tab, padding="10")
        month_frame.pack(fill=tk.BOTH, expand=True)

        # 手动输入区
        month_input_frame = ttk.LabelFrame(month_frame, text="手动录入月度盈亏", padding="10")
        month_input_frame.pack(fill=tk.X, pady=5)

        ttk.Label(month_input_frame, text="月份:", font=('Arial', 10)).grid(row=0, column=0, padx=8, pady=5, sticky='e')
        self.ap_month_combo = ttk.Combobox(month_input_frame, values=[str(i) for i in range(1, 13)], width=5)
        self.ap_month_combo.grid(row=0, column=1, padx=5, pady=5)
        self.ap_month_combo.set(str(datetime.now().month))

        ttk.Label(month_input_frame, text="盈亏金额:", font=('Arial', 10)).grid(row=0, column=2, padx=8, pady=5, sticky='e')
        self.ap_month_amount = ttk.Entry(month_input_frame, width=15)
        self.ap_month_amount.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(month_input_frame, text="备注:", font=('Arial', 10)).grid(row=0, column=4, padx=8, pady=5, sticky='e')
        self.ap_month_remark = ttk.Entry(month_input_frame, width=20)
        self.ap_month_remark.grid(row=0, column=5, padx=5, pady=5)

        ttk.Button(month_input_frame, text="保存", command=self.save_month_profit, width=8).grid(row=0, column=6, padx=10, pady=5)

        # 月度盈亏表格
        month_list_frame = ttk.LabelFrame(month_frame, text="月度盈亏记录", padding="10")
        month_list_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        month_columns = ('month', 'profit_amount', 'source', 'remark', 'updated_at')
        self.ap_month_tree = ttk.Treeview(month_list_frame, columns=month_columns, show='headings', height=12)
        month_headers = {
            'month': ('月份', 80),
            'profit_amount': ('盈亏金额', 150),
            'source': ('来源', 100),
            'remark': ('备注', 200),
            'updated_at': ('更新时间', 160)
        }
        for col, (text, width) in month_headers.items():
            self.ap_month_tree.heading(col, text=text)
            self.ap_month_tree.column(col, width=width, anchor='center')
        self.ap_month_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        month_scrollbar = ttk.Scrollbar(month_list_frame, orient=tk.VERTICAL, command=self.ap_month_tree.yview)
        month_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.ap_month_tree.configure(yscrollcommand=month_scrollbar.set)

        # === 季度盈亏 ===
        quarter_frame = ttk.Frame(quarter_tab, padding="10")
        quarter_frame.pack(fill=tk.BOTH, expand=True)

        quarter_input_frame = ttk.LabelFrame(quarter_frame, text="手动录入季度盈亏", padding="10")
        quarter_input_frame.pack(fill=tk.X, pady=5)

        ttk.Label(quarter_input_frame, text="季度:", font=('Arial', 10)).grid(row=0, column=0, padx=8, pady=5, sticky='e')
        self.ap_quarter_combo = ttk.Combobox(quarter_input_frame, values=['Q1', 'Q2', 'Q3', 'Q4'], width=5)
        self.ap_quarter_combo.grid(row=0, column=1, padx=5, pady=5)
        self.ap_quarter_combo.set('Q1')

        ttk.Label(quarter_input_frame, text="盈亏金额:", font=('Arial', 10)).grid(row=0, column=2, padx=8, pady=5, sticky='e')
        self.ap_quarter_amount = ttk.Entry(quarter_input_frame, width=15)
        self.ap_quarter_amount.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(quarter_input_frame, text="备注:", font=('Arial', 10)).grid(row=0, column=4, padx=8, pady=5, sticky='e')
        self.ap_quarter_remark = ttk.Entry(quarter_input_frame, width=20)
        self.ap_quarter_remark.grid(row=0, column=5, padx=5, pady=5)

        ttk.Button(quarter_input_frame, text="保存", command=self.save_quarter_profit, width=8).grid(row=0, column=6, padx=10, pady=5)

        quarter_list_frame = ttk.LabelFrame(quarter_frame, text="季度盈亏记录", padding="10")
        quarter_list_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        quarter_columns = ('quarter', 'profit_amount', 'source', 'remark', 'updated_at')
        self.ap_quarter_tree = ttk.Treeview(quarter_list_frame, columns=quarter_columns, show='headings', height=8)
        quarter_headers = {
            'quarter': ('季度', 80),
            'profit_amount': ('盈亏金额', 150),
            'source': ('来源', 100),
            'remark': ('备注', 200),
            'updated_at': ('更新时间', 160)
        }
        for col, (text, width) in quarter_headers.items():
            self.ap_quarter_tree.heading(col, text=text)
            self.ap_quarter_tree.column(col, width=width, anchor='center')
        self.ap_quarter_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        quarter_scrollbar = ttk.Scrollbar(quarter_list_frame, orient=tk.VERTICAL, command=self.ap_quarter_tree.yview)
        quarter_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.ap_quarter_tree.configure(yscrollcommand=quarter_scrollbar.set)

        # === 半年盈亏 ===
        halfyear_frame = ttk.Frame(halfyear_tab, padding="10")
        halfyear_frame.pack(fill=tk.BOTH, expand=True)

        halfyear_input_frame = ttk.LabelFrame(halfyear_frame, text="手动录入半年盈亏", padding="10")
        halfyear_input_frame.pack(fill=tk.X, pady=5)

        ttk.Label(halfyear_input_frame, text="半年:", font=('Arial', 10)).grid(row=0, column=0, padx=8, pady=5, sticky='e')
        self.ap_halfyear_combo = ttk.Combobox(halfyear_input_frame, values=['上半年', '下半年'], width=8)
        self.ap_halfyear_combo.grid(row=0, column=1, padx=5, pady=5)
        self.ap_halfyear_combo.set('上半年')

        ttk.Label(halfyear_input_frame, text="盈亏金额:", font=('Arial', 10)).grid(row=0, column=2, padx=8, pady=5, sticky='e')
        self.ap_halfyear_amount = ttk.Entry(halfyear_input_frame, width=15)
        self.ap_halfyear_amount.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(halfyear_input_frame, text="备注:", font=('Arial', 10)).grid(row=0, column=4, padx=8, pady=5, sticky='e')
        self.ap_halfyear_remark = ttk.Entry(halfyear_input_frame, width=20)
        self.ap_halfyear_remark.grid(row=0, column=5, padx=5, pady=5)

        ttk.Button(halfyear_input_frame, text="保存", command=self.save_halfyear_profit, width=8).grid(row=0, column=6, padx=10, pady=5)

        halfyear_list_frame = ttk.LabelFrame(halfyear_frame, text="半年盈亏记录", padding="10")
        halfyear_list_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        halfyear_columns = ('halfyear', 'profit_amount', 'source', 'remark', 'updated_at')
        self.ap_halfyear_tree = ttk.Treeview(halfyear_list_frame, columns=halfyear_columns, show='headings', height=6)
        halfyear_headers = {
            'halfyear': ('半年', 80),
            'profit_amount': ('盈亏金额', 150),
            'source': ('来源', 100),
            'remark': ('备注', 200),
            'updated_at': ('更新时间', 160)
        }
        for col, (text, width) in halfyear_headers.items():
            self.ap_halfyear_tree.heading(col, text=text)
            self.ap_halfyear_tree.column(col, width=width, anchor='center')
        self.ap_halfyear_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        halfyear_scrollbar = ttk.Scrollbar(halfyear_list_frame, orient=tk.VERTICAL, command=self.ap_halfyear_tree.yview)
        halfyear_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.ap_halfyear_tree.configure(yscrollcommand=halfyear_scrollbar.set)

        # === 年度盈亏 ===
        year_frame = ttk.Frame(year_tab, padding="10")
        year_frame.pack(fill=tk.BOTH, expand=True)

        year_input_frame = ttk.LabelFrame(year_frame, text="手动录入年度盈亏", padding="10")
        year_input_frame.pack(fill=tk.X, pady=5)

        ttk.Label(year_input_frame, text="盈亏金额:", font=('Arial', 10)).grid(row=0, column=0, padx=8, pady=5, sticky='e')
        self.ap_year_amount = ttk.Entry(year_input_frame, width=15)
        self.ap_year_amount.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(year_input_frame, text="备注:", font=('Arial', 10)).grid(row=0, column=2, padx=8, pady=5, sticky='e')
        self.ap_year_remark = ttk.Entry(year_input_frame, width=30)
        self.ap_year_remark.grid(row=0, column=3, padx=5, pady=5)

        ttk.Button(year_input_frame, text="保存", command=self.save_year_profit, width=8).grid(row=0, column=4, padx=10, pady=5)

        year_list_frame = ttk.LabelFrame(year_frame, text="年度盈亏记录", padding="10")
        year_list_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        year_columns = ('year_label', 'profit_amount', 'source', 'remark', 'updated_at')
        self.ap_year_tree = ttk.Treeview(year_list_frame, columns=year_columns, show='headings', height=4)
        year_headers = {
            'year_label': ('年度', 80),
            'profit_amount': ('盈亏金额', 150),
            'source': ('来源', 100),
            'remark': ('备注', 200),
            'updated_at': ('更新时间', 160)
        }
        for col, (text, width) in year_headers.items():
            self.ap_year_tree.heading(col, text=text)
            self.ap_year_tree.column(col, width=width, anchor='center')
        self.ap_year_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        year_scrollbar = ttk.Scrollbar(year_list_frame, orient=tk.VERTICAL, command=self.ap_year_tree.yview)
        year_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.ap_year_tree.configure(yscrollcommand=year_scrollbar.set)

        # 初始加载
        self.refresh_actual_profit()

    def calculate_all_profit(self):
        """一键计算全部盈亏"""
        try:
            user_id = self.user_id_var.get()
            year = int(self.ap_year_entry.get() or datetime.now().year)
            
            # 先计算月度盈亏，获取未卖出股票列表
            unsold_stocks = FundActualProfitRepository.calculate_and_save_monthly(user_id, year)
            
            # 如果有未卖出股票，弹出对话框让用户输入最新价格
            stock_prices = {}
            if unsold_stocks:
                stock_prices = self.input_stock_prices(unsold_stocks)
                # 重新计算（带价格）
                FundActualProfitRepository.calculate_and_save_monthly(user_id, year, stock_prices)
            
            # 计算季度、半年、年度
            FundActualProfitRepository.calculate_and_save_quarterly(user_id, year)
            FundActualProfitRepository.calculate_and_save_halfyear(user_id, year)
            FundActualProfitRepository.calculate_and_save_yearly(user_id, year)
            
            self.refresh_actual_profit()
            logging.info(f"一键计算全部盈亏完成: {year}年")
            messagebox.showinfo("成功", f"{year}年盈亏已全部计算完成")
        except Exception as e:
            logging.error(f"计算盈亏失败: {e}")
            messagebox.showerror("错误", f"计算失败: {e}")

    def input_stock_prices(self, unsold_stocks):
        """弹出对话框让用户输入未卖出股票的最新价格"""
        dialog = tk.Toplevel(self.root)
        dialog.title("输入未卖出股票最新价格")
        dialog.geometry("500x400")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="以下股票有未卖出持仓，请输入最新价格\n不输入则不计算该股票的浮动盈亏", 
                  font=('Arial', 11)).pack(pady=10)
        
        # 表格区域
        table_frame = ttk.Frame(dialog)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20)
        
        entries = {}
        for i, (code, info) in enumerate(unsold_stocks.items()):
            ttk.Label(table_frame, text=f"{info['name']}({code})", font=('Arial', 10)).grid(row=i, column=0, padx=10, pady=5, sticky='w')
            ttk.Label(table_frame, text=f"持仓:{info['quantity']}股 成本:{info['cost']:.2f}", font=('Arial', 9), foreground='gray').grid(row=i, column=1, padx=10, pady=5, sticky='w')
            entry = ttk.Entry(table_frame, width=12)
            entry.grid(row=i, column=2, padx=10, pady=5)
            entries[code] = entry
        
        result = {}
        
        def on_confirm():
            for code, entry in entries.items():
                price_str = entry.get().strip()
                if price_str:
                    try:
                        result[code] = float(price_str)
                    except:
                        pass
            dialog.destroy()
        
        def on_skip():
            dialog.destroy()
        
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="确认计算", command=on_confirm, width=12).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="跳过浮动盈亏", command=on_skip, width=12).pack(side=tk.LEFT, padx=10)
        
        # 等待对话框关闭
        self.root.wait_window(dialog)
        return result

    def save_month_profit(self):
        """保存月度盈亏"""
        try:
            user_id = self.user_id_var.get()
            year = int(self.ap_year_entry.get() or datetime.now().year)
            month = self.ap_month_combo.get()
            amount = Decimal(self.ap_month_amount.get() or '0')
            remark = self.ap_month_remark.get()
            FundActualProfitRepository.save_profit(user_id, year, 'month', month, amount, source='manual', remark=remark)
            self.refresh_actual_profit()
            logging.info(f"月度盈亏保存成功: {year}年{month}月 {amount}")
        except Exception as e:
            logging.error(f"保存月度盈亏失败: {e}")
            messagebox.showerror("错误", f"保存失败: {e}")

    def save_quarter_profit(self):
        """保存季度盈亏"""
        try:
            user_id = self.user_id_var.get()
            year = int(self.ap_year_entry.get() or datetime.now().year)
            quarter = self.ap_quarter_combo.get().lower()
            amount = Decimal(self.ap_quarter_amount.get() or '0')
            remark = self.ap_quarter_remark.get()
            FundActualProfitRepository.save_profit(user_id, year, 'quarter', quarter, amount, source='manual', remark=remark)
            self.refresh_actual_profit()
            logging.info(f"季度盈亏保存成功: {year}年{quarter} {amount}")
        except Exception as e:
            logging.error(f"保存季度盈亏失败: {e}")
            messagebox.showerror("错误", f"保存失败: {e}")

    def save_halfyear_profit(self):
        """保存半年盈亏"""
        try:
            user_id = self.user_id_var.get()
            year = int(self.ap_year_entry.get() or datetime.now().year)
            halfyear_text = self.ap_halfyear_combo.get()
            period_key = 'first' if halfyear_text == '上半年' else 'second'
            amount = Decimal(self.ap_halfyear_amount.get() or '0')
            remark = self.ap_halfyear_remark.get()
            FundActualProfitRepository.save_profit(user_id, year, 'halfyear', period_key, amount, source='manual', remark=remark)
            self.refresh_actual_profit()
            logging.info(f"半年盈亏保存成功: {year}年{halfyear_text} {amount}")
        except Exception as e:
            logging.error(f"保存半年盈亏失败: {e}")
            messagebox.showerror("错误", f"保存失败: {e}")

    def save_year_profit(self):
        """保存年度盈亏"""
        try:
            user_id = self.user_id_var.get()
            year = int(self.ap_year_entry.get() or datetime.now().year)
            amount = Decimal(self.ap_year_amount.get() or '0')
            remark = self.ap_year_remark.get()
            FundActualProfitRepository.save_profit(user_id, year, 'year', 'full', amount, source='manual', remark=remark)
            self.refresh_actual_profit()
            logging.info(f"年度盈亏保存成功: {year}年 {amount}")
        except Exception as e:
            logging.error(f"保存年度盈亏失败: {e}")
            messagebox.showerror("错误", f"保存失败: {e}")

    def refresh_actual_profit(self):
        """刷新实际盈亏列表"""
        try:
            user_id = self.user_id_var.get()
            year = int(self.ap_year_entry.get() or datetime.now().year)

            # 月度
            if hasattr(self, 'ap_month_tree'):
                for item in self.ap_month_tree.get_children():
                    self.ap_month_tree.delete(item)
                for m in range(1, 13):
                    data = FundActualProfitRepository.get_profit(user_id, year, 'month', str(m))
                    if data:
                        color = 'red' if data['profit_amount'] < 0 else 'green'
                        self.ap_month_tree.insert('', tk.END, values=(
                            f"{m}月",
                            f"{data['profit_amount']:,.2f}",
                            '手动' if data['source'] == 'manual' else '计算',
                            data['remark'] or '',
                            ''
                        ), tags=(color,))
                self.ap_month_tree.tag_configure('red', foreground='red')
                self.ap_month_tree.tag_configure('green', foreground='green')

            # 季度
            if hasattr(self, 'ap_quarter_tree'):
                for item in self.ap_quarter_tree.get_children():
                    self.ap_quarter_tree.delete(item)
                for q in ['q1', 'q2', 'q3', 'q4']:
                    data = FundActualProfitRepository.get_profit(user_id, year, 'quarter', q)
                    if data:
                        color = 'red' if data['profit_amount'] < 0 else 'green'
                        self.ap_quarter_tree.insert('', tk.END, values=(
                            q.upper(),
                            f"{data['profit_amount']:,.2f}",
                            '手动' if data['source'] == 'manual' else '计算',
                            data['remark'] or '',
                            ''
                        ), tags=(color,))
                self.ap_quarter_tree.tag_configure('red', foreground='red')
                self.ap_quarter_tree.tag_configure('green', foreground='green')

            # 半年
            if hasattr(self, 'ap_halfyear_tree'):
                for item in self.ap_halfyear_tree.get_children():
                    self.ap_halfyear_tree.delete(item)
                for key, label in [('first', '上半年'), ('second', '下半年')]:
                    data = FundActualProfitRepository.get_profit(user_id, year, 'halfyear', key)
                    if data:
                        color = 'red' if data['profit_amount'] < 0 else 'green'
                        self.ap_halfyear_tree.insert('', tk.END, values=(
                            label,
                            f"{data['profit_amount']:,.2f}",
                            '手动' if data['source'] == 'manual' else '计算',
                            data['remark'] or '',
                            ''
                        ), tags=(color,))
                self.ap_halfyear_tree.tag_configure('red', foreground='red')
                self.ap_halfyear_tree.tag_configure('green', foreground='green')

            # 年度
            if hasattr(self, 'ap_year_tree'):
                for item in self.ap_year_tree.get_children():
                    self.ap_year_tree.delete(item)
                data = FundActualProfitRepository.get_profit(user_id, year, 'year', 'full')
                if data:
                    color = 'red' if data['profit_amount'] < 0 else 'green'
                    self.ap_year_tree.insert('', tk.END, values=(
                        f"{year}年",
                        f"{data['profit_amount']:,.2f}",
                        '手动' if data['source'] == 'manual' else '计算',
                        data['remark'] or '',
                        ''
                    ), tags=(color,))
                self.ap_year_tree.tag_configure('red', foreground='red')
                self.ap_year_tree.tag_configure('green', foreground='green')

            logging.info("实际盈亏列表刷新完成")
        except Exception as e:
            logging.error(f"刷新实际盈亏列表失败: {e}")

    def create_risk_position_tab(self, parent):
        main_frame = ttk.Frame(parent, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 使用子标签页
        risk_notebook = ttk.Notebook(main_frame)
        risk_notebook.pack(fill=tk.BOTH, expand=True)

        calc_tab = ttk.Frame(risk_notebook)
        risk_tab = ttk.Frame(risk_notebook)

        risk_notebook.add(calc_tab, text="以损定量计算器")
        risk_notebook.add(risk_tab, text="当月风险概览")

        # ========== 以损定量计算器 ==========
        calc_frame = ttk.Frame(calc_tab, padding="15")
        calc_frame.pack(fill=tk.BOTH, expand=True)

        # --- 参数设置区 ---
        param_frame = ttk.LabelFrame(calc_frame, text="参数设置", padding="10")
        param_frame.pack(fill=tk.X, pady=5)

        # 第一行：月度亏损额度相关
        ttk.Label(param_frame, text="月度亏损额度:", font=('Arial', 10)).grid(row=0, column=0, padx=8, pady=5, sticky='e')
        self.rp_monthly_limit = ttk.Entry(param_frame, width=15)
        self.rp_monthly_limit.grid(row=0, column=1, padx=5, pady=5)
        self.rp_monthly_limit.insert(0, "0")

        ttk.Label(param_frame, text="当月已亏损:", font=('Arial', 10)).grid(row=0, column=2, padx=8, pady=5, sticky='e')
        self.rp_monthly_loss = ttk.Label(param_frame, text="0.00", font=('Arial', 10, 'bold'), foreground='red')
        self.rp_monthly_loss.grid(row=0, column=3, padx=5, pady=5, sticky='w')

        ttk.Label(param_frame, text="当月剩余额度:", font=('Arial', 10)).grid(row=0, column=4, padx=8, pady=5, sticky='e')
        self.rp_monthly_remain = ttk.Label(param_frame, text="0.00", font=('Arial', 10, 'bold'), foreground='green')
        self.rp_monthly_remain.grid(row=0, column=5, padx=5, pady=5, sticky='w')

        # 第二行：可配置参数
        ttk.Label(param_frame, text="单笔亏损占比:", font=('Arial', 10)).grid(row=1, column=0, padx=8, pady=5, sticky='e')
        self.rp_loss_ratio = ttk.Entry(param_frame, width=8)
        self.rp_loss_ratio.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        self.rp_loss_ratio.insert(0, "20")
        ttk.Label(param_frame, text="%", font=('Arial', 10)).grid(row=1, column=1, padx=60, pady=5, sticky='w')

        ttk.Label(param_frame, text="单只股票最大仓位:", font=('Arial', 10)).grid(row=1, column=2, padx=8, pady=5, sticky='e')
        self.rp_max_position_ratio = ttk.Entry(param_frame, width=8)
        self.rp_max_position_ratio.grid(row=1, column=3, padx=5, pady=5, sticky='w')
        self.rp_max_position_ratio.insert(0, "30")
        ttk.Label(param_frame, text="%", font=('Arial', 10)).grid(row=1, column=3, padx=60, pady=5, sticky='w')

        ttk.Label(param_frame, text="总仓位上限:", font=('Arial', 10)).grid(row=1, column=4, padx=8, pady=5, sticky='e')
        self.rp_total_position_ratio = ttk.Entry(param_frame, width=8)
        self.rp_total_position_ratio.grid(row=1, column=5, padx=5, pady=5, sticky='w')
        self.rp_total_position_ratio.insert(0, "80")
        ttk.Label(param_frame, text="%", font=('Arial', 10)).grid(row=1, column=5, padx=60, pady=5, sticky='w')

        # --- 买入计算区 ---
        input_frame = ttk.LabelFrame(calc_frame, text="买入计算", padding="10")
        input_frame.pack(fill=tk.X, pady=10)

        ttk.Label(input_frame, text="证券代码:", font=('Arial', 10)).grid(row=0, column=0, padx=8, pady=5, sticky='e')
        self.rp_stock_code = ttk.Entry(input_frame, width=12)
        self.rp_stock_code.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="证券名称:", font=('Arial', 10)).grid(row=0, column=2, padx=8, pady=5, sticky='e')
        self.rp_stock_name = ttk.Entry(input_frame, width=12)
        self.rp_stock_name.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(input_frame, text="买入价格:", font=('Arial', 10)).grid(row=0, column=4, padx=8, pady=5, sticky='e')
        self.rp_buy_price = ttk.Entry(input_frame, width=12)
        self.rp_buy_price.grid(row=0, column=5, padx=5, pady=5)

        ttk.Label(input_frame, text="止损价格:", font=('Arial', 10)).grid(row=1, column=0, padx=8, pady=5, sticky='e')
        self.rp_stop_price = ttk.Entry(input_frame, width=12)
        self.rp_stop_price.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="或 止损比例:", font=('Arial', 10)).grid(row=1, column=2, padx=8, pady=5, sticky='e')
        self.rp_stop_ratio = ttk.Entry(input_frame, width=8)
        self.rp_stop_ratio.grid(row=1, column=3, padx=5, pady=5, sticky='w')
        self.rp_stop_ratio.insert(0, "5")
        ttk.Label(input_frame, text="%（优先使用止损价格）", font=('Arial', 9)).grid(row=1, column=3, padx=60, pady=5, sticky='w')

        # 计算按钮
        btn_frame = ttk.Frame(input_frame)
        btn_frame.grid(row=2, column=0, columnspan=6, pady=10)
        ttk.Button(btn_frame, text="计算建议买入量", command=self.calculate_risk_position, width=20).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="从资金计划加载月度额度", command=self.load_monthly_limit_from_plan, width=25).pack(side=tk.LEFT, padx=10)

        # --- 计算结果区 ---
        result_frame = ttk.LabelFrame(calc_frame, text="计算结果", padding="10")
        result_frame.pack(fill=tk.X, pady=5)

        self.rp_result_labels = {}
        result_items = [
            ('stop_loss_amount', '止损金额(每股)'),
            ('max_loss_per_trade', '单笔最大亏损金额'),
            ('risk_position', '以损定量(股数)'),
            ('position_limit', '仓位限制(股数)'),
            ('capital_limit', '可用资金限制(股数)'),
            ('suggested_qty', '建议买入量(股数)'),
            ('suggested_amount', '建议买入金额'),
            ('position_ratio', '占总仓位比例'),
            ('risk_exposure', '风险敞口'),
        ]
        for i, (key, text) in enumerate(result_items):
            row = i // 3
            col = (i % 3) * 2
            ttk.Label(result_frame, text=f"{text}:", font=('Arial', 10)).grid(row=row, column=col, padx=10, pady=4, sticky='e')
            lbl = ttk.Label(result_frame, text="--", font=('Arial', 10, 'bold'))
            lbl.grid(row=row, column=col+1, padx=5, pady=4, sticky='w')
            self.rp_result_labels[key] = lbl

        # 风险提示
        self.rp_warning_label = ttk.Label(calc_frame, text="", font=('Arial', 11, 'bold'), foreground='red')
        self.rp_warning_label.pack(fill=tk.X, pady=5)

        # ========== 当月风险概览 ==========
        risk_frame = ttk.Frame(risk_tab, padding="15")
        risk_frame.pack(fill=tk.BOTH, expand=True)

        # 月度额度概览
        monthly_frame = ttk.LabelFrame(risk_frame, text="月度亏损额度", padding="10")
        monthly_frame.pack(fill=tk.X, pady=5)
        self.rp_overview_labels = {}
        overview_items = [
            ('monthly_limit', '月度亏损额度'),
            ('monthly_loss', '当月已亏损'),
            ('monthly_remain', '当月剩余额度'),
            ('remain_ratio', '剩余额度占比'),
        ]
        for i, (key, text) in enumerate(overview_items):
            ttk.Label(monthly_frame, text=f"{text}:", font=('Arial', 11)).grid(row=0, column=i*2, padx=10, pady=5, sticky='e')
            lbl = ttk.Label(monthly_frame, text="--", font=('Arial', 11, 'bold'))
            lbl.grid(row=0, column=i*2+1, padx=5, pady=5, sticky='w')
            self.rp_overview_labels[key] = lbl

        # 持仓风险敞口
        holding_risk_frame = ttk.LabelFrame(risk_frame, text="当前持仓风险敞口", padding="10")
        holding_risk_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        risk_columns = ('stock_name', 'quantity', 'buy_price', 'stop_price', 'stop_ratio', 'risk_exposure')
        self.rp_risk_tree = ttk.Treeview(holding_risk_frame, columns=risk_columns, show='headings', height=8)
        risk_headers = {
            'stock_name': ('证券名称', 120),
            'quantity': ('持仓数量', 100),
            'buy_price': ('买入均价', 100),
            'stop_price': ('止损价', 100),
            'stop_ratio': ('止损比例', 100),
            'risk_exposure': ('风险敞口', 120)
        }
        for col, (text, width) in risk_headers.items():
            self.rp_risk_tree.heading(col, text=text)
            self.rp_risk_tree.column(col, width=width, anchor='center')
        self.rp_risk_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        risk_scrollbar = ttk.Scrollbar(holding_risk_frame, orient=tk.VERTICAL, command=self.rp_risk_tree.yview)
        risk_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.rp_risk_tree.configure(yscrollcommand=risk_scrollbar.set)

        # 风险汇总
        risk_summary_frame = ttk.LabelFrame(risk_frame, text="风险汇总", padding="10")
        risk_summary_frame.pack(fill=tk.X, pady=5)
        self.rp_summary_labels = {}
        summary_items = [
            ('total_risk_exposure', '总风险敞口'),
            ('remaining_risk_capacity', '剩余可开仓风险额度'),
            ('total_position_ratio', '当前总仓位占比'),
        ]
        for i, (key, text) in enumerate(summary_items):
            ttk.Label(risk_summary_frame, text=f"{text}:", font=('Arial', 11)).grid(row=0, column=i*2, padx=10, pady=5, sticky='e')
            lbl = ttk.Label(risk_summary_frame, text="--", font=('Arial', 11, 'bold'))
            lbl.grid(row=0, column=i*2+1, padx=5, pady=5, sticky='w')
            self.rp_summary_labels[key] = lbl

        # 刷新按钮
        ttk.Button(risk_frame, text="刷新风险概览", command=self.refresh_risk_overview, width=15).pack(pady=10)

        # 初始加载
        self.refresh_risk_overview()

    def load_monthly_limit_from_plan(self):
        """从资金计划加载月度亏损额度"""
        try:
            user_id = self.user_id_var.get()
            current_month = str(datetime.now().month)
            plan = FundPlanRepository.load_plan(user_id)
            if plan:
                initial_fund = Decimal(str(plan.get('initial_fund', 0)))
                month_percent = Decimal(str(plan.get('month', {}).get(current_month, 0)))
                # 月度亏损额度 = 初始资金 × 月度亏损百分比
                limit = initial_fund * month_percent / 100
                self.rp_monthly_limit.delete(0, tk.END)
                self.rp_monthly_limit.insert(0, f"{limit:.2f}")
                self.refresh_risk_overview()
                logging.info(f"已加载月度亏损额度: {limit:.2f} (初始资金{initial_fund} × {month_percent}%)")
            else:
                messagebox.showinfo("提示", "当前月份未设置资金计划，请先在【资金计划】中设置月度分配")
        except Exception as e:
            logging.error(f"加载月度额度失败: {e}")
            messagebox.showerror("错误", f"加载月度额度失败: {e}")

    def calculate_risk_position(self):
        """以损定量计算"""
        try:
            # 获取参数
            monthly_limit = Decimal(self.rp_monthly_limit.get() or '0')
            loss_ratio = Decimal(self.rp_loss_ratio.get() or '20') / 100
            max_position_ratio = Decimal(self.rp_max_position_ratio.get() or '30') / 100
            total_position_ratio_limit = Decimal(self.rp_total_position_ratio.get() or '80') / 100

            buy_price = Decimal(self.rp_buy_price.get() or '0')
            stop_price_str = self.rp_stop_price.get().strip()
            stop_ratio_input = Decimal(self.rp_stop_ratio.get() or '5') / 100

            if buy_price <= 0:
                messagebox.showwarning("提示", "请输入买入价格")
                return

            # 计算止损价格和止损比例
            if stop_price_str:
                stop_price = Decimal(stop_price_str)
                if stop_price >= buy_price:
                    messagebox.showwarning("提示", "止损价格必须低于买入价格")
                    return
                stop_ratio = (buy_price - stop_price) / buy_price
            else:
                stop_ratio = stop_ratio_input
                stop_price = buy_price * (1 - stop_ratio)

            # 获取当月已亏损
            monthly_loss = Decimal('0')
            if self.current_account:
                monthly_loss = self._get_monthly_loss()

            monthly_remain = monthly_limit - monthly_loss

            # 步骤1: 单笔最大亏损金额
            max_loss_per_trade = monthly_remain * loss_ratio

            # 步骤2: 以损定量
            stop_loss_per_share = buy_price * stop_ratio
            if stop_loss_per_share <= 0:
                messagebox.showwarning("提示", "止损比例不能为0")
                return
            risk_position = max_loss_per_trade / stop_loss_per_share

            # 步骤3: 仓位限制
            total_assets = Decimal('0')
            available_balance = Decimal('0')
            if self.current_account:
                total_assets = Decimal(str(self.current_account.total_assets))
                available_balance = Decimal(str(self.current_account.available_balance))

            position_limit = (total_assets * max_position_ratio) / buy_price

            # 步骤4: 检查已持仓占比（同一股票加仓）
            existing_qty = Decimal('0')
            stock_code = self.rp_stock_code.get().strip()
            if self.current_account and stock_code:
                holdings = FundRepository.get_holdings(self.current_account.account_id)
                for h in holdings:
                    if h.get('stock_code') == stock_code:
                        existing_qty = Decimal(str(h.get('quantity', 0)))
                        break
            remaining_position_limit = position_limit - existing_qty

            # 步骤5: 可用资金限制
            capital_limit = available_balance / buy_price

            # 步骤6: 总仓位上限限制
            current_position_value = total_assets - available_balance
            max_total_position_value = total_assets * total_position_ratio_limit
            remaining_total_position = max_total_position_value - current_position_value
            total_position_limit = remaining_total_position / buy_price if remaining_total_position > 0 else Decimal('0')

            # 实际买入量 = min(所有限制)，向下取整到100股
            suggested_qty = min(risk_position, remaining_position_limit, capital_limit, total_position_limit)
            suggested_qty = int(suggested_qty // 100 * 100)
            if suggested_qty < 100:
                suggested_qty = 0

            suggested_amount = buy_price * suggested_qty
            position_ratio_val = (suggested_amount / total_assets * 100) if total_assets > 0 else Decimal('0')
            risk_exposure = suggested_qty * stop_loss_per_share

            # 更新结果
            self.rp_result_labels['stop_loss_amount'].config(text=f"{stop_loss_per_share:.4f} 元/股")
            self.rp_result_labels['max_loss_per_trade'].config(
                text=f"{max_loss_per_trade:.2f} 元",
                foreground='green' if max_loss_per_trade > 0 else 'red'
            )
            self.rp_result_labels['risk_position'].config(text=f"{int(risk_position)} 股")
            self.rp_result_labels['position_limit'].config(text=f"{int(remaining_position_limit)} 股")
            self.rp_result_labels['capital_limit'].config(text=f"{int(capital_limit)} 股")
            self.rp_result_labels['suggested_qty'].config(
                text=f"{suggested_qty} 股",
                foreground='green' if suggested_qty > 0 else 'red'
            )
            self.rp_result_labels['suggested_amount'].config(text=f"{suggested_amount:,.2f} 元")
            self.rp_result_labels['position_ratio'].config(text=f"{position_ratio_val:.2f}%")
            self.rp_result_labels['risk_exposure'].config(text=f"{risk_exposure:,.2f} 元")

            # 风险提示
            warnings = []
            if monthly_remain <= 0:
                warnings.append("当月亏损额度已用完，不建议开仓！")
            elif monthly_remain < monthly_limit * Decimal('0.2'):
                warnings.append("当月剩余额度不足20%，请谨慎开仓！")
            if suggested_qty == 0:
                warnings.append("建议买入量为0，不满足开仓条件！")
            if remaining_position_limit <= 0:
                warnings.append("该股票已达仓位上限，不可加仓！")
            if total_position_limit <= 0:
                warnings.append("总仓位已达上限，不可开仓！")

            if warnings:
                self.rp_warning_label.config(text="⚠ " + " | ".join(warnings))
            else:
                self.rp_warning_label.config(text="✓ 风险可控，建议买入", foreground='green')

            # 更新月度额度显示
            self.rp_monthly_loss.config(text=f"{monthly_loss:,.2f}", foreground='red' if monthly_loss > 0 else 'green')
            self.rp_monthly_remain.config(text=f"{monthly_remain:,.2f}", foreground='green' if monthly_remain > 0 else 'red')

            logging.info(f"以损定量计算完成: 买入价={buy_price}, 止损价={stop_price:.2f}, 建议买入={suggested_qty}股")

        except Exception as e:
            logging.error(f"以损定量计算失败: {e}")
            messagebox.showerror("错误", f"计算失败: {e}")

    def _get_monthly_loss(self):
        """获取当月已亏损金额"""
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("statistics_mod", os.path.join(os.path.dirname(__file__), 'statistics.py'))
            statistics_mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(statistics_mod)
            stats = statistics_mod.FundStatistics()
            try:
                bond_stats = stats.get_bond_statistics()
                stock_stats = stats.get_stock_statistics()
                # 国债利息为正收益
                bond_profit = bond_stats['total_interest']
                # 股票盈亏 = 卖出 - 买入
                stock_profit = stock_stats['sell_amount'] - stock_stats['buy_amount']
                # 总盈亏
                total = bond_profit + stock_profit
                return abs(total) if total < 0 else Decimal('0')
            finally:
                stats.close()
        except:
            return Decimal('0')

    def refresh_risk_overview(self):
        """刷新当月风险概览"""
        try:
            monthly_limit = Decimal(self.rp_monthly_limit.get() or '0')
            monthly_loss = self._get_monthly_loss() if self.current_account else Decimal('0')
            monthly_remain = monthly_limit - monthly_loss
            remain_ratio = (monthly_remain / monthly_limit * 100) if monthly_limit > 0 else Decimal('0')

            # 更新概览标签
            if hasattr(self, 'rp_overview_labels'):
                self.rp_overview_labels['monthly_limit'].config(text=f"{monthly_limit:,.2f} 元")
                self.rp_overview_labels['monthly_loss'].config(text=f"{monthly_loss:,.2f} 元", foreground='red' if monthly_loss > 0 else 'green')
                self.rp_overview_labels['monthly_remain'].config(text=f"{monthly_remain:,.2f} 元", foreground='green' if monthly_remain > 0 else 'red')
                self.rp_overview_labels['remain_ratio'].config(text=f"{remain_ratio:.1f}%", foreground='green' if remain_ratio > 20 else 'red')

            # 更新月度额度显示
            if hasattr(self, 'rp_monthly_loss'):
                self.rp_monthly_loss.config(text=f"{monthly_loss:,.2f}", foreground='red' if monthly_loss > 0 else 'green')
            if hasattr(self, 'rp_monthly_remain'):
                self.rp_monthly_remain.config(text=f"{monthly_remain:,.2f}", foreground='green' if monthly_remain > 0 else 'red')

            # 更新持仓风险敞口表格
            if hasattr(self, 'rp_risk_tree') and self.current_account:
                for item in self.rp_risk_tree.get_children():
                    self.rp_risk_tree.delete(item)

                holdings = FundRepository.get_holdings(self.current_account.account_id)
                total_risk_exposure = Decimal('0')
                total_assets = Decimal(str(self.current_account.total_assets))

                for h in holdings:
                    stock_name = h.get('stock_name', '')
                    quantity = Decimal(str(h.get('quantity', 0)))
                    cost_price = Decimal(str(h.get('cost_price', 0)))
                    current_price = Decimal(str(h.get('current_price', 0)))

                    # 跳过理财和国债
                    if stock_name == '国金金腾通货币A' or (stock_name and stock_name[0].isalpha() and '-' in stock_name):
                        continue

                    # 默认止损比例5%
                    stop_ratio = Decimal('0.05')
                    stop_price = current_price * (1 - stop_ratio) if current_price > 0 else Decimal('0')
                    risk_exposure = quantity * current_price * stop_ratio
                    total_risk_exposure += risk_exposure

                    self.rp_risk_tree.insert('', tk.END, values=(
                        stock_name,
                        f"{quantity:.0f}",
                        f"{cost_price:.2f}",
                        f"{stop_price:.2f}",
                        f"{stop_ratio*100:.1f}%",
                        f"{risk_exposure:,.2f}"
                    ))

                # 更新风险汇总
                remaining_risk_capacity = monthly_remain - total_risk_exposure
                current_position_value = total_assets - Decimal(str(self.current_account.available_balance))
                total_position_ratio_val = (current_position_value / total_assets * 100) if total_assets > 0 else Decimal('0')

                if hasattr(self, 'rp_summary_labels'):
                    self.rp_summary_labels['total_risk_exposure'].config(text=f"{total_risk_exposure:,.2f} 元", foreground='red')
                    self.rp_summary_labels['remaining_risk_capacity'].config(
                        text=f"{remaining_risk_capacity:,.2f} 元",
                        foreground='green' if remaining_risk_capacity > 0 else 'red'
                    )
                    self.rp_summary_labels['total_position_ratio'].config(
                        text=f"{total_position_ratio_val:.1f}%",
                        foreground='green' if total_position_ratio_val < 80 else 'red'
                    )

            logging.info("风险概览刷新完成")
        except Exception as e:
            logging.error(f"刷新风险概览失败: {e}")

    def create_statistics_tab(self, parent):
        main_frame = ttk.Frame(parent, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 刷新按钮
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Button(btn_frame, text="刷新统计", command=self.refresh_statistics, width=15).pack(side=tk.LEFT, padx=5)

        # 使用子标签页分类统计
        stat_notebook = ttk.Notebook(main_frame)
        stat_notebook.pack(fill=tk.BOTH, expand=True)

        # 子标签页
        overview_tab = ttk.Frame(stat_notebook)
        flow_tab = ttk.Frame(stat_notebook)
        bond_tab = ttk.Frame(stat_notebook)
        fund_tab = ttk.Frame(stat_notebook)
        stock_tab = ttk.Frame(stat_notebook)

        stat_notebook.add(overview_tab, text="综合概览")
        stat_notebook.add(flow_tab, text="资金流水统计")
        stat_notebook.add(bond_tab, text="国债统计")
        stat_notebook.add(fund_tab, text="理财统计")
        stat_notebook.add(stock_tab, text="股票统计")

        # === 综合概览 ===
        overview_frame = ttk.Frame(overview_tab, padding="15")
        overview_frame.pack(fill=tk.BOTH, expand=True)

        # 账户概览
        acct_frame = ttk.LabelFrame(overview_frame, text="账户概览", padding="10")
        acct_frame.pack(fill=tk.X, pady=5)
        self.stat_acct_labels = {}
        for i, (key, text) in enumerate([('available_balance', '可用余额'), ('total_assets', '总资产')]):
            ttk.Label(acct_frame, text=f"{text}:", font=('Arial', 11)).grid(row=0, column=i*2, padx=10, pady=5, sticky='e')
            lbl = ttk.Label(acct_frame, text="--", font=('Arial', 11, 'bold'), foreground='blue')
            lbl.grid(row=0, column=i*2+1, padx=5, pady=5, sticky='w')
            self.stat_acct_labels[key] = lbl

        # 收益概览
        profit_frame = ttk.LabelFrame(overview_frame, text="收益概览", padding="10")
        profit_frame.pack(fill=tk.X, pady=5)
        self.stat_profit_labels = {}
        profit_items = [
            ('bond_interest', '国债利息收入'),
            ('stock_profit', '股票盈亏'),
            ('fund_profit', '理财持仓变化'),
            ('total_profit', '总收益')
        ]
        for i, (key, text) in enumerate(profit_items):
            row = i // 2
            col = (i % 2) * 2
            ttk.Label(profit_frame, text=f"{text}:", font=('Arial', 11)).grid(row=row, column=col, padx=10, pady=5, sticky='e')
            lbl = ttk.Label(profit_frame, text="--", font=('Arial', 11, 'bold'))
            lbl.grid(row=row, column=col+1, padx=5, pady=5, sticky='w')
            self.stat_profit_labels[key] = lbl

        # 交易概览
        trade_frame = ttk.LabelFrame(overview_frame, text="交易概览", padding="10")
        trade_frame.pack(fill=tk.X, pady=5)
        self.stat_trade_labels = {}
        trade_items = [
            ('flow_count', '资金流水记录'),
            ('trade_count', '历史成交记录'),
            ('bond_count', '国债交易'),
            ('fund_count', '理财交易'),
            ('stock_count', '股票交易')
        ]
        for i, (key, text) in enumerate(trade_items):
            row = i // 3
            col = (i % 3) * 2
            ttk.Label(trade_frame, text=f"{text}:", font=('Arial', 11)).grid(row=row, column=col, padx=10, pady=5, sticky='e')
            lbl = ttk.Label(trade_frame, text="--", font=('Arial', 11, 'bold'))
            lbl.grid(row=row, column=col+1, padx=5, pady=5, sticky='w')
            self.stat_trade_labels[key] = lbl

        # === 资金流水统计 ===
        flow_frame = ttk.Frame(flow_tab, padding="15")
        flow_frame.pack(fill=tk.BOTH, expand=True)

        flow_summary_frame = ttk.LabelFrame(flow_frame, text="资金流水汇总", padding="10")
        flow_summary_frame.pack(fill=tk.X, pady=5)
        self.stat_flow_labels = {}
        flow_items = [
            ('total_count', '总记录数'),
            ('deposit_total', '入金总额'),
            ('withdraw_total', '出金总额'),
            ('transfer_total', '转账总额'),
            ('net_change', '净资金变化')
        ]
        for i, (key, text) in enumerate(flow_items):
            row = i // 2
            col = (i % 2) * 2
            ttk.Label(flow_summary_frame, text=f"{text}:", font=('Arial', 11)).grid(row=row, column=col, padx=10, pady=5, sticky='e')
            lbl = ttk.Label(flow_summary_frame, text="--", font=('Arial', 11, 'bold'))
            lbl.grid(row=row, column=col+1, padx=5, pady=5, sticky='w')
            self.stat_flow_labels[key] = lbl

        # 月度统计表格
        flow_month_frame = ttk.LabelFrame(flow_frame, text="月度资金流水", padding="10")
        flow_month_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        flow_columns = ('month', 'deposit', 'withdraw', 'net')
        self.stat_flow_tree = ttk.Treeview(flow_month_frame, columns=flow_columns, show='headings', height=8)
        flow_headers = {'month': ('月份', 120), 'deposit': ('入金', 150), 'withdraw': ('出金', 150), 'net': ('净变化', 150)}
        for col, (text, width) in flow_headers.items():
            self.stat_flow_tree.heading(col, text=text)
            self.stat_flow_tree.column(col, width=width, anchor='center')
        self.stat_flow_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        flow_scrollbar = ttk.Scrollbar(flow_month_frame, orient=tk.VERTICAL, command=self.stat_flow_tree.yview)
        flow_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.stat_flow_tree.configure(yscrollcommand=flow_scrollbar.set)

        # === 国债统计 ===
        bond_frame = ttk.Frame(bond_tab, padding="15")
        bond_frame.pack(fill=tk.BOTH, expand=True)

        bond_summary_frame = ttk.LabelFrame(bond_frame, text="国债汇总", padding="10")
        bond_summary_frame.pack(fill=tk.X, pady=5)
        self.stat_bond_labels = {}
        bond_items = [
            ('total_trades', '交易次数'),
            ('total_amount', '交易金额'),
            ('total_interest', '利息收入')
        ]
        for i, (key, text) in enumerate(bond_items):
            ttk.Label(bond_summary_frame, text=f"{text}:", font=('Arial', 11)).grid(row=0, column=i*2, padx=10, pady=5, sticky='e')
            lbl = ttk.Label(bond_summary_frame, text="--", font=('Arial', 11, 'bold'), foreground='green')
            lbl.grid(row=0, column=i*2+1, padx=5, pady=5, sticky='w')
            self.stat_bond_labels[key] = lbl

        # 国债明细表格
        bond_detail_frame = ttk.LabelFrame(bond_frame, text="国债明细", padding="10")
        bond_detail_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        bond_columns = ('stock_name', 'trade_count', 'total_amount')
        self.stat_bond_tree = ttk.Treeview(bond_detail_frame, columns=bond_columns, show='headings', height=6)
        bond_headers = {'stock_name': ('证券名称', 150), 'trade_count': ('交易笔数', 100), 'total_amount': ('交易金额', 150)}
        for col, (text, width) in bond_headers.items():
            self.stat_bond_tree.heading(col, text=text)
            self.stat_bond_tree.column(col, width=width, anchor='center')
        self.stat_bond_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        bond_scrollbar = ttk.Scrollbar(bond_detail_frame, orient=tk.VERTICAL, command=self.stat_bond_tree.yview)
        bond_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.stat_bond_tree.configure(yscrollcommand=bond_scrollbar.set)

        # 国债利息明细
        bond_interest_frame = ttk.LabelFrame(bond_frame, text="国债利息收入明细", padding="10")
        bond_interest_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        interest_columns = ('date', 'interest')
        self.stat_interest_tree = ttk.Treeview(bond_interest_frame, columns=interest_columns, show='headings', height=6)
        interest_headers = {'date': ('日期', 150), 'interest': ('利息收入', 150)}
        for col, (text, width) in interest_headers.items():
            self.stat_interest_tree.heading(col, text=text)
            self.stat_interest_tree.column(col, width=width, anchor='center')
        self.stat_interest_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        interest_scrollbar = ttk.Scrollbar(bond_interest_frame, orient=tk.VERTICAL, command=self.stat_interest_tree.yview)
        interest_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.stat_interest_tree.configure(yscrollcommand=interest_scrollbar.set)

        # === 理财统计 ===
        fund_frame = ttk.Frame(fund_tab, padding="15")
        fund_frame.pack(fill=tk.BOTH, expand=True)

        fund_summary_frame = ttk.LabelFrame(fund_frame, text="理财汇总（国金金腾通货币A）", padding="10")
        fund_summary_frame.pack(fill=tk.X, pady=5)
        self.stat_fund_labels = {}
        fund_items = [
            ('total_trades', '交易次数'),
            ('buy_total', '申购总额'),
            ('sell_total', '赎回总额'),
            ('net_holding', '持仓余额')
        ]
        for i, (key, text) in enumerate(fund_items):
            row = i // 2
            col = (i % 2) * 2
            ttk.Label(fund_summary_frame, text=f"{text}:", font=('Arial', 11)).grid(row=row, column=col, padx=10, pady=5, sticky='e')
            lbl = ttk.Label(fund_summary_frame, text="--", font=('Arial', 11, 'bold'))
            lbl.grid(row=row, column=col+1, padx=5, pady=5, sticky='w')
            self.stat_fund_labels[key] = lbl

        # === 股票统计 ===
        stock_frame = ttk.Frame(stock_tab, padding="15")
        stock_frame.pack(fill=tk.BOTH, expand=True)

        stock_summary_frame = ttk.LabelFrame(stock_frame, text="股票交易汇总", padding="10")
        stock_summary_frame.pack(fill=tk.X, pady=5)
        self.stat_stock_labels = {}
        stock_items = [
            ('total_trades', '交易次数'),
            ('buy_amount', '买入总额'),
            ('sell_amount', '卖出总额')
        ]
        for i, (key, text) in enumerate(stock_items):
            ttk.Label(stock_summary_frame, text=f"{text}:", font=('Arial', 11)).grid(row=0, column=i*2, padx=10, pady=5, sticky='e')
            lbl = ttk.Label(stock_summary_frame, text="--", font=('Arial', 11, 'bold'))
            lbl.grid(row=0, column=i*2+1, padx=5, pady=5, sticky='w')
            self.stat_stock_labels[key] = lbl

        # 股票明细表格
        stock_detail_frame = ttk.LabelFrame(stock_frame, text="股票明细", padding="10")
        stock_detail_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        stock_columns = ('stock_name', 'trade_count', 'total_buy', 'total_sell')
        self.stat_stock_tree = ttk.Treeview(stock_detail_frame, columns=stock_columns, show='headings', height=10)
        stock_headers = {'stock_name': ('证券名称', 150), 'trade_count': ('交易笔数', 100), 'total_buy': ('买入数量', 120), 'total_sell': ('卖出数量', 120)}
        for col, (text, width) in stock_headers.items():
            self.stat_stock_tree.heading(col, text=text)
            self.stat_stock_tree.column(col, width=width, anchor='center')
        self.stat_stock_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        stock_scrollbar = ttk.Scrollbar(stock_detail_frame, orient=tk.VERTICAL, command=self.stat_stock_tree.yview)
        stock_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.stat_stock_tree.configure(yscrollcommand=stock_scrollbar.set)

        # 初始加载
        self.refresh_statistics()

    def refresh_statistics(self):
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("statistics_mod", os.path.join(os.path.dirname(__file__), 'statistics.py'))
            statistics_mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(statistics_mod)
            stats = statistics_mod.FundStatistics()
            try:
                comprehensive = stats.get_comprehensive_statistics()

                # === 综合概览 ===
                if hasattr(self, 'stat_acct_labels'):
                    self.stat_acct_labels['available_balance'].config(text=f"{comprehensive['account_balance']:,.2f}")
                    self.stat_acct_labels['total_assets'].config(text=f"{comprehensive['total_assets']:,.2f}")

                if hasattr(self, 'stat_profit_labels'):
                    bond_interest = comprehensive['bond']['total_interest']
                    stock_profit = comprehensive['stock']['sell_amount'] - comprehensive['stock']['buy_amount']
                    fund_profit = comprehensive['fund']['net_holding']
                    total_profit = bond_interest + stock_profit + fund_profit

                    self.stat_profit_labels['bond_interest'].config(text=f"{bond_interest:,.2f}", foreground='green')
                    self.stat_profit_labels['stock_profit'].config(text=f"{stock_profit:,.2f}", foreground='green' if stock_profit >= 0 else 'red')
                    self.stat_profit_labels['fund_profit'].config(text=f"{fund_profit:,.2f}", foreground='green' if fund_profit >= 0 else 'red')
                    self.stat_profit_labels['total_profit'].config(text=f"{total_profit:,.2f}", foreground='green' if total_profit >= 0 else 'red')

                if hasattr(self, 'stat_trade_labels'):
                    self.stat_trade_labels['flow_count'].config(text=f"{comprehensive['fund_flow']['total_count']} 条")
                    self.stat_trade_labels['trade_count'].config(text=f"{comprehensive['bond']['total_trades'] + comprehensive['fund']['total_trades'] + comprehensive['stock']['total_trades']} 条")
                    self.stat_trade_labels['bond_count'].config(text=f"{comprehensive['bond']['total_trades']} 条")
                    self.stat_trade_labels['fund_count'].config(text=f"{comprehensive['fund']['total_trades']} 条")
                    self.stat_trade_labels['stock_count'].config(text=f"{comprehensive['stock']['total_trades']} 条")

                # === 资金流水统计 ===
                if hasattr(self, 'stat_flow_labels'):
                    flow = comprehensive['fund_flow']
                    self.stat_flow_labels['total_count'].config(text=f"{flow['total_count']} 条")
                    self.stat_flow_labels['deposit_total'].config(text=f"{flow['deposit_total']:,.2f}", foreground='green')
                    self.stat_flow_labels['withdraw_total'].config(text=f"{flow['withdraw_total']:,.2f}", foreground='red')
                    self.stat_flow_labels['transfer_total'].config(text=f"{flow['transfer_total']:,.2f}")
                    self.stat_flow_labels['net_change'].config(text=f"{flow['net_change']:,.2f}", foreground='green' if flow['net_change'] >= 0 else 'red')

                if hasattr(self, 'stat_flow_tree'):
                    for item in self.stat_flow_tree.get_children():
                        self.stat_flow_tree.delete(item)
                    for m in comprehensive['fund_flow']['monthly_data']:
                        net = m['deposit'] - m['withdraw']
                        self.stat_flow_tree.insert('', tk.END, values=(
                            m['month'],
                            f"{m['deposit']:,.2f}",
                            f"{m['withdraw']:,.2f}",
                            f"{net:,.2f}"
                        ))

                # === 国债统计 ===
                if hasattr(self, 'stat_bond_labels'):
                    bond = comprehensive['bond']
                    self.stat_bond_labels['total_trades'].config(text=f"{bond['total_trades']} 笔")
                    self.stat_bond_labels['total_amount'].config(text=f"{bond['total_amount']:,.2f}")
                    self.stat_bond_labels['total_interest'].config(text=f"{bond['total_interest']:,.2f}", foreground='green')

                if hasattr(self, 'stat_bond_tree'):
                    for item in self.stat_bond_tree.get_children():
                        self.stat_bond_tree.delete(item)
                    for b in comprehensive['bond']['bond_details']:
                        self.stat_bond_tree.insert('', tk.END, values=(
                            b['stock_name'],
                            f"{b['trade_count']} 笔",
                            f"{b['total_amount']:,.2f}"
                        ))

                if hasattr(self, 'stat_interest_tree'):
                    for item in self.stat_interest_tree.get_children():
                        self.stat_interest_tree.delete(item)
                    for d in comprehensive['bond']['daily_interest']:
                        self.stat_interest_tree.insert('', tk.END, values=(
                            d['date'],
                            f"{d['interest']:,.2f}"
                        ))

                # === 理财统计 ===
                if hasattr(self, 'stat_fund_labels'):
                    fund = comprehensive['fund']
                    self.stat_fund_labels['total_trades'].config(text=f"{fund['total_trades']} 笔")
                    self.stat_fund_labels['buy_total'].config(text=f"{fund['buy_total']:,.2f}", foreground='red')
                    self.stat_fund_labels['sell_total'].config(text=f"{fund['sell_total']:,.2f}", foreground='green')
                    self.stat_fund_labels['net_holding'].config(text=f"{fund['net_holding']:,.2f}")

                # === 股票统计 ===
                if hasattr(self, 'stat_stock_labels'):
                    stock = comprehensive['stock']
                    self.stat_stock_labels['total_trades'].config(text=f"{stock['total_trades']} 笔")
                    self.stat_stock_labels['buy_amount'].config(text=f"{stock['buy_amount']:,.2f}", foreground='red')
                    self.stat_stock_labels['sell_amount'].config(text=f"{stock['sell_amount']:,.2f}", foreground='green')

                if hasattr(self, 'stat_stock_tree'):
                    for item in self.stat_stock_tree.get_children():
                        self.stat_stock_tree.delete(item)
                    for s in comprehensive['stock']['stock_details']:
                        self.stat_stock_tree.insert('', tk.END, values=(
                            s['stock_name'],
                            f"{s['trade_count']} 笔",
                            f"{s['total_buy']:,.0f}",
                            f"{s['total_sell']:,.0f}"
                        ))

                logging.info("统计数据刷新完成")
            finally:
                stats.close()
        except Exception as e:
            logging.error(f"刷新统计数据失败: {e}")

    def clear_log(self):
        self.log_text.delete(1.0, tk.END)
        self.log_text.insert(tk.END, "=== 股票交易系统 - 资金管理日志 ===\n")
        self.log_text.insert(tk.END, "日志已清空\n")
    
    def save_log(self):
        file_path = filedialog.asksaveasfilename(
            title="保存日志",
            defaultextension=".log",
            filetypes=[("日志文件", "*.log"), ("文本文件", "*.txt"), ("所有文件", "*.*")]
        )
        
        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(self.log_text.get(1.0, tk.END))
            messagebox.showinfo("成功", f"日志已保存到: {file_path}")

if __name__ == "__main__":
    root = tk.Tk()
    app = FundGUI(root)
    root.mainloop()
