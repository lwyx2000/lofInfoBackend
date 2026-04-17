"""
尝试多种方法获取 LOF 基金列表
"""
import os
os.environ['HTTP_PROXY'] = ''
os.environ['HTTPS_PROXY'] = ''
os.environ['http_proxy'] = ''
os.environ['https_proxy'] = ''

import requests
session = requests.Session()
session.trust_env = False
requests.session = lambda: session

import akshare as ak
import pandas as pd

print("=" * 70)
print("尝试获取 LOF 基金列表")
print("=" * 70)

# 方法1: 尝试 fund_lof_spot_em (LOF实时行情)
print("\n[方法1] 尝试获取 LOF 实时行情（需要已知代码）...")
try:
    # 测试几个已知的 LOF 代码
    test_codes = ['161725', '163406', '166009']
    for code in test_codes:
        try:
            spot_df = ak.fund_lof_spot_em(symbol=code)
            if not spot_df.empty:
                print(f"  ✅ {code}: {spot_df.iloc[0].get('名称', 'N/A')}")
        except Exception as e:
            print(f"  ❌ {code}: {str(e)[:50]}")
except Exception as e:
    print(f"  ❌ 失败: {e}")

# 方法2: 尝试从天天基金网获取所有基金，然后筛选LOF
print("\n[方法2] 尝试获取所有开放式基金列表...")
try:
    all_funds = ak.fund_name_em()
    print(f"  总基金数: {len(all_funds)}")
    
    if not all_funds.empty:
        print(f"  列名: {all_funds.columns.tolist()}")
        print(f"\n  前10只基金:")
        print(all_funds.head(10).to_string(index=False))
        
        # 查找包含 "LOF" 的基金
        if '基金简称' in all_funds.columns:
            lof_mask = all_funds['基金简称'].str.contains('LOF', case=False, na=False)
            lof_funds = all_funds[lof_mask]
            print(f"\n  名称中包含LOF的基金: {len(lof_funds)} 只")
            if len(lof_funds) > 0:
                print(lof_funds.head(10).to_string(index=False))
                
except Exception as e:
    print(f"  ❌ 失败: {e}")
    import traceback
    traceback.print_exc()

# 方法3: 检查是否有专门的 LOF 列表接口
print("\n[方法3] 查找 akshare 中的 LOF 相关函数...")
lof_funcs = [f for f in dir(ak) if 'lof' in f.lower()]
print(f"  LOF相关函数: {lof_funcs}")

print("\n" + "=" * 70)
print("结论:")
print("  akshare 目前没有提供批量获取所有 LOF 基金列表的接口")
print("  只能通过已知的 LOF 基金代码逐个查询")
print("=" * 70)
