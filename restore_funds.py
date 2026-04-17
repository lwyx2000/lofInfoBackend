"""
恢复基金列表 - 从备份或重新获取
"""
import duckdb
from config import DB_PATH

def restore_from_backup():
    """如果有备份，从备份恢复"""
    import os
    backup_file = 'lof_funds.db.backup'
    
    if os.path.exists(backup_file):
        print(f"从备份 {backup_file} 恢复...")
        if os.path.exists(DB_PATH):
            os.remove(DB_PATH)
        os.rename(backup_file, DB_PATH)
        print("恢复成功")
        return True
    else:
        print("未找到备份文件")
        return False

if __name__ == "__main__":
    if not restore_from_backup():
        print("\n没有备份可用，需要重新初始化数据库")
        print("请运行: python main.py init")
