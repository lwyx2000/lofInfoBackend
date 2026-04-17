"""
清理数据库中的非LOF基金
只保留以16或50开头的真正LOF基金
"""
import duckdb
from config import DB_PATH

def clean_database():
    """清理非LOF基金"""
    print("=" * 60)
    print("LOF基金清理工具")
    print("=" * 60)
    
    conn = duckdb.connect(DB_PATH)
    
    # 统计当前状态
    total_before = conn.execute("SELECT COUNT(*) FROM lof_funds").fetchone()[0]
    print(f"\n清理前基金总数: {total_before}")
    
    # 分析基金代码前缀分布
    print("\n当前基金代码前缀分布:")
    prefix_dist = conn.execute("""
        SELECT substr(fund_code, 1, 2) as prefix, 
               COUNT(*) as count 
        FROM lof_funds 
        GROUP BY substr(fund_code, 1, 2) 
        ORDER BY count DESC
    """).fetchdf()
    print(prefix_dist.to_string(index=False))
    
    # 显示一些非 LOF 基金示例
    print("\n即将删除的非LOF基金示例 (前10只):")
    non_lof_sample = conn.execute("""
        SELECT fund_code, fund_name, fund_type
        FROM lof_funds 
        WHERE fund_code NOT LIKE '16%' 
          AND fund_code NOT LIKE '50%'
        ORDER BY fund_code 
        LIMIT 10
    """).fetchdf()
    
    if not non_lof_sample.empty:
        print(non_lof_sample.to_string(index=False))
    else:
        print("没有非LOF基金，数据库中已经是纯LOF基金列表")
        conn.close()
        return
    
    # 确认删除
    confirm = input("\n是否继续删除非LOF基金？(yes/no): ")
    if confirm.lower() != 'yes':
        print("操作已取消")
        conn.close()
        return
    
    # 执行删除
    result = conn.execute("""
        DELETE FROM lof_funds 
        WHERE fund_code NOT LIKE '16%' 
          AND fund_code NOT LIKE '50%'
    """)
    deleted = result.rowcount
    
    # 统计清理后状态
    total_after = conn.execute("SELECT COUNT(*) FROM lof_funds").fetchone()[0]
    lof_16 = conn.execute("SELECT COUNT(*) FROM lof_funds WHERE fund_code LIKE '16%'").fetchone()[0]
    lof_50 = conn.execute("SELECT COUNT(*) FROM lof_funds WHERE fund_code LIKE '50%'").fetchone()[0]
    
    print(f"\n清理完成!")
    print(f"  删除数量: {deleted}")
    print(f"  剩余总数: {total_after}")
    print(f"    - 16开头 (深交所LOF): {lof_16}")
    print(f"    - 50开头 (上交所LOF): {lof_50}")
    
    # 显示 LOF 基金示例
    print(f"\nLOF基金示例 (前20只):")
    lof_sample = conn.execute("""
        SELECT fund_code, fund_name, fund_type
        FROM lof_funds 
        ORDER BY fund_code 
        LIMIT 20
    """).fetchdf()
    print(lof_sample.to_string(index=False))
    
    conn.close()
    print("\n" + "=" * 60)


if __name__ == "__main__":
    clean_database()
