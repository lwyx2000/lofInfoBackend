"""
数据处理和入库模块
负责将获取的数据处理后存入DuckDB数据库
"""
import pandas as pd
from datetime import datetime, date
from database import DatabaseManager
from data_fetcher import LOFDataFetcher
from tqdm import tqdm
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataProcessor:
    """数据处理器"""

    def __init__(self):
        self.fetcher = LOFDataFetcher()
        self.db = DatabaseManager()

    def sync_nav_for_enabled_funds(self, days=365, triggered_by='system'):
        """
        同步已启用基金的净值数据
        Args:
            days: 获取最近多少天的数据
            triggered_by: 触发者 (system/manual)
        Returns:
            int: 处理的记录数
        """
        # 记录任务开始
        log_id = self.db.log_task_start('净值数据同步', 'sync_nav', triggered_by)
        
        try:
            # 获取已启用的基金
            enabled_funds = self.db.get_enabled_funds()
            
            if enabled_funds.empty:
                self.db.log_task_complete(log_id, 'completed', '没有启用的基金', 0)
                logger.info("没有启用的基金，跳过净值同步")
                return 0
            
            fund_codes = enabled_funds['fund_code'].tolist()
            logger.info(f"开始同步 {len(fund_codes)} 只基金的净值数据")
            
            total_records = 0
            processed_count = 0
            
            for code in tqdm(fund_codes, desc="处理净值数据"):
                try:
                    nav_df = self.fetcher.get_daily_nav(code)
                    
                    if nav_df.empty:
                        continue
                    
                    records = []
                    for _, row in nav_df.iterrows():
                        growth_rate = row.get('日增长率')
                        if isinstance(growth_rate, str):
                            growth_rate = growth_rate.replace('%', '')
                        
                        record = {
                            'fund_code': code,
                            'nav_date': self._parse_date(row.get('净值日期', '')),
                            'unit_nav': self._safe_float(row.get('单位净值')),
                            'accumulated_nav': self._safe_float(row.get('累计净值')),
                            'daily_growth_rate': self._safe_float(growth_rate),
                            'purchase_status': str(row.get('申购状态', '')) if row.get('申购状态') else None,
                            'redemption_status': str(row.get('赎回状态', '')) if row.get('赎回状态') else None,
                        }
                        
                        if record['nav_date'] and record['unit_nav']:
                            records.append(record)
                    
                    if records:
                        inserted = self.db.batch_insert_nav_records(records)
                        total_records += inserted
                        processed_count += 1
                
                except Exception as e:
                    logger.error(f"处理基金{code}净值数据失败: {e}")
                    continue
            
            self.db.log_task_complete(log_id, 'completed', f'成功处理{processed_count}只基金', total_records)
            logger.info(f"成功处理 {processed_count} 只基金，插入 {total_records} 条净值记录")
            return total_records
            
        except Exception as e:
            self.db.log_task_complete(log_id, 'failed', str(e), 0)
            logger.error(f"净值数据同步失败: {e}", exc_info=True)
            return 0

    def sync_holdings_for_enabled_funds(self, years=None, triggered_by='system'):
        """
        同步已启用基金的历史持仓数据
        Args:
            years: 年份列表
            triggered_by: 触发者
        Returns:
            int: 处理的记录数
        """
        log_id = self.db.log_task_start('持仓数据同步', 'sync_holdings', triggered_by)
        
        try:
            enabled_funds = self.db.get_enabled_funds()
            
            if enabled_funds.empty:
                self.db.log_task_complete(log_id, 'completed', '没有启用的基金', 0)
                logger.info("没有启用的基金，跳过持仓同步")
                return 0
            
            fund_codes = enabled_funds['fund_code'].tolist()
            
            if years is None:
                current_year = datetime.now().year
                years = [current_year, current_year - 1]
            
            logger.info(f"开始同步 {len(fund_codes)} 只基金的持仓数据")
            
            total_records = 0
            quarters = [1, 2, 3, 4]
            
            for code in tqdm(fund_codes, desc="处理持仓数据"):
                for year in years:
                    for quarter in quarters:
                        try:
                            holdings = self.fetcher.get_holdings(code, year, quarter)
                            
                            if not holdings:
                                continue
                            
                            report_date = date(year, quarter * 3, 1)
                            
                            # 处理股票持仓
                            if 'stocks' in holdings and not holdings['stocks'].empty:
                                for _, stock_row in holdings['stocks'].iterrows():
                                    try:
                                        nav_ratio = stock_row.get('占净值比例')
                                        if isinstance(nav_ratio, str):
                                            nav_ratio = nav_ratio.replace('%', '')
                                        
                                        record = {
                                            'fund_code': code,
                                            'report_date': report_date,
                                            'holding_type': 'stock',
                                            'security_code': str(stock_row.get('股票代码', '')),
                                            'security_name': str(stock_row.get('股票名称', '')),
                                            'holding_shares': self._safe_float(stock_row.get('持股数')),
                                            'holding_market_value': self._safe_float(stock_row.get('持股市值')),
                                            'nav_ratio': self._safe_float(nav_ratio),
                                            'industry': str(stock_row.get('所属行业', '')),
                                        }
                                        
                                        if record['security_code']:
                                            if self.db.insert_holding_record(record):
                                                total_records += 1
                                    except Exception:
                                        continue
                            
                            # 处理债券持仓
                            if 'bonds' in holdings and not holdings['bonds'].empty:
                                for _, bond_row in holdings['bonds'].iterrows():
                                    try:
                                        nav_ratio = bond_row.get('占净值比例')
                                        if isinstance(nav_ratio, str):
                                            nav_ratio = nav_ratio.replace('%', '')
                                        
                                        record = {
                                            'fund_code': code,
                                            'report_date': report_date,
                                            'holding_type': 'bond',
                                            'security_code': str(bond_row.get('债券代码', '')),
                                            'security_name': str(bond_row.get('债券名称', '')),
                                            'holding_shares': self._safe_float(bond_row.get('持仓量')),
                                            'holding_market_value': self._safe_float(bond_row.get('持仓市值')),
                                            'nav_ratio': self._safe_float(nav_ratio),
                                        }
                                        
                                        if record['security_code']:
                                            if self.db.insert_holding_record(record):
                                                total_records += 1
                                    except Exception:
                                        continue
                        
                        except Exception:
                            continue
            
            self.db.log_task_complete(log_id, 'completed', f'同步完成', total_records)
            logger.info(f"成功插入 {total_records} 条持仓记录")
            return total_records
            
        except Exception as e:
            self.db.log_task_complete(log_id, 'failed', str(e), 0)
            logger.error(f"持仓数据同步失败: {e}", exc_info=True)
            return 0

    def update_fund_list(self, triggered_by='system'):
        """更新基金列表"""
        log_id = self.db.log_task_start('基金列表更新', 'update_fund_list', triggered_by)
        
        try:
            inserted = self.db.update_fund_list()
            self.db.log_task_complete(log_id, 'completed', f'新增{inserted}只基金', inserted)
            logger.info(f"基金列表更新完成，新增 {inserted} 只基金")
            return inserted
        except Exception as e:
            self.db.log_task_complete(log_id, 'failed', str(e), 0)
            logger.error(f"基金列表更新失败: {e}", exc_info=True)
            return 0

    def _parse_date(self, date_str):
        """解析日期字符串"""
        if not date_str or pd.isna(date_str):
            return None
        
        try:
            if isinstance(date_str, (datetime, date)):
                return date_str if isinstance(date_str, date) else date_str.date()
            
            date_str = str(date_str).strip()
            
            for fmt in ['%Y-%m-%d', '%Y%m%d', '%Y/%m/%d']:
                try:
                    return datetime.strptime(date_str, fmt).date()
                except ValueError:
                    continue
            
            return None
        except Exception:
            return None

    def _safe_float(self, value):
        """安全转换为浮点数"""
        if value is None or pd.isna(value):
            return None
        
        try:
            if isinstance(value, str):
                value = value.strip().replace(',', '').replace('%', '')
                if not value or value == '-' or value == 'N/A':
                    return None
            return float(value)
        except (ValueError, TypeError):
            return None
