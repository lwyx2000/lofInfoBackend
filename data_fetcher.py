"""
LOF基金数据获取模块
使用akshare获取A股LOF基金的各种数据
"""
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
import time
from tqdm import tqdm


class LOFDataFetcher:
    """LOF基金数据获取器"""

    def __init__(self):
        self.fetch_delay = 0.5  # 请求间隔，避免过于频繁

    def get_lof_list(self):
        """
        获取所有LOF基金列表
        
        使用 akshare 的 fund_lof_spot_em() 接口
        该接口返回所有 LOF 基金的实时行情数据
        
        Returns:
            DataFrame: 包含LOF基金代码、名称等信息
        """
        try:
            # 使用 LOF 专用接口获取所有 LOF 基金
            lof_df = ak.fund_lof_spot_em()
            
            if lof_df.empty:
                return pd.DataFrame()
            
            # 重命名列以匹配数据库字段
            column_mapping = {
                '代码': '基金代码',
                '名称': '基金简称',
            }
            
            for old_col, new_col in column_mapping.items():
                if old_col in lof_df.columns:
                    lof_df.rename(columns={old_col: new_col}, inplace=True)
            
            # 确保基金代码是字符串类型
            if '基金代码' in lof_df.columns:
                lof_df['基金代码'] = lof_df['基金代码'].astype(str)
            
            print(f"✅ 成功获取 {len(lof_df)} 只 LOF 基金")
            
            return lof_df
        except Exception as e:
            print(f"获取LOF基金列表失败: {e}")
            import traceback
            traceback.print_exc()
            return pd.DataFrame()

    def get_daily_nav(self, fund_code, start_date=None, end_date=None):
        """
        获取基金每日净值数据
        Args:
            fund_code: 基金代码
            start_date: 开始日期，格式YYYYMMDD
            end_date: 结束日期，格式YYYYMMDD
        Returns:
            DataFrame: 包含净值数据
        """
        try:
            if start_date is None:
                start_date = (datetime.now() - timedelta(days=365)).strftime('%Y%m%d')
            if end_date is None:
                end_date = datetime.now().strftime('%Y%m%d')

            # 获取基金净值历史（场内交易基金）
            nav_df = ak.fund_etf_fund_info_em(
                fund=fund_code,
                start_date=start_date,
                end_date=end_date
            )
            return nav_df
        except Exception as e:
            print(f"获取基金{fund_code}净值数据失败: {e}")
            return pd.DataFrame()

    def get_daily_trading(self, fund_code, period="daily"):
        """
        获取基金二级市场交易数据
        Args:
            fund_code: 基金代码
            period: 周期，daily/weekly/monthly
        Returns:
            DataFrame: 包含交易数据（开盘价、收盘价、成交量等）
        """
        try:
            # 获取ETF/LOF实时行情
            trading_df = ak.fund_etf_hist_em(
                symbol=fund_code,
                period=period,
                adjust="qfq"  # 前复权
            )
            return trading_df
        except Exception as e:
            print(f"获取基金{fund_code}交易数据失败: {e}")
            return pd.DataFrame()

    def get_holdings(self, fund_code, year=None, quarter=None):
        """
        获取基金持仓信息
        Args:
            fund_code: 基金代码
            year: 年份
            quarter: 季度 (1, 2, 3, 4)
        Returns:
            dict: 包含股票持仓、债券持仓等
        """
        try:
            holdings = {}

            # 获取股票持仓
            stock_holdings = ak.fund_portfolio_hold_em(
                symbol=fund_code,
                date=f"{year}Q{quarter}" if year and quarter else None
            )
            holdings['stocks'] = stock_holdings

            # 获取债券持仓
            bond_holdings = ak.fund_portfolio_bond_hold_em(
                symbol=fund_code,
                date=f"{year}Q{quarter}" if year and quarter else None
            )
            holdings['bonds'] = bond_holdings

            return holdings
        except Exception as e:
            print(f"获取基金{fund_code}持仓数据失败: {e}")
            return {}

    def get_fund_basic_info(self, fund_code):
        """
        获取基金基本信息
        Args:
            fund_code: 基金代码
        Returns:
            dict: 基金基本信息
        """
        try:
            # 获取基金详细信息
            info_df = ak.fund_name_em()
            fund_info = info_df[info_df['基金代码'] == fund_code]

            if not fund_info.empty:
                return fund_info.iloc[0].to_dict()
            return {}
        except Exception as e:
            print(f"获取基金{fund_code}基本信息失败: {e}")
            return {}

    def get_all_lof_daily_data(self, lof_codes, data_type='nav'):
        """
        批量获取多个LOF基金的指定类型数据
        Args:
            lof_codes: 基金代码列表
            data_type: 数据类型 'nav'(净值), 'trading'(交易), 'holdings'(持仓)
        Returns:
            dict: {fund_code: data}
        """
        results = {}

        for code in tqdm(lof_codes, desc=f"获取{data_type}数据"):
            if data_type == 'nav':
                data = self.get_daily_nav(code)
            elif data_type == 'trading':
                data = self.get_daily_trading(code)
            elif data_type == 'holdings':
                data = self.get_holdings(code)
            else:
                data = None

            if data is not None and (isinstance(data, pd.DataFrame) and not data.empty or
                                     isinstance(data, dict) and data):
                results[code] = data

            time.sleep(self.fetch_delay)  # 控制请求频率

        return results


if __name__ == "__main__":
    # 测试
    fetcher = LOFDataFetcher()

    # 获取LOF基金列表
    print("正在获取LOF基金列表...")
    lof_list = fetcher.get_lof_list()
    print(f"共获取到 {len(lof_list)} 只LOF基金")
    print(lof_list.head())
