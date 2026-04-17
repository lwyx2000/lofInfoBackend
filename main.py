"""
LOF基金数据同步主程序 (DuckDB版)
支持按需同步、定时任务和手动触发
"""
import schedule
import time
import argparse
import logging
import os
from datetime import datetime
from data_processor import DataProcessor
from database import DatabaseManager

# 确保logs目录存在
os.makedirs('logs', exist_ok=True)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/lof_data.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def init_database():
    """初始化数据库"""
    logger.info("初始化DuckDB数据库...")
    # CLI 模式使用独立连接，不使用连接池
    db = DatabaseManager(use_pool=False)
    db.create_tables()
    
    # 初始化基金列表
    count = db.init_fund_list()
    if count > 0:
        logger.info(f"导入 {count} 只基金，请使用 enable 命令启用需要同步的基金")
    
    logger.info("数据库初始化完成")
    db.close()


def show_stats():
    """显示数据统计"""
    db = DatabaseManager(use_pool=False)
    
    try:
        stats = db.get_stats()
        
        print("\n" + "=" * 60)
        print("LOF基金数据统计")
        print("=" * 60)
        print(f"基金总数:     {stats['total_funds']}")
        print(f"已启用基金:   {stats['enabled_funds']}")
        print(f"净值记录数:   {stats['nav_records']}")
        print(f"交易记录数:   {stats['trading_records']}")
        print(f"持仓记录数:   {stats['holding_records']}")
        print("=" * 60)
    finally:
        db.close()


def list_funds(keyword=None, enabled_only=False):
    """列出基金"""
    db = DatabaseManager(use_pool=False)
    
    try:
        if enabled_only:
            funds = db.get_enabled_funds()
            funds['is_enabled'] = True  # Add column for display
            title = "已启用的基金"
        else:
            funds = db.get_all_funds()
            title = "所有基金"
        
        if keyword:
            funds = funds[
                funds['fund_code'].str.contains(keyword, case=False) |
                funds['fund_name'].str.contains(keyword, case=False)
            ]
        
        if funds.empty:
            print(f"\n未找到匹配的基金")
            return
        
        print(f"\n{title} (共{len(funds)}条):")
        print("-" * 70)
        print(f"{'状态':<6} {'代码':<10} {'名称':<25} {'类型':<15}")
        print("-" * 70)
        
        for _, fund in funds.iterrows():
            is_enabled = fund.get('is_enabled', False)
            # Handle both boolean and integer types
            status = "[启用]" if (is_enabled is True or is_enabled == 1) else "[禁用]"
            fund_type = fund.get('fund_type', 'N/A')[:13]
            print(f"{status:<6} {fund['fund_code']:<10} {fund['fund_name']:<25} {fund_type:<15}")
        
        print("-" * 70)
    finally:
        db.close()


def enable_fund(fund_codes):
    """启用基金同步"""
    db = DatabaseManager(use_pool=False)
    
    try:
        for code in fund_codes:
            db.enable_fund(code)
            print(f"已启用基金: {code}")
        
        print(f"\n成功启用 {len(fund_codes)} 只基金")
    finally:
        db.close()


def disable_fund(fund_codes):
    """禁用基金同步"""
    db = DatabaseManager(use_pool=False)
    
    try:
        for code in fund_codes:
            db.disable_fund(code)
            print(f"已禁用基金: {code}")
        
        print(f"\n成功禁用 {len(fund_codes)} 只基金")
    finally:
        db.close()


def sync_nav(triggered_by='manual'):
    """同步净值数据"""
    processor = DataProcessor()
    try:
        count = processor.sync_nav_for_enabled_funds(triggered_by=triggered_by)
        print(f"\n净值数据同步完成，插入 {count} 条记录")
    finally:
        processor.db.close()


def sync_holdings(triggered_by='manual'):
    """同步持仓数据"""
    processor = DataProcessor()
    try:
        count = processor.sync_holdings_for_enabled_funds(triggered_by=triggered_by)
        print(f"\n持仓数据同步完成，插入 {count} 条记录")
    finally:
        processor.db.close()


def update_fund_list(triggered_by='manual'):
    """更新基金列表"""
    processor = DataProcessor()
    try:
        count = processor.update_fund_list(triggered_by=triggered_by)
        print(f"\n基金列表更新完成，新增 {count} 只基金")
    finally:
        processor.db.close()


def show_logs(limit=20):
    """显示任务日志"""
    db = DatabaseManager(use_pool=False)
    
    try:
        logs = db.get_task_logs(limit)
        
        if logs.empty:
            print("\n暂无任务日志")
            return
        
        print(f"\n最近 {min(limit, len(logs))} 条任务日志:")
        print("-" * 100)
        print(f"{'ID':<6} {'任务名称':<15} {'类型':<15} {'状态':<10} {'记录数':<8} {'触发方式':<10} {'开始时间':<20}")
        print("-" * 100)
        
        for _, log in logs.iterrows():
            started = str(log['started_at'])[:19] if log['started_at'] else 'N/A'
            triggered = log.get('triggered_by', 'system')
            status_icon = "OK" if log['status'] == 'completed' else "FAIL" if log['status'] == 'failed' else "RUN"
            print(f"{log['id']:<6} {log['task_name']:<15} {log['task_type']:<15} "
                  f"{status_icon:<4} {log['records_processed']:<8} {triggered:<10} {started:<20}")
        
        print("-" * 100)
    finally:
        db.close()


def scheduled_update_fund_list():
    """定时任务：更新基金列表（周末执行）"""
    logger.info("执行定时任务：更新基金列表")
    update_fund_list(triggered_by='system')


def scheduled_sync_nav():
    """定时任务：同步净值数据（每日执行）"""
    logger.info("执行定时任务：同步净值数据")
    sync_nav(triggered_by='system')


def scheduled_sync_holdings():
    """定时任务：同步持仓数据（周末执行）"""
    logger.info("执行定时任务：同步持仓数据")
    sync_holdings(triggered_by='system')


def start_scheduler():
    """启动定时任务调度器"""
    logger.info("启动定时任务调度器...")
    
    # 每周一凌晨2点更新基金列表
    schedule.every().monday.at("02:00").do(scheduled_update_fund_list)
    
    # 每个交易日晚上8点同步净值（周一至周五）
    for day in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday']:
        getattr(schedule.every(), day).at("20:00").do(scheduled_sync_nav)
    
    # 每周日凌晨3点同步持仓数据
    schedule.every().sunday.at("03:00").do(scheduled_sync_holdings)
    
    logger.info("定时任务已设置:")
    logger.info("  - 每周一 02:00 更新基金列表")
    logger.info("  - 周一至周五 20:00 同步净值数据")
    logger.info("  - 每周日 03:00 同步持仓数据")
    logger.info("按 Ctrl+C 停止服务")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("定时任务已停止")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='LOF基金数据同步工具 (DuckDB版)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python main.py init                              # 初始化数据库
  python main.py stats                             # 显示统计
  python main.py list                              # 列出所有基金
  python main.py list --enabled                    # 列出已启用的基金
  python main.py enable 161725 163406              # 启用基金同步
  python main.py disable 161725                    # 禁用基金同步
  python main.py sync-nav                          # 手动同步净值
  python main.py sync-holdings                     # 手动同步持仓
  python main.py update-list                       # 更新基金列表
  python main.py logs                              # 查看任务日志
  python main.py schedule                          # 启动定时任务
        """
    )
    parser.add_argument('action', choices=[
        'init', 'stats', 'list', 'enable', 'disable',
        'sync-nav', 'sync-holdings', 'update-list',
        'logs', 'schedule'
    ], help='执行的操作')
    parser.add_argument('--codes', nargs='+', help='基金代码列表')
    parser.add_argument('--keyword', type=str, help='查询关键词')
    parser.add_argument('--enabled', action='store_true', help='只显示已启用的基金')
    parser.add_argument('--limit', type=int, default=20, help='日志数量限制')
    
    args = parser.parse_args()
    
    if args.action == 'init':
        init_database()
    
    elif args.action == 'stats':
        show_stats()
    
    elif args.action == 'list':
        list_funds(args.keyword, args.enabled)
    
    elif args.action == 'enable':
        if not args.codes:
            print("请提供基金代码，例如: python main.py enable 161725 163406")
            return
        enable_fund(args.codes)
    
    elif args.action == 'disable':
        if not args.codes:
            print("请提供基金代码，例如: python main.py disable 161725")
            return
        disable_fund(args.codes)
    
    elif args.action == 'sync-nav':
        sync_nav(triggered_by='manual')
    
    elif args.action == 'sync-holdings':
        sync_holdings(triggered_by='manual')
    
    elif args.action == 'update-list':
        update_fund_list(triggered_by='manual')
    
    elif args.action == 'logs':
        show_logs(args.limit)
    
    elif args.action == 'schedule':
        start_scheduler()


if __name__ == "__main__":
    main()
