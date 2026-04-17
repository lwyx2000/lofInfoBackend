"""
DuckDB 轻量级连接池模块
针对嵌入式数据库优化，节约内存资源

特点：
- 懒加载：不预创建连接，按需创建
- 空闲超时：长时间不用的连接自动关闭
- 线程安全：支持并发访问
- 最大连接数限制：防止资源耗尽
"""
import duckdb
import threading
import time
from typing import Optional, Dict
from collections import deque
import logging
from config import DB_PATH

logger = logging.getLogger(__name__)


class ConnectionWrapper:
    """连接包装器，记录最后使用时间"""
    
    def __init__(self, conn: duckdb.DuckDBPyConnection):
        self.conn = conn
        self.last_used_time = time.time()
    
    def mark_used(self):
        """标记为已使用，更新使用时间"""
        self.last_used_time = time.time()
    
    @property
    def idle_seconds(self) -> float:
        """获取空闲秒数"""
        return time.time() - self.last_used_time


class DatabasePool:
    """DuckDB 轻量级连接池
    
    设计理念：
    - DuckDB 是嵌入式数据库，连接开销小
    - 不预创建连接，按需创建
    - 空闲连接自动清理，节约内存
    - 适合低频访问场景
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls, *args, **kwargs):
        """单例模式"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(
        self, 
        db_path: str = None, 
        max_connections: int = 3,
        idle_timeout: int = 300
    ):
        """初始化连接池
        
        Args:
            db_path: 数据库文件路径
            max_connections: 最大连接数（默认3，DuckDB不需要太多连接）
            idle_timeout: 空闲超时时间（秒），默认5分钟
        """
        # 防止重复初始化
        if hasattr(self, '_initialized') and self._initialized:
            return
            
        self.db_path = db_path or DB_PATH
        self.max_connections = max_connections
        self.idle_timeout = idle_timeout
        
        # 使用 deque 存储空闲连接
        self.idle_connections: deque = deque()
        self.active_count = 0
        self.pool_lock = threading.Lock()
        
        # 启动后台清理线程
        self._cleanup_thread = threading.Thread(
            target=self._cleanup_idle_connections, 
            daemon=True
        )
        self._cleanup_thread.start()
        
        self._initialized = True
        logger.info(
            f"轻量级连接池初始化完成 (max={max_connections}, "
            f"idle_timeout={idle_timeout}s), 数据库: {self.db_path}"
        )
    
    def _create_connection(self) -> ConnectionWrapper:
        """创建新的数据库连接
        
        Returns:
            连接包装器
        """
        conn = duckdb.connect(self.db_path)
        conn.execute("PRAGMA threads=2")  # DuckDB 默认线程数
        conn.execute("PRAGMA enable_progress_bar=false")
        return ConnectionWrapper(conn)
    
    def get_connection(self, timeout: float = 5.0) -> duckdb.DuckDBPyConnection:
        """从连接池获取连接
        
        策略：
        1. 优先复用空闲连接
        2. 如果没有空闲连接且未达上限，创建新连接
        3. 如果已达上限，等待可用连接
        
        Args:
            timeout: 等待超时时间（秒）
            
        Returns:
            DuckDB 连接对象
            
        Raises:
            Exception: 连接池耗尽且超时
        """
        deadline = time.time() + timeout
        
        while True:
            with self.pool_lock:
                # 1. 尝试复用空闲连接
                while self.idle_connections:
                    wrapper = self.idle_connections.popleft()
                    try:
                        # 健康检查
                        wrapper.conn.execute("SELECT 1")
                        wrapper.mark_used()
                        self.active_count += 1
                        logger.debug(
                            f"复用空闲连接 (活跃: {self.active_count}, "
                            f"空闲: {len(self.idle_connections)})"
                        )
                        return wrapper.conn
                    except Exception:
                        # 连接已失效，丢弃
                        logger.warning("检测到失效连接，将被丢弃")
                        try:
                            wrapper.conn.close()
                        except:
                            pass
                
                # 2. 如果未达上限，创建新连接
                if self.active_count < self.max_connections:
                    wrapper = self._create_connection()
                    wrapper.mark_used()
                    self.active_count += 1
                    logger.debug(
                        f"创建新连接 (活跃: {self.active_count}/{self.max_connections})"
                    )
                    return wrapper.conn
                
                # 3. 已达上限，等待
                logger.debug(
                    f"连接池已满 ({self.active_count}/{self.max_connections})，等待..."
                )
            
            # 在锁外等待，避免死锁
            if time.time() >= deadline:
                raise Exception(
                    f"数据库连接池已满（{self.max_connections}个连接都在使用中），"
                    f"等待{timeout}秒后超时"
                )
            time.sleep(0.1)
    
    def release_connection(self, conn: duckdb.DuckDBPyConnection):
        """释放连接回连接池
        
        Args:
            conn: 要释放的 DuckDB 连接对象
        """
        if conn is None:
            return
        
        with self.pool_lock:
            try:
                # 健康检查
                conn.execute("SELECT 1")
                
                # 放回空闲队列
                wrapper = ConnectionWrapper(conn)
                self.idle_connections.append(wrapper)
                self.active_count -= 1
                
                logger.debug(
                    f"连接已释放 (活跃: {self.active_count}, "
                    f"空闲: {len(self.idle_connections)})"
                )
            except Exception:
                # 连接已失效，直接关闭
                logger.warning("释放的连接已失效，将被丢弃")
                try:
                    conn.close()
                except:
                    pass
                self.active_count -= 1
    
    def _cleanup_idle_connections(self):
        """后台线程：定期清理超时的空闲连接"""
        while True:
            try:
                time.sleep(60)  # 每分钟检查一次
                
                with self.pool_lock:
                    now = time.time()
                    removed = 0
                    
                    # 移除超时的空闲连接
                    new_queue = deque()
                    while self.idle_connections:
                        wrapper = self.idle_connections.popleft()
                        if wrapper.idle_seconds > self.idle_timeout:
                            try:
                                wrapper.conn.close()
                                removed += 1
                                logger.debug(f"清理超时空闲连接")
                            except:
                                pass
                        else:
                            new_queue.append(wrapper)
                    
                    self.idle_connections = new_queue
                    
                    if removed > 0:
                        logger.info(
                            f"清理了 {removed} 个超时连接 "
                            f"(剩余空闲: {len(self.idle_connections)})"
                        )
            except Exception as e:
                logger.error(f"清理线程异常: {e}")
    
    def close_all(self):
        """关闭所有连接"""
        logger.info("正在关闭连接池...")
        
        with self.pool_lock:
            closed_count = 0
            while self.idle_connections:
                wrapper = self.idle_connections.popleft()
                try:
                    wrapper.conn.close()
                    closed_count += 1
                except:
                    pass
            
            logger.info(f"连接池已关闭，共关闭 {closed_count} 个空闲连接")
    
    def get_pool_status(self) -> dict:
        """获取连接池状态
        
        Returns:
            包含连接池状态的字典
        """
        with self.pool_lock:
            return {
                "max_connections": self.max_connections,
                "active_connections": self.active_count,
                "idle_connections": len(self.idle_connections),
                "idle_timeout_seconds": self.idle_timeout,
                "database_path": self.db_path
            }
    
    def __del__(self):
        """析构函数"""
        try:
            self.close_all()
        except:
            pass


# ==================== 全局函数 ====================

_db_pool: Optional[DatabasePool] = None


def init_db_pool(
    db_path: str = None, 
    max_connections: int = 3,
    idle_timeout: int = 300
) -> DatabasePool:
    """初始化全局数据库连接池
    
    Args:
        db_path: 数据库文件路径
        max_connections: 最大连接数（默认3）
        idle_timeout: 空闲超时秒数（默认300秒=5分钟）
        
    Returns:
        连接池实例
    """
    global _db_pool
    if _db_pool is None:
        _db_pool = DatabasePool(
            db_path=db_path, 
            max_connections=max_connections,
            idle_timeout=idle_timeout
        )
    return _db_pool


def get_db_pool() -> DatabasePool:
    """获取全局数据库连接池实例"""
    if _db_pool is None:
        raise Exception("数据库连接池未初始化，请先调用 init_db_pool()")
    return _db_pool


def get_connection(timeout: float = 5.0) -> duckdb.DuckDBPyConnection:
    """便捷函数：从全局连接池获取连接"""
    pool = get_db_pool()
    return pool.get_connection(timeout=timeout)


def release_connection(conn: duckdb.DuckDBPyConnection):
    """便捷函数：释放连接到全局连接池"""
    if _db_pool is not None:
        _db_pool.release_connection(conn)


def shutdown_db_pool():
    """关闭全局数据库连接池"""
    global _db_pool
    if _db_pool is not None:
        _db_pool.close_all()
        _db_pool = None
