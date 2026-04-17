"""
导入已知的 LOF 基金列表到数据库
由于 akshare 没有提供批量获取 LOF 列表的接口，我们使用手动维护的知名 LOF 基金列表
"""
import duckdb
from config import DB_PATH

# 知名的 LOF 基金列表（可以持续更新）
KNOWN_LOF_FUNDS = [
    # 招商基金
    ("161725", "招商中证白酒指数", "LOF-指数型"),
    ("161724", "招商中证煤炭指数", "LOF-指数型"),
    ("161723", "招商中证银行指数", "LOF-指数型"),
    
    # 兴全基金
    ("163406", "兴全合润混合", "LOF-混合型"),
    ("163417", "兴全合宜混合", "LOF-混合型"),
    
    # 中欧基金
    ("166009", "中欧新趋势混合", "LOF-混合型"),
    ("166007", "中欧沪深300指数", "LOF-指数型"),
    
    # 景顺长城
    ("162605", "景顺长城鼎益混合", "LOF-混合型"),
    ("162607", "景顺长城资源垄断混合", "LOF-混合型"),
    
    # 南方基金
    ("160133", "南方恒生ETF联接", "LOF-指数型"),
    ("160106", "南方高增长混合", "LOF-混合型"),
    
    # 嘉实基金
    ("160723", "嘉实恒生国企指数", "LOF-指数型"),
    ("160719", "嘉实黄金", "LOF-商品型"),
    
    # 广发基金
    ("162719", "广发港股通恒生综合", "LOF-指数型"),
    
    # 富国基金
    ("161033", "富国智能汽车股票", "LOF-股票型"),
    ("161036", "富国娱乐传媒股票", "LOF-股票型"),
    
    # 易方达
    ("161128", "易方达标普信息科技", "LOF-指数型"),
    ("161129", "易方达标普生物科技", "LOF-指数型"),
    
    # 华宝基金
    ("162411", "华宝油气", "LOF-指数型"),
    ("162415", "华宝标普美国消费", "LOF-指数型"),
    
    # 诺安基金
    ("163208", "诺安油气能源", "LOF-指数型"),
    
    # 前海开源
    ("164401", "前海开源中证健康", "LOF-指数型"),
    
    # 红利类
    ("501029", "红利基金", "LOF-指数型"),
    ("501030", "景顺沪港深红利", "LOF-指数型"),
]

def import_lof_funds():
    """导入 LOF 基金到数据库"""
    print("=" * 70)
    print("导入 LOF 基金列表")
    print("=" * 70)
    
    conn = duckdb.connect(DB_PATH)
    
    # 创建表（如果不存在）
    conn.execute("""
        CREATE TABLE IF NOT EXISTS lof_funds (
            fund_code VARCHAR PRIMARY KEY,
            fund_name VARCHAR NOT NULL,
            fund_type VARCHAR,
            is_enabled BOOLEAN DEFAULT false,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # 统计现有数据
    existing_count = conn.execute("SELECT COUNT(*) FROM lof_funds").fetchone()[0]
    print(f"\n数据库中已有基金数: {existing_count}")
    
    # 插入或更新 LOF 基金
    inserted = 0
    updated = 0
    
    for code, name, ftype in KNOWN_LOF_FUNDS:
        try:
            # 检查是否已存在
            exists = conn.execute(
                "SELECT COUNT(*) FROM lof_funds WHERE fund_code = ?", 
                [code]
            ).fetchone()[0]
            
            if exists > 0:
                # 更新
                conn.execute("""
                    UPDATE lof_funds 
                    SET fund_name = ?, fund_type = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE fund_code = ?
                """, [name, ftype, code])
                updated += 1
            else:
                # 插入
                conn.execute("""
                    INSERT INTO lof_funds (fund_code, fund_name, fund_type, is_enabled)
                    VALUES (?, ?, ?, false)
                """, [code, name, ftype])
                inserted += 1
        except Exception as e:
            print(f"处理 {code} 失败: {e}")
    
    print(f"\n导入完成:")
    print(f"  新增: {inserted} 只")
    print(f"  更新: {updated} 只")
    
    # 显示最终统计
    total = conn.execute("SELECT COUNT(*) FROM lof_funds").fetchone()[0]
    print(f"  总计: {total} 只")
    
    # 显示所有 LOF 基金
    print(f"\nLOF 基金列表:")
    print("-" * 70)
    funds = conn.execute("""
        SELECT fund_code, fund_name, fund_type, is_enabled
        FROM lof_funds 
        ORDER BY fund_code
    """).fetchdf()
    
    for _, row in funds.iterrows():
        status = "[启用]" if row['is_enabled'] else "[禁用]"
        print(f"  {status} {row['fund_code']}  {row['fund_name']:<20}  {row['fund_type']}")
    
    print("-" * 70)
    
    conn.close()
    print("\n✅ 导入成功！")
    print("\n提示: 使用以下命令启用基金同步:")
    print("  python main.py enable 161725 163406 166009")

if __name__ == "__main__":
    import_lof_funds()
