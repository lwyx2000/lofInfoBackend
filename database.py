"""
DuckDB数据库管理模块
使用DuckDB存储LOF基金数据
支持连接池模式
"""
import duckdb
import pandas as pd
from datetime import datetime
from config import DB_PATH
from db_pool import get_db_pool, get_connection, release_connection


class DatabaseManager:
    """DuckDB数据库管理器
    
    支持两种模式：
    1. 连接池模式（推荐）：use_pool=True，从连接池获取连接
    2. 独立连接模式：use_pool=False，创建独立连接（向后兼容）
    """

    def __init__(self, db_path=None, use_pool=True):
        self.db_path = db_path or DB_PATH
        self.conn = None
        self.use_pool = use_pool
        
        if use_pool:
            # 从连接池获取连接
            self.conn = get_connection()
        else:
            # 创建独立连接（向后兼容）
            self._init_database()

    def _init_database(self):
        """初始化数据库连接（独立模式）"""
        self.conn = duckdb.connect(self.db_path)
        self.conn.execute("PRAGMA threads=4")
        print(f"DuckDB数据库连接成功: {self.db_path}")

    def create_tables(self):
        """创建所有表"""
        
        # LOF基金基本信息表
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS lof_funds (
                fund_code VARCHAR PRIMARY KEY,
                fund_name VARCHAR NOT NULL,
                fund_type VARCHAR,
                is_enabled BOOLEAN DEFAULT false,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 任务执行日志表
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS task_logs (
                id UBIGINT,
                task_name VARCHAR NOT NULL,
                task_type VARCHAR NOT NULL,
                status VARCHAR NOT NULL,
                message VARCHAR,
                records_processed INTEGER DEFAULT 0,
                started_at TIMESTAMP,
                completed_at TIMESTAMP,
                duration_seconds DOUBLE,
                triggered_by VARCHAR DEFAULT 'system',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 基金净值记录表
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS nav_records (
                id UBIGINT,
                fund_code VARCHAR NOT NULL,
                nav_date DATE NOT NULL,
                unit_nav DOUBLE,
                accumulated_nav DOUBLE,
                daily_growth_rate DOUBLE,
                purchase_status VARCHAR,
                redemption_status VARCHAR,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 基金交易记录表
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS trading_records (
                id UBIGINT,
                fund_code VARCHAR NOT NULL,
                trade_date DATE NOT NULL,
                open_price DOUBLE,
                close_price DOUBLE,
                high_price DOUBLE,
                low_price DOUBLE,
                volume DOUBLE,
                amount DOUBLE,
                turnover_rate DOUBLE,
                amplitude DOUBLE,
                change_percent DOUBLE,
                change_amount DOUBLE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 基金持仓表
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS fund_holdings (
                id UBIGINT,
                fund_code VARCHAR NOT NULL,
                report_date DATE NOT NULL,
                holding_type VARCHAR NOT NULL,
                security_code VARCHAR,
                security_name VARCHAR,
                holding_shares DOUBLE,
                holding_market_value DOUBLE,
                nav_ratio DOUBLE,
                industry VARCHAR,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        print("数据库表创建成功")

    def init_fund_list(self):
        """初始化基金列表，如果表中没有数据则从数据源获取"""
        count = self.conn.execute("SELECT COUNT(*) FROM lof_funds").fetchone()[0]
        
        if count == 0:
            print("基金列表为空，正在从数据源获取...")
            from data_fetcher import LOFDataFetcher
            fetcher = LOFDataFetcher()
            lof_df = fetcher.get_lof_list()
            
            if not lof_df.empty:
                inserted = 0
                for _, row in lof_df.iterrows():
                    try:
                        fund_code = str(row.get('基金代码', ''))
                        fund_name = str(row.get('基金简称', row.get('基金名称', '')))
                        fund_type = str(row.get('类型', 'LOF'))
                        
                        if fund_code and fund_name:
                            self.conn.execute("""
                                INSERT INTO lof_funds (fund_code, fund_name, fund_type, is_enabled)
                                VALUES (?, ?, ?, false)
                            """, [fund_code, fund_name, fund_type])
                            inserted += 1
                    except Exception:
                        continue
                
                print(f"成功导入 {inserted} 只基金")
                return inserted
        else:
            print(f"基金列表已存在 {count} 条记录，跳过初始化")
        
        return 0

    def update_fund_list(self):
        """更新基金列表（不删除已有数据，只添加新基金）"""
        from data_fetcher import LOFDataFetcher
        fetcher = LOFDataFetcher()
        funds_df = fetcher.get_lof_list()
        
        if funds_df.empty:
            return 0
        
        # 获取已有的基金代码
        existing_codes = set()
        result = self.conn.execute("SELECT fund_code FROM lof_funds").fetchall()
        for row in result:
            existing_codes.add(row[0])
        
        # 添加新基金
        inserted = 0
        for _, row in funds_df.iterrows():
            try:
                fund_code = str(row.get('基金代码', ''))
                fund_name = str(row.get('基金简称', row.get('基金名称', '')))
                fund_type = str(row.get('类型', '场内基金'))
                
                if fund_code and fund_name and fund_code not in existing_codes:
                    self.conn.execute("""
                        INSERT INTO lof_funds (fund_code, fund_name, fund_type, is_enabled)
                        VALUES (?, ?, ?, false)
                    """, [fund_code, fund_name, fund_type])
                    existing_codes.add(fund_code)
                    inserted += 1
            except Exception:
                continue
        
        return inserted

    def get_enabled_funds(self):
        """获取用户指定需要同步的基金"""
        result = self.conn.execute("""
            SELECT fund_code, fund_name, fund_type 
            FROM lof_funds 
            WHERE is_enabled = true
        """).fetchdf()
        return result

    def get_all_funds(self):
        """获取所有基金"""
        result = self.conn.execute("""
            SELECT fund_code, fund_name, fund_type, is_enabled
            FROM lof_funds
            ORDER BY is_enabled DESC, fund_code
        """).fetchdf()
        return result

    def enable_fund(self, fund_code):
        """启用基金同步"""
        self.conn.execute("""
            UPDATE lof_funds 
            SET is_enabled = true, updated_at = CURRENT_TIMESTAMP
            WHERE fund_code = ?
        """, [fund_code])

    def disable_fund(self, fund_code):
        """禁用基金同步"""
        self.conn.execute("""
            UPDATE lof_funds 
            SET is_enabled = false, updated_at = CURRENT_TIMESTAMP
            WHERE fund_code = ?
        """, [fund_code])

    def log_task_start(self, task_name, task_type, triggered_by='system'):
        """记录任务开始"""
        # Get max id first and increment
        max_id_result = self.conn.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM task_logs").fetchone()
        new_id = max_id_result[0] if max_id_result else 1
        
        self.conn.execute("""
            INSERT INTO task_logs (id, task_name, task_type, status, started_at, triggered_by)
            VALUES (?, ?, ?, 'running', CURRENT_TIMESTAMP, ?)
        """, [new_id, task_name, task_type, triggered_by])
        return new_id

    def log_task_complete(self, log_id, status, message='', records_processed=0):
        """记录任务完成"""
        self.conn.execute("""
            UPDATE task_logs 
            SET status = ?,
                message = ?,
                records_processed = ?,
                completed_at = CURRENT_TIMESTAMP,
                duration_seconds = datediff('second', started_at, CURRENT_TIMESTAMP)
            WHERE id = ?
        """, [status, message, records_processed, log_id])

    def get_task_logs(self, limit=50):
        """获取任务日志"""
        result = self.conn.execute("""
            SELECT id, task_name, task_type, status, message, 
                   records_processed, started_at, completed_at, 
                   duration_seconds, triggered_by
            FROM task_logs
            ORDER BY started_at DESC
            LIMIT ?
        """, [limit]).fetchdf()
        return result

    def batch_insert_nav_records(self, records):
        """批量插入净值记录"""
        if not records:
            return 0
        
        try:
            df = pd.DataFrame(records)
            
            for col in ['fund_code', 'nav_date', 'unit_nav', 'accumulated_nav', 
                       'daily_growth_rate', 'purchase_status', 'redemption_status']:
                if col not in df.columns:
                    df[col] = None
            
            # 过滤已存在的记录
            existing = self.conn.execute("""
                SELECT fund_code, nav_date FROM nav_records
            """).fetchdf()
            
            if not existing.empty:
                df['key'] = df['fund_code'] + '_' + df['nav_date'].astype(str)
                existing['key'] = existing['fund_code'] + '_' + existing['nav_date'].astype(str)
                df = df[~df['key'].isin(existing['key'])]
                df = df.drop(columns=['key'])
            
            if df.empty:
                return 0
            
            self.conn.execute("""
                INSERT INTO nav_records 
                (fund_code, nav_date, unit_nav, accumulated_nav, daily_growth_rate,
                 purchase_status, redemption_status)
                SELECT fund_code, nav_date, unit_nav, accumulated_nav, daily_growth_rate,
                       purchase_status, redemption_status
                FROM df
            """)
            return len(df)
        except Exception as e:
            print(f"批量插入净值记录失败: {e}")
            return 0

    def insert_holding_record(self, holding_data):
        """插入持仓记录"""
        try:
            self.conn.execute("""
                INSERT INTO fund_holdings 
                (fund_code, report_date, holding_type, security_code, security_name,
                 holding_shares, holding_market_value, nav_ratio, industry)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                holding_data.get('fund_code'),
                holding_data.get('report_date'),
                holding_data.get('holding_type'),
                holding_data.get('security_code'),
                holding_data.get('security_name'),
                holding_data.get('holding_shares'),
                holding_data.get('holding_market_value'),
                holding_data.get('nav_ratio'),
                holding_data.get('industry')
            ])
            return True
        except Exception as e:
            return False

    def query_nav(self, fund_code, days=30):
        """查询基金净值"""
        result = self.conn.execute("""
            SELECT nav_date, unit_nav, accumulated_nav, daily_growth_rate,
                   purchase_status, redemption_status
            FROM nav_records
            WHERE fund_code = ?
            ORDER BY nav_date DESC
            LIMIT ?
        """, [fund_code, days]).fetchdf()
        return result

    def query_holdings(self, fund_code, report_date=None, limit=20):
        """查询基金持仓"""
        if report_date:
            result = self.conn.execute("""
                SELECT holding_type, security_code, security_name, 
                       holding_shares, holding_market_value, nav_ratio, industry
                FROM fund_holdings
                WHERE fund_code = ? AND report_date = ?
                ORDER BY nav_ratio DESC NULLS LAST
                LIMIT ?
            """, [fund_code, report_date, limit]).fetchdf()
        else:
            latest = self.conn.execute("""
                SELECT MAX(report_date) as max_date
                FROM fund_holdings
                WHERE fund_code = ?
            """, [fund_code]).fetchone()
            
            if latest and latest[0]:
                result = self.conn.execute("""
                    SELECT holding_type, security_code, security_name, 
                           holding_shares, holding_market_value, nav_ratio, industry
                    FROM fund_holdings
                    WHERE fund_code = ? AND report_date = ?
                    ORDER BY nav_ratio DESC NULLS LAST
                    LIMIT ?
                """, [fund_code, latest[0], limit]).fetchdf()
            else:
                result = pd.DataFrame()
        return result

    def get_stats(self):
        """获取数据统计"""
        fund_count = self.conn.execute("SELECT COUNT(*) FROM lof_funds").fetchone()[0]
        enabled_count = self.conn.execute("SELECT COUNT(*) FROM lof_funds WHERE is_enabled = true").fetchone()[0]
        nav_count = self.conn.execute("SELECT COUNT(*) FROM nav_records").fetchone()[0]
        trading_count = self.conn.execute("SELECT COUNT(*) FROM trading_records").fetchone()[0]
        holding_count = self.conn.execute("SELECT COUNT(*) FROM fund_holdings").fetchone()[0]
        
        return {
            'total_funds': fund_count,
            'enabled_funds': enabled_count,
            'nav_records': nav_count,
            'trading_records': trading_count,
            'holding_records': holding_count
        }

    def close(self):
        """关闭数据库连接"""
        if self.conn:
            if self.use_pool:
                # 释放连接回连接池
                release_connection(self.conn)
            else:
                # 直接关闭独立连接
                self.conn.close()
            self.conn = None

    def __del__(self):
        """析构函数"""
        self.close()
