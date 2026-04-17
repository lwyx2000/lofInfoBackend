"""
测试脚本 - 验证LOF基金数据获取功能
"""
import sys
from data_fetcher import LOFDataFetcher


def test_lof_list():
    """测试获取LOF基金列表"""
    print("\n" + "="*60)
    print("测试1: 获取LOF基金列表")
    print("="*60)

    fetcher = LOFDataFetcher()
    lof_df = fetcher.get_lof_list()

    if lof_df.empty:
        print("❌ 未能获取到LOF基金列表")
        return False

    print(f"✅ 成功获取 {len(lof_df)} 只LOF基金")
    print("\n前5只LOF基金:")
    print(lof_df.head())

    return True


def test_single_fund_nav(fund_code="161725"):
    """测试获取单只基金净值"""
    print("\n" + "="*60)
    print(f"测试2: 获取基金 {fund_code} 的净值数据")
    print("="*60)

    fetcher = LOFDataFetcher()
    nav_df = fetcher.get_daily_nav(fund_code)

    if nav_df.empty:
        print(f"❌ 未能获取基金 {fund_code} 的净值数据")
        return False

    print(f"✅ 成功获取基金 {fund_code} 的净值数据，共 {len(nav_df)} 条记录")
    print("\n最近5天净值:")
    print(nav_df.tail())

    return True


def test_single_fund_trading(fund_code="161725"):
    """测试获取单只基金交易数据"""
    print("\n" + "="*60)
    print(f"测试3: 获取基金 {fund_code} 的交易数据")
    print("="*60)

    fetcher = LOFDataFetcher()
    trading_df = fetcher.get_daily_trading(fund_code)

    if trading_df.empty:
        print(f"❌ 未能获取基金 {fund_code} 的交易数据")
        return False

    print(f"✅ 成功获取基金 {fund_code} 的交易数据，共 {len(trading_df)} 条记录")
    print("\n最近5天交易数据:")
    print(trading_df.tail())

    return True


def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("LOF基金数据获取功能测试")
    print("="*60)

    results = []

    # 测试1: 获取LOF列表
    try:
        result = test_lof_list()
        results.append(("LOF基金列表", result))
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        results.append(("LOF基金列表", False))

    # 测试2: 获取净值数据
    try:
        result = test_single_fund_nav()
        results.append(("基金净值数据", result))
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        results.append(("基金净值数据", False))

    # 测试3: 获取交易数据
    try:
        result = test_single_fund_trading()
        results.append(("基金交易数据", result))
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        results.append(("基金交易数据", False))

    # 输出测试结果
    print("\n" + "="*60)
    print("测试结果汇总")
    print("="*60)

    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name:20} {status}")

    success_count = sum(1 for _, r in results if r)
    total_count = len(results)

    print("="*60)
    print(f"总计: {success_count}/{total_count} 测试通过")
    print("="*60 + "\n")

    return success_count == total_count


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
