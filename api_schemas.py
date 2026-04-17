"""
API数据模型定义
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime


class FundInfo(BaseModel):
    """基金基本信息"""
    fund_code: str = Field(..., description="基金代码")
    fund_name: str = Field(..., description="基金名称")
    fund_type: Optional[str] = Field(None, description="基金类型")
    status: Optional[str] = Field(None, description="状态")


class NavRecord(BaseModel):
    """净值记录"""
    nav_date: date = Field(..., description="净值日期")
    unit_nav: Optional[float] = Field(None, description="单位净值")
    accumulated_nav: Optional[float] = Field(None, description="累计净值")
    daily_growth_rate: Optional[float] = Field(None, description="日增长率(%)")
    purchase_status: Optional[str] = Field(None, description="申购状态")
    redemption_status: Optional[str] = Field(None, description="赎回状态")


class TradingRecord(BaseModel):
    """交易记录"""
    trade_date: date = Field(..., description="交易日期")
    open_price: Optional[float] = Field(None, description="开盘价")
    close_price: Optional[float] = Field(None, description="收盘价")
    high_price: Optional[float] = Field(None, description="最高价")
    low_price: Optional[float] = Field(None, description="最低价")
    volume: Optional[float] = Field(None, description="成交量")
    amount: Optional[float] = Field(None, description="成交额")
    change_percent: Optional[float] = Field(None, description="涨跌幅(%)")
    change_amount: Optional[float] = Field(None, description="涨跌额")
    amplitude: Optional[float] = Field(None, description="振幅(%)")
    turnover_rate: Optional[float] = Field(None, description="换手率(%)")


class HoldingRecord(BaseModel):
    """持仓记录"""
    holding_type: str = Field(..., description="持仓类型(stock/bond)")
    security_code: Optional[str] = Field(None, description="证券代码")
    security_name: Optional[str] = Field(None, description="证券名称")
    holding_shares: Optional[float] = Field(None, description="持仓数量")
    holding_market_value: Optional[float] = Field(None, description="持仓市值")
    nav_ratio: Optional[float] = Field(None, description="占净值比例(%)")
    industry: Optional[str] = Field(None, description="所属行业")


class FundDetail(BaseModel):
    """基金详细信息（包含最新净值和交易数据）"""
    fund_code: str = Field(..., description="基金代码")
    fund_name: str = Field(..., description="基金名称")
    fund_type: Optional[str] = Field(None, description="基金类型")
    latest_nav: Optional[NavRecord] = Field(None, description="最新净值")
    latest_trading: Optional[TradingRecord] = Field(None, description="最新交易数据")


class StatsInfo(BaseModel):
    """数据统计信息"""
    fund_count: int = Field(..., description="基金总数")
    nav_record_count: int = Field(..., description="净值记录总数")
    trading_record_count: int = Field(..., description="交易记录总数")


# 请求参数模型
class FundQueryParams(BaseModel):
    """基金查询参数"""
    keyword: Optional[str] = Field(None, description="搜索关键词（基金代码或名称）")
    limit: int = Field(10, ge=1, le=1000, description="返回数量限制")


class NavQueryParams(BaseModel):
    """净值查询参数"""
    days: int = Field(30, ge=1, le=3650, description="查询天数")


class HoldingsQueryParams(BaseModel):
    """持仓查询参数"""
    report_date: Optional[date] = Field(None, description="报告日期")
    limit: int = Field(20, ge=1, le=100, description="返回数量限制")


# 响应模型
class ApiResponse(BaseModel):
    """通用API响应"""
    code: int = Field(200, description="状态码")
    message: str = Field("success", description="响应消息")
    data: Optional[dict] = Field(None, description="响应数据")


class FundListResponse(BaseModel):
    """基金列表响应"""
    code: int = Field(200, description="状态码")
    message: str = Field("success", description="响应消息")
    data: List[FundInfo] = Field([], description="基金列表")
    total: int = Field(0, description="总数")


class NavListResponse(BaseModel):
    """净值列表响应"""
    code: int = Field(200, description="状态码")
    message: str = Field("success", description="响应消息")
    data: List[NavRecord] = Field([], description="净值记录列表")
    fund_code: str = Field(..., description="基金代码")
    total: int = Field(0, description="总数")


class TradingListResponse(BaseModel):
    """交易列表响应"""
    code: int = Field(200, description="状态码")
    message: str = Field("success", description="响应消息")
    data: List[TradingRecord] = Field([], description="交易记录列表")
    fund_code: str = Field(..., description="基金代码")
    total: int = Field(0, description="总数")


class HoldingsListResponse(BaseModel):
    """持仓列表响应"""
    code: int = Field(200, description="状态码")
    message: str = Field("success", description="响应消息")
    data: List[HoldingRecord] = Field([], description="持仓记录列表")
    fund_code: str = Field(..., description="基金代码")
    report_date: Optional[date] = Field(None, description="报告日期")
    total: int = Field(0, description="总数")


class FundDetailResponse(BaseModel):
    """基金详情响应"""
    code: int = Field(200, description="状态码")
    message: str = Field("success", description="响应消息")
    data: Optional[FundDetail] = Field(None, description="基金详情")


class StatsResponse(BaseModel):
    """统计信息响应"""
    code: int = Field(200, description="状态码")
    message: str = Field("success", description="响应消息")
    data: StatsInfo = Field(..., description="统计信息")
