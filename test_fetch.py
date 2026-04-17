"""
测试获取基金列表（禁用代理）
"""
import os
import sys

# 禁用所有代理
os.environ['HTTP_PROXY'] = ''
os.environ['HTTPS_PROXY'] = ''
os.environ['http_proxy'] = ''
os.environ['https_proxy'] = ''
os.environ['NO_PROXY'] = '*'

# 在导入 requests 之前设置
import requests
from requests.adapters import HTTPAdapter

# 创建 session 并禁用代理
session = requests.Session()
session.trust_env = False  # 忽略环境变量中的代理设置

# 猴子补丁：替换 requests 的默认 session
original_session = requests.session
requests.session = lambda: session

print("代理已禁用，尝试获取基金列表...\n")

try:
    import akshare as ak
    
    print("正在获取场内基金列表...")
    df = ak.fund_etf_fund_daily_em()
    
    if df.empty:
        print("❌ 获取失败：返回空数据")
        sys.exit(1)
    
    print(f"✅ 成功获取 {len(df)} 只场内基金\n")
    
    # 确保基金代码是字符串
    df['基金代码'] = df['基金代码'].astype(str)
    
    # 分析前缀分布
    print("基金代码前缀分布 (前10):")
    prefix_stats = df['基金代码'].str[:2].value_counts().head(10)
    for prefix, count in prefix_stats.items():
        print(f"  {prefix}: {count} 只")
    
    # 统计 LOF 基金
    lof_16 = df[df['基金代码'].str.startswith('16')]
    lof_50 = df[df['基金代码'].str.startswith('50')]
    
    print(f"\nLOF基金统计:")
    print(f"  16开头 (深交所LOF): {len(lof_16)} 只")
    print(f"  50开头 (上交所LOF): {len(lof_50)} 只")
    print(f"  LOF总计: {len(lof_16) + len(lof_50)} 只")
    
    if len(lof_16) > 0:
        print(f"\n16开头LOF示例 (前15只):")
        print(lof_16[['基金代码', '基金简称']].head(15).to_string(index=False))
    
    if len(lof_50) > 0:
        print(f"\n50开头LOF示例:")
        print(lof_50[['基金代码', '基金简称']].head(10).to_string(index=False))
    
    # 保存结果
    print(f"\n保存基金列表到 lof_funds_list.csv...")
    df.to_csv('lof_funds_list.csv', index=False, encoding='utf-8-sig')
    print("✅ 保存成功")
    
except Exception as e:
    print(f"❌ 获取失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
