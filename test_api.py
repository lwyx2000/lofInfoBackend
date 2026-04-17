"""
API接口测试脚本
用于测试所有API接口是否正常工作
"""
import requests
import json
from datetime import datetime

# API基础URL
BASE_URL = "http://localhost:8000"


def test_health():
    """测试健康检查"""
    print("\n" + "="*60)
    print("测试1: 健康检查")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
        return response.status_code == 200
    except Exception as e:
        print(f"错误: {e}")
        return False


def test_get_funds():
    """测试获取基金列表"""
    print("\n" + "="*60)
    print("测试2: 获取基金列表")
    print("="*60)
    
    try:
        # 测试1: 获取默认列表
        response = requests.get(f"{BASE_URL}/api/v1/funds?limit=5", timeout=10)
        print(f"\n[测试2.1] 获取前5只基金")
        print(f"状态码: {response.status_code}")
        result = response.json()
        print(f"总数: {result.get('total', 0)}")
        if result.get('data'):
            print(f"示例数据:")
            for fund in result['data'][:2]:
                print(f"  - {fund['fund_code']}: {fund['fund_name']}")
        
        # 测试2: 搜索基金
        response = requests.get(f"{BASE_URL}/api/v1/funds?keyword=招商&limit=3", timeout=10)
        print(f"\n[测试2.2] 搜索'招商'基金")
        print(f"状态码: {response.status_code}")
        result = response.json()
        print(f"找到 {result.get('total', 0)} 只基金")
        if result.get('data'):
            for fund in result['data']:
                print(f"  - {fund['fund_code']}: {fund['fund_name']}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"错误: {e}")
        return False


def test_get_fund_detail():
    """测试获取基金详情"""
    print("\n" + "="*60)
    print("测试3: 获取基金详情")
    print("="*60)
    
    try:
        # 先获取一个基金代码
        response = requests.get(f"{BASE_URL}/api/v1/funds?limit=1", timeout=10)
        if response.status_code != 200:
            print("无法获取基金列表")
            return False
        
        funds = response.json().get('data', [])
        if not funds:
            print("没有可用的基金数据")
            return False
        
        fund_code = funds[0]['fund_code']
        print(f"\n测试基金: {fund_code}")
        
        response = requests.get(f"{BASE_URL}/api/v1/funds/{fund_code}", timeout=10)
        print(f"状态码: {response.status_code}")
        result = response.json()
        
        if result.get('data'):
            data = result['data']
            print(f"基金名称: {data.get('fund_name')}")
            print(f"基金类型: {data.get('fund_type')}")
            
            if data.get('latest_nav'):
                nav = data['latest_nav']
                print(f"最新净值日期: {nav.get('nav_date')}")
                print(f"单位净值: {nav.get('unit_nav')}")
                print(f"日增长率: {nav.get('daily_growth_rate')}%")
            
            if data.get('latest_trading'):
                trading = data['latest_trading']
                print(f"最新交易日期: {trading.get('trade_date')}")
                print(f"收盘价: {trading.get('close_price')}")
                print(f"涨跌幅: {trading.get('change_percent')}%")
        
        return response.status_code == 200
    except Exception as e:
        print(f"错误: {e}")
        return False


def test_get_nav_data():
    """测试获取净值数据"""
    print("\n" + "="*60)
    print("测试4: 获取净值数据")
    print("="*60)
    
    try:
        # 先获取一个基金代码
        response = requests.get(f"{BASE_URL}/api/v1/funds?limit=1", timeout=10)
        if response.status_code != 200:
            print("无法获取基金列表")
            return False
        
        funds = response.json().get('data', [])
        if not funds:
            print("没有可用的基金数据")
            return False
        
        fund_code = funds[0]['fund_code']
        print(f"\n测试基金: {fund_code}")
        
        response = requests.get(f"{BASE_URL}/api/v1/nav/{fund_code}?days=5", timeout=10)
        print(f"状态码: {response.status_code}")
        result = response.json()
        
        print(f"基金代码: {result.get('fund_code')}")
        print(f"记录数: {result.get('total', 0)}")
        
        if result.get('data'):
            print("\n最近5天净值:")
            for record in result['data'][:5]:
                print(f"  {record['nav_date']}: 净值={record['unit_nav']}, "
                      f"增长率={record['daily_growth_rate']}%")
        
        return response.status_code == 200
    except Exception as e:
        print(f"错误: {e}")
        return False


def test_get_trading_data():
    """测试获取交易数据"""
    print("\n" + "="*60)
    print("测试5: 获取交易数据")
    print("="*60)
    
    try:
        # 先获取一个基金代码
        response = requests.get(f"{BASE_URL}/api/v1/funds?limit=1", timeout=10)
        if response.status_code != 200:
            print("无法获取基金列表")
            return False
        
        funds = response.json().get('data', [])
        if not funds:
            print("没有可用的基金数据")
            return False
        
        fund_code = funds[0]['fund_code']
        print(f"\n测试基金: {fund_code}")
        
        response = requests.get(f"{BASE_URL}/api/v1/trading/{fund_code}?days=5", timeout=10)
        print(f"状态码: {response.status_code}")
        result = response.json()
        
        print(f"基金代码: {result.get('fund_code')}")
        print(f"记录数: {result.get('total', 0)}")
        
        if result.get('data'):
            print("\n最近5天交易数据:")
            for record in result['data'][:5]:
                print(f"  {record['trade_date']}: 收盘={record['close_price']}, "
                      f"涨跌={record['change_percent']}%, 成交量={record['volume']}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"错误: {e}")
        return False


def test_get_holdings():
    """测试获取持仓数据"""
    print("\n" + "="*60)
    print("测试6: 获取持仓数据")
    print("="*60)
    
    try:
        # 先获取一个基金代码
        response = requests.get(f"{BASE_URL}/api/v1/funds?limit=1", timeout=10)
        if response.status_code != 200:
            print("无法获取基金列表")
            return False
        
        funds = response.json().get('data', [])
        if not funds:
            print("没有可用的基金数据")
            return False
        
        fund_code = funds[0]['fund_code']
        print(f"\n测试基金: {fund_code}")
        
        response = requests.get(f"{BASE_URL}/api/v1/holdings/{fund_code}?limit=5", timeout=10)
        print(f"状态码: {response.status_code}")
        result = response.json()
        
        print(f"基金代码: {result.get('fund_code')}")
        print(f"报告期: {result.get('report_date')}")
        print(f"持仓数: {result.get('total', 0)}")
        
        if result.get('data'):
            print("\n前5大持仓:")
            for holding in result['data'][:5]:
                type_name = "股票" if holding['holding_type'] == 'stock' else "债券"
                print(f"  [{type_name}] {holding['security_name']}({holding['security_code']}): "
                      f"占比{holding['nav_ratio']}%")
        
        return response.status_code == 200
    except Exception as e:
        print(f"错误: {e}")
        return False


def test_get_stats():
    """测试获取统计信息"""
    print("\n" + "="*60)
    print("测试7: 获取统计信息")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/api/v1/stats", timeout=10)
        print(f"状态码: {response.status_code}")
        result = response.json()
        
        if result.get('data'):
            stats = result['data']
            print(f"基金总数: {stats.get('fund_count', 0)}")
            print(f"净值记录数: {stats.get('nav_record_count', 0)}")
            print(f"交易记录数: {stats.get('trading_record_count', 0)}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"错误: {e}")
        return False


def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("LOF基金API接口测试")
    print("="*60)
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"API地址: {BASE_URL}")
    
    tests = [
        ("健康检查", test_health),
        ("获取基金列表", test_get_funds),
        ("获取基金详情", test_get_fund_detail),
        ("获取净值数据", test_get_nav_data),
        ("获取交易数据", test_get_trading_data),
        ("获取持仓数据", test_get_holdings),
        ("获取统计信息", test_get_stats),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success))
        except Exception as e:
            print(f"\n{name} 测试异常: {e}")
            results.append((name, False))
    
    # 打印测试结果汇总
    print("\n" + "="*60)
    print("测试结果汇总")
    print("="*60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{status} - {name}")
    
    print("-" * 60)
    print(f"总计: {passed}/{total} 测试通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！API服务运行正常。")
    else:
        print(f"\n⚠️  有 {total - passed} 个测试失败，请检查API服务。")
    
    return passed == total


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
