"""
LOF基金数据API服务
基于FastAPI构建的RESTful API
支持按需同步、任务管理和日志查询
使用连接池优化数据库性能
"""
from fastapi import FastAPI, Query, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List
import pandas as pd
from datetime import date
import logging

from database import DatabaseManager
from data_processor import DataProcessor
from db_pool import init_db_pool, shutdown_db_pool

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="LOF基金数据API",
    description="提供LOF基金的净值、持仓等数据的RESTful API接口，支持按需同步和任务管理（使用连接池优化）",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== 生命周期事件 ====================

@app.on_event("startup")
async def startup_event():
    """应用启动时初始化连接池并采集LOF基金列表入库
    
    配置说明：
    - max_connections=3: DuckDB是嵌入式数据库，不需要太多并发连接
    - idle_timeout=120: 空闲2分钟后自动关闭，节约内存
    """
    pool = init_db_pool(
        max_connections=3,      # 最大3个连接（足够应付一般并发）
        idle_timeout=120        # 空闲2分钟自动关闭
    )
    status = pool.get_pool_status()
    logger.info(f"数据库连接池已启动: {status}")

    # 启动时初始化数据库表并采集LOF基金列表入库
    try:
        db = DatabaseManager()
        db.create_tables()
        logger.info("数据库表初始化完成")
        count = db.init_fund_list()
        if count > 0:
            logger.info(f"启动时成功导入 {count} 只LOF基金")
        else:
            logger.info("LOF基金列表已存在，跳过初始化")
    except Exception as e:
        logger.error(f"启动时初始化失败: {e}")
    finally:
        db.close()


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时清理连接池"""
    shutdown_db_pool()
    logger.info("数据库连接池已关闭")


# ==================== 数据转换函数 ====================

def convert_nav_record(row) -> dict:
    """转换净值记录为字典"""
    return {
        "nav_date": str(row['nav_date']),
        "unit_nav": float(row['unit_nav']) if row['unit_nav'] is not None else None,
        "accumulated_nav": float(row['accumulated_nav']) if row['accumulated_nav'] is not None else None,
        "daily_growth_rate": float(row['daily_growth_rate']) if row['daily_growth_rate'] is not None else None,
        "purchase_status": str(row['purchase_status']) if row.get('purchase_status') else None,
        "redemption_status": str(row['redemption_status']) if row.get('redemption_status') else None
    }


def convert_holding_record(row) -> dict:
    """转换持仓记录为字典"""
    return {
        "holding_type": str(row['holding_type']),
        "security_code": str(row['security_code']) if row.get('security_code') else None,
        "security_name": str(row['security_name']) if row.get('security_name') else None,
        "holding_shares": float(row['holding_shares']) if row.get('holding_shares') is not None else None,
        "holding_market_value": float(row['holding_market_value']) if row.get('holding_market_value') is not None else None,
        "nav_ratio": float(row['nav_ratio']) if row.get('nav_ratio') is not None else None,
        "industry": str(row['industry']) if row.get('industry') else None
    }


def convert_task_log(row) -> dict:
    """转换任务日志为字典"""
    return {
        "id": int(row['id']) if row.get('id') else None,
        "task_name": str(row['task_name']),
        "task_type": str(row['task_type']),
        "status": str(row['status']),
        "message": str(row['message']) if row.get('message') else None,
        "records_processed": int(row['records_processed']) if row.get('records_processed') else 0,
        "started_at": str(row['started_at']) if row.get('started_at') else None,
        "completed_at": str(row['completed_at']) if row.get('completed_at') else None,
        "duration_seconds": float(row['duration_seconds']) if row.get('duration_seconds') else None,
        "triggered_by": str(row.get('triggered_by', 'system'))
    }


# ==================== 基础接口 ====================

@app.get("/", tags=["基础"])
async def root():
    """API根路径"""
    return {
        "message": "LOF基金数据API服务 v2.0",
        "description": "按需同步的LOF基金数据管理系统",
        "docs": "/docs",
        "endpoints": {
            "funds": "/api/v1/funds",
            "enable_funds": "POST /api/v1/funds/enable",
            "disable_funds": "POST /api/v1/funds/disable",
            "nav": "/api/v1/nav/{fund_code}",
            "holdings": "/api/v1/holdings/{fund_code}",
            "stats": "/api/v1/stats",
            "logs": "/api/v1/logs",
            "sync_nav": "POST /api/v1/sync/nav",
            "sync_holdings": "POST /api/v1/sync/holdings",
            "update_list": "POST /api/v1/sync/update-list"
        }
    }


@app.get("/health", tags=["基础"])
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


@app.get("/healthz", tags=["基础"])
async def healthz():
    """监控健康检查端点"""
    return {"status": "ok"}


@app.get("/api/v1/pool-status", tags=["基础"])
async def pool_status():
    """获取数据库连接池状态"""
    try:
        from db_pool import get_db_pool
        pool = get_db_pool()
        status = pool.get_pool_status()
        return {"code": 200, "data": status}
    except Exception as e:
        logger.error(f"查询连接池状态失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 基金管理接口 ====================

@app.get("/api/v1/funds", tags=["基金管理"])
async def get_funds(
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    enabled_only: bool = Query(False, description="只显示已启用的基金"),
    limit: int = Query(50, ge=1, le=1000, description="返回数量限制")
):
    """
    获取基金列表
    
    - **keyword**: 可选，搜索关键词
    - **enabled_only**: 是否只显示已启用的基金
    - **limit**: 返回数量限制
    """
    db = DatabaseManager()
    try:
        if enabled_only:
            funds_df = db.get_enabled_funds()
            funds_df['is_enabled'] = True
        else:
            funds_df = db.get_all_funds()
        
        if keyword and not funds_df.empty:
            funds_df = funds_df[
                funds_df['fund_code'].str.contains(keyword, case=False) |
                funds_df['fund_name'].str.contains(keyword, case=False)
            ]
        
        if funds_df.empty:
            return {"code": 200, "data": [], "total": 0}
        
        # 限制数量
        funds_df = funds_df.head(limit)
        
        fund_list = []
        for _, row in funds_df.iterrows():
            fund_list.append({
                "fund_code": str(row['fund_code']),
                "fund_name": str(row['fund_name']),
                "fund_type": str(row.get('fund_type', '')),
                "is_enabled": bool(row.get('is_enabled', False))
            })
        
        return {"code": 200, "data": fund_list, "total": len(fund_list)}
    except Exception as e:
        logger.error(f"查询基金列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@app.post("/api/v1/funds/enable", tags=["基金管理"])
async def enable_funds(codes: List[str] = Body(..., description="基金代码列表")):
    """
    启用基金同步
    
    - **codes**: 基金代码列表
    """
    db = DatabaseManager()
    try:
        for code in codes:
            db.enable_fund(code)
        
        return {"code": 200, "message": f"成功启用 {len(codes)} 只基金", "enabled_count": len(codes)}
    except Exception as e:
        logger.error(f"启用基金失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@app.post("/api/v1/funds/disable", tags=["基金管理"])
async def disable_funds(codes: List[str] = Body(..., description="基金代码列表")):
    """
    禁用基金同步
    
    - **codes**: 基金代码列表
    """
    db = DatabaseManager()
    try:
        for code in codes:
            db.disable_fund(code)
        
        return {"code": 200, "message": f"成功禁用 {len(codes)} 只基金", "disabled_count": len(codes)}
    except Exception as e:
        logger.error(f"禁用基金失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


# ==================== 净值数据接口 ====================

@app.get("/api/v1/nav/{fund_code}", tags=["净值数据"])
async def get_nav_data(
    fund_code: str,
    days: int = Query(30, ge=1, le=3650, description="查询天数")
):
    """
    获取基金净值数据
    
    - **fund_code**: 基金代码
    - **days**: 查询最近多少天
    """
    db = DatabaseManager()
    try:
        nav_df = db.query_nav(fund_code, days=days)
        
        if nav_df.empty:
            return {"code": 200, "data": [], "fund_code": fund_code, "total": 0}
        
        nav_list = [convert_nav_record(row) for _, row in nav_df.iterrows()]
        
        return {"code": 200, "data": nav_list, "fund_code": fund_code, "total": len(nav_list)}
    except Exception as e:
        logger.error(f"查询净值数据失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


# ==================== 持仓数据接口 ====================

@app.get("/api/v1/holdings/{fund_code}", tags=["持仓数据"])
async def get_holdings_data(
    fund_code: str,
    report_date: Optional[str] = Query(None, description="报告日期 YYYY-MM-DD"),
    limit: int = Query(20, ge=1, le=100, description="返回数量限制")
):
    """
    获取基金持仓数据
    
    - **fund_code**: 基金代码
    - **report_date**: 可选，报告日期
    - **limit**: 返回数量限制
    """
    db = DatabaseManager()
    try:
        holdings_df = db.query_holdings(fund_code, report_date=report_date, limit=limit)
        
        if holdings_df.empty:
            return {"code": 200, "data": [], "fund_code": fund_code, "total": 0}
        
        holdings_list = [convert_holding_record(row) for _, row in holdings_df.iterrows()]
        
        return {"code": 200, "data": holdings_list, "fund_code": fund_code, "total": len(holdings_list)}
    except Exception as e:
        logger.error(f"查询持仓数据失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


# ==================== 统计信息接口 ====================

@app.get("/api/v1/stats", tags=["统计信息"])
async def get_stats():
    """获取数据统计信息"""
    db = DatabaseManager()
    try:
        stats = db.get_stats()
        return {"code": 200, "data": stats}
    except Exception as e:
        logger.error(f"查询统计信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


# ==================== 任务日志接口 ====================

@app.get("/api/v1/logs", tags=["任务日志"])
async def get_task_logs(limit: int = Query(20, ge=1, le=100, description="日志数量限制")):
    """
    获取任务执行日志
    
    - **limit**: 返回最近的日志数量
    """
    db = DatabaseManager()
    try:
        logs_df = db.get_task_logs(limit)
        
        if logs_df.empty:
            return {"code": 200, "data": [], "total": 0}
        
        log_list = [convert_task_log(row) for _, row in logs_df.iterrows()]
        
        return {"code": 200, "data": log_list, "total": len(log_list)}
    except Exception as e:
        logger.error(f"查询任务日志失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


# ==================== 手动触发同步接口 ====================

@app.post("/api/v1/sync/nav", tags=["数据同步"])
async def trigger_sync_nav():
    """
    手动触发净值数据同步
    
    只同步已启用的基金
    """
    processor = DataProcessor()
    try:
        count = processor.sync_nav_for_enabled_funds(triggered_by='manual')
        return {
            "code": 200,
            "message": "净值数据同步完成",
            "records_inserted": count
        }
    except Exception as e:
        logger.error(f"净值数据同步失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        processor.db.close()


@app.post("/api/v1/sync/holdings", tags=["数据同步"])
async def trigger_sync_holdings():
    """
    手动触发持仓数据同步
    
    只同步已启用的基金
    """
    processor = DataProcessor()
    try:
        count = processor.sync_holdings_for_enabled_funds(triggered_by='manual')
        return {
            "code": 200,
            "message": "持仓数据同步完成",
            "records_inserted": count
        }
    except Exception as e:
        logger.error(f"持仓数据同步失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        processor.db.close()


@app.post("/api/v1/sync/update-list", tags=["数据同步"])
async def trigger_update_list():
    """
    手动触发基金列表更新
    
    添加新基金，不删除已有数据
    """
    processor = DataProcessor()
    try:
        count = processor.update_fund_list(triggered_by='manual')
        return {
            "code": 200,
            "message": "基金列表更新完成",
            "new_funds_added": count
        }
    except Exception as e:
        logger.error(f"基金列表更新失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        processor.db.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
