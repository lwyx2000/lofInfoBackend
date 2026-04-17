"""
测试并获取 LOF 基金列表
"""
import akshare as ak
import pandas as pd

def test_lof_sources():
    """测试不同的 LOF 数据源"""
    
    print("=" * 70)
    print("测试 LOF 基金数据源")
    print("=" * 70)
    
    # 测试1: fund_etf_fund_daily_em - 当前使用的（包含ETF和LOF）
    print("\n[测试1] fund_etf_fund_daily_em() - 场内基金列表")
    try:
        df1 = ak.fund_etf_fund_daily_em()
        print(f"总数: {len(df1)}")
        print(f"列名: {df1.columns.tolist()}")
        
        # 分析代码前缀
        df1['代码'] = df1['基金代码'].astype(str)
        prefix_stats = df1['代码'].str[:2].value_counts()
        print("\n前缀分布:")
        print(prefix_stats.head(15))
        
        # 查看 16 开头的示例
        lof_16 = df1[df1['代码'].str.startswith('16')]
        print(f"\n16开头的基金数量: {len(lof_16)}")
        if len(lof_16) > 0:
            print("示例:")
            print(lof_16[['基金代码', '基金简称']].head(5).to_string(index=False))
        
    except Exception as e:
        print(f"失败: {e}")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    test_lof_sources()
