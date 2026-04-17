import pandas as pd

df = pd.read_csv('lof_funds_list.csv')

print('基金类型分布 (前20):')
print(df['类型'].value_counts().head(20))

print(f'\n总记录数: {len(df)}')

# 查找类型中包含LOF的基金
lof_types = df[df['类型'].str.contains('LOF', case=False, na=False)]
print(f'类型中包含LOF的基金数: {len(lof_types)}')

if len(lof_types) > 0:
    print('\nLOF基金列表:')
    print(lof_types[['基金代码', '基金简称', '类型']].to_string(index=False))
else:
    print('\n❌ 数据源中没有LOF基金，这个接口只返回ETF基金')
    print('\n建议：需要使用其他数据源或手动添加已知的LOF基金代码')
