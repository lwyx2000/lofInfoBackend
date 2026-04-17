"""
使用示例 - 演示如何使用LOF基金数据获取工具
"""
from data_fetcher import LOFDataFetcher
import pandas as pd


def example_1_get_lof_list():
    """示例1: 获取所有LOF基金列表"""
    print("\n" + "="*60)
    print("示例1: 获取所有LOF基金列表")
    print("="*60)

    fetcher = LOFDataFetcher()
    lof_df = fetcher.get_lof_list()

    if not lof_df.empty:
        print(f"\n总共获取到 {len(lof_df)} 只场内基金\n")

        # 筛选LOF基金（代码以16开头）
        lof_only = lof_df[lof_df['基金代码'].str.startswith('16')]
        print(f"其中LOF基金（16开头）有 {len(lof_only)} 只\n")

        # 显示前10只LOF基金
        print("前10只LOF基金:")
        print("-" * 80)
        for idx, row in lof_only.head(10).iterrows():
            print(f"代码: {row['基金代码']:10} | 名称: {row['基金简称']:20} | "
                  f"净值: {row.get('2026-04-14-单位净值', 'N/A'):>10} | "
                  f"市价: {row.get('市价', 'N/A'):>10}")
        print("-" * 80)

        return lof_df
    return pd.DataFrame()


def example_2_get_nav_data(fund_code="161725"):
    """示例2: 获取基金净值数据"""
    print("\n" + "="*60)
    print(f"示例2: 获取基金 {fund_code} 的净值数据")
    print("="*60)

    fetcher = LOFDataFetcher()
    nav_df = fetcher.get_daily_nav(fund_code)

    if not nav_df.empty:
        print(f"\n共获取到 {len(nav_df)} 条净值记录\n")

        # 显示最近10天的净值
        print("最近10天净值数据:")
        print("-" * 80)
        print(f"{'日期':<12} {'单位净值':<10} {'累计净值':<10} {'日增长率':<10} {'状态':<15}")
        print("-" * 80)

        for _, row in nav_df.tail(10).iterrows():
            growth = f"{row['日增长率']}%" if '日增长率' in row and row['日增长率'] else "N/A"
            status = row.get('申购状态', 'N/A')
            print(f"{row['净值日期']:<12} {row['单位净值']:<10.4f} {row['累计净值']:<10.4f} "
                  f"{growth:<10} {status:<15}")
        print("-" * 80)

        # 计算统计信息
        if '单位净值' in nav_df.columns:
            latest_nav = nav_df.iloc[-1]['单位净值']
            earliest_nav = nav_df.iloc[0]['单位净值']
            growth_rate = ((latest_nav - earliest_nav) / earliest_nav) * 100

            print(f"\n统计信息:")
            print(f"  最新净值: {latest_nav:.4f}")
            print(f"  期间涨跌幅: {growth_rate:.2f}%")
            print(f"  最高净值: {nav_df['单位净值'].max():.4f}")
            print(f"  最低净值: {nav_df['单位净值'].min():.4f}")

        return nav_df
    return pd.DataFrame()


def example_3_get_trading_data(fund_code="161725"):
    """示例3: 获取基金交易数据"""
    print("\n" + "="*60)
    print(f"示例3: 获取基金 {fund_code} 的交易数据")
    print("="*60)

    fetcher = LOFDataFetcher()
    trading_df = fetcher.get_daily_trading(fund_code)

    if not trading_df.empty:
        print(f"\n共获取到 {len(trading_df)} 条交易记录\n")

        # 显示最近10天的交易数据
        print("最近10天交易数据:")
        print("-" * 90)
        print(f"{'日期':<12} {'开盘':<8} {'收盘':<8} {'最高':<8} {'最低':<8} "
              f"{'成交量':<12} {'涨跌幅':<10}")
        print("-" * 90)

        for _, row in trading_df.tail(10).iterrows():
            change = f"{row['涨跌幅']}%" if '涨跌幅' in row and row['涨跌幅'] else "N/A"
            volume = f"{row['成交量']:,.0f}" if '成交量' in row and row['成交量'] else "N/A"
            print(f"{row['日期']:<12} {row.get('开盘', 0):<8.3f} {row.get('收盘', 0):<8.3f} "
                  f"{row.get('最高', 0):<8.3f} {row.get('最低', 0):<8.3f} "
                  f"{volume:<12} {change:<10}")
        print("-" * 90)

        # 计算统计信息
        if '收盘' in trading_df.columns:
            latest_close = trading_df.iloc[-1]['收盘']
            print(f"\n统计信息:")
            print(f"  最新收盘价: {latest_close:.3f}")
            print(f"  期间最高: {trading_df['最高'].max():.3f}")
            print(f"  期间最低: {trading_df['最低'].min():.3f}")
            print(f"  平均成交量: {trading_df['成交量'].mean():,.0f}")

        return trading_df
    return pd.DataFrame()


def example_4_analyze_fund(fund_code="161725"):
    """示例4: 基金分析"""
    print("\n" + "="*60)
    print(f"示例4: 基金 {fund_code} 综合分析")
    print("="*60)

    fetcher = LOFDataFetcher()

    # 获取净值数据
    nav_df = fetcher.get_daily_nav(fund_code)

    # 获取交易数据
    trading_df = fetcher.get_daily_trading(fund_code)

    if not nav_df.empty and not trading_df.empty:
        print("\n【净值与交易价格对比分析】")
        print("-" * 80)

        # 获取最新数据
        latest_nav = nav_df.iloc[-1]
        latest_trading = trading_df.iloc[-1]

        nav_value = latest_nav['单位净值']
        market_price = latest_trading['收盘']

        # 计算折溢价率
        premium_rate = ((market_price - nav_value) / nav_value) * 100

        print(f"净值日期: {latest_nav['净值日期']}")
        print(f"单位净值: {nav_value:.4f}")
        print(f"交易日期: {latest_trading['日期']}")
        print(f"收盘价格: {market_price:.3f}")
        print(f"折溢价率: {premium_rate:.2f}%")

        if premium_rate > 0:
            print(f"状态: 溢价交易（市场价格高于净值）")
        elif premium_rate < 0:
            print(f"状态: 折价交易（市场价格低于净值）")
        else:
            print(f"状态: 平价交易")

        print("-" * 80)

        # 近期表现
        print("\n【近期表现】")
        print("-" * 80)

        # 最近5天的净值变化
        recent_nav = nav_df.tail(5)
        if len(recent_nav) >= 5:
            nav_change = ((recent_nav.iloc[-1]['单位净值'] - recent_nav.iloc[0]['单位净值'])
                         / recent_nav.iloc[0]['单位净值']) * 100
            print(f"近5天净值变化: {nav_change:.2f}%")

        # 最近5天的交易价格变化
        recent_trading = trading_df.tail(5)
        if len(recent_trading) >= 5:
            trading_change = ((recent_trading.iloc[-1]['收盘'] - recent_trading.iloc[0]['收盘'])
                             / recent_trading.iloc[0]['收盘']) * 100
            print(f"近5天价格变化: {trading_change:.2f}%")

        # 平均折溢价率
        print("-" * 80)


def main():
    """运行所有示例"""
    print("\n" + "="*60)
    print("LOF基金数据获取工具 - 使用示例")
    print("="*60)

    # 示例1: 获取LOF基金列表
    lof_list = example_1_get_lof_list()

    # 示例2: 获取净值数据
    nav_data = example_2_get_nav_data("161725")

    # 示例3: 获取交易数据
    trading_data = example_3_get_trading_data("161725")

    # 示例4: 基金分析
    example_4_analyze_fund("161725")

    print("\n" + "="*60)
    print("所有示例运行完成！")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
