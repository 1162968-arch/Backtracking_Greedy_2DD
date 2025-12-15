import time
import random
from tabulate import tabulate

def knapsack_greedy(values, weights, capacity):
    """
    贪心算法（按价值/重量比降序）
    注意：这不保证得到01背包的最优解！
    """
    n = len(values)
    # 计算价值密度并排序
    items = [(values[i], weights[i], values[i] / weights[i]) for i in range(n)]
    items.sort(key=lambda x: x[2], reverse=True)  # 按价值密度降序
    
    total_value = 0
    remaining_capacity = capacity
    
    for v, w, _ in items:
        if remaining_capacity >= w:
            total_value += v
            remaining_capacity -= w
            
    return total_value


def knapsack_dp_2d(values, weights, capacity):
    """
    二维DP解法
    返回最大价值
    """
    n = len(values)
    
    # 创建二维DP表
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    
    # 填充DP表
    for i in range(1, n + 1):
        for c in range(capacity + 1):
            if weights[i-1] <= c:
                dp[i][c] = max(dp[i-1][c], dp[i-1][c - weights[i-1]] + values[i-1])
            else:
                dp[i][c] = dp[i-1][c]
    
    return dp[n][capacity]


def knapsack_backtrack(values, weights, capacity):
    """
    暴力回溯法，递归探索所有可能
    """
    n = len(values)
    best_value = 0
    
    def backtrack(index, current_weight, current_value):
        nonlocal best_value
        
        if index == n:
            if current_value > best_value:
                best_value = current_value
            return
        
        # 不选当前物品
        backtrack(index + 1, current_weight, current_value)
        
        # 选当前物品（如果容量允许）
        if current_weight + weights[index] <= capacity:
            backtrack(index + 1, 
                     current_weight + weights[index], 
                     current_value + values[index])
    
    backtrack(0, 0, 0)
    return best_value


def generate_random_testcase(n=5, max_value=100, max_weight=50, max_capacity_multiplier=2):
    """
    生成随机测试用例
    
    Args:
        n: 物品数量
        max_value: 最大价值
        max_weight: 最大重量
        max_capacity_multiplier: 容量倍数（容量 = 平均重量 * 倍数）
        
    Returns:
        tuple: (values, weights, capacity)
    """
    values = [random.randint(1, max_value) for _ in range(n)]
    weights = [random.randint(1, max_weight) for _ in range(n)]
    
    # 计算总重量
    total_weight = sum(weights)
    avg_weight = total_weight / n
    
    # 设置容量为平均重量的倍数
    capacity = int(avg_weight * random.uniform(1.5, max_capacity_multiplier))
    
    return values, weights, capacity


def run_test_with_timing(values, weights, capacity, skip_backtrack=False):
    """
    运行所有算法并测量时间
    
    Args:
        values: 物品价值列表
        weights: 物品重量列表
        capacity: 背包容量
        skip_backtrack: 是否跳过回溯法（对于物品数量多的情况）
        
    Returns:
        dict: 包含算法名称、结果和运行时间
    """
    results = {}
    
    # 贪心算法
    start_time = time.perf_counter()
    greedy_result = knapsack_greedy(values, weights, capacity)
    greedy_time = time.perf_counter() - start_time
    
    # 二维DP
    start_time = time.perf_counter()
    dp2d_result = knapsack_dp_2d(values, weights, capacity)
    dp2d_time = time.perf_counter() - start_time
    
    # 回溯法（如果物品数量多，可以选择跳过）
    if skip_backtrack:
        backtrack_result = "跳过"
        backtrack_time = "N/A"
        backtrack_optimal = False
    else:
        start_time = time.perf_counter()
        backtrack_result = knapsack_backtrack(values, weights, capacity)
        backtrack_time = time.perf_counter() - start_time
        backtrack_optimal = True
    
    return {
        'values': values,
        'weights': weights,
        'capacity': capacity,
        'algorithms': [
            {
                'name': '贪心算法',
                'result': greedy_result,
                'time': greedy_time,
                'optimal': greedy_result == dp2d_result
            },
            {
                'name': '二维DP',
                'result': dp2d_result,
                'time': dp2d_time,
                'optimal': True
            },
            {
                'name': '回溯法',
                'result': backtrack_result,
                'time': backtrack_time,
                'optimal': backtrack_optimal
            }
        ]
    }


def format_time(seconds):
    """格式化时间，避免科学计数法，强制以小数形式输出"""
    if seconds == "N/A":
        return "N/A"
    
    # 强制转换为十进制小数字符串，不使用科学计数法
    if seconds == 0:
        return "0.000000"
    elif seconds < 0.000000001:  # 小于1纳秒
        return f"{seconds:.12f}"
    elif seconds < 0.000001:     # 小于1微秒
        return f"{seconds:.10f}"
    elif seconds < 0.001:        # 小于1毫秒
        return f"{seconds:.8f}"
    elif seconds < 0.1:          # 小于100毫秒
        return f"{seconds:.6f}"
    elif seconds < 1:            # 小于1秒
        return f"{seconds:.4f}"
    elif seconds < 10:           # 小于10秒
        return f"{seconds:.3f}"
    elif seconds < 100:          # 小于100秒
        return f"{seconds:.2f}"
    else:                        # 大于等于100秒
        return f"{seconds:.1f}"


def print_results(results, test_num):
    """
    打印测试结果
    """
    print(f"\n{'='*60}")
    print(f"测试 #{test_num}")
    print('='*60)
    
    print(f"物品数量: {len(results['values'])}")
    
    # 如果物品数量太多，只显示前10个物品信息
    if len(results['values']) > 10:
        print(f"物品价值: {results['values'][:5]}...{results['values'][-5:]}")
        print(f"物品重量: {results['weights'][:5]}...{results['weights'][-5:]}")
    else:
        print(f"物品价值: {results['values']}")
        print(f"物品重量: {results['weights']}")
    
    print(f"背包容量: {results['capacity']}")
    
    print(f"\n{'算法名称':<10} {'结果':<12} {'时间(秒)':<15} {'是否最优':<10}")
    print('-'*47)
    
    for algo in results['algorithms']:
        time_str = format_time(algo['time'])
        optimal_str = "是" if algo['optimal'] else "否"
        
        # 处理回溯法结果为"跳过"的情况
        result_str = str(algo['result'])
        if result_str == "跳过":
            optimal_str = "N/A"
        
        print(f"{algo['name']:<10} {result_str:<12} {time_str:<15} {optimal_str:<10}")


def print_summary(all_results):
    """
    打印汇总统计信息
    """
    print(f"\n{'='*60}")
    print("汇总统计")
    print('='*60)
    
    # 准备数据表格
    table_data = []
    algorithms = ['贪心算法', '二维DP', '回溯法']
    
    for algo_name in algorithms:
        times = []
        optimal_count = 0
        result_count = 0
        
        for result in all_results:
            for algo in result['algorithms']:
                if algo['name'] == algo_name:
                    if algo['time'] != "N/A":
                        times.append(algo['time'])
                        result_count += 1
                    if 'optimal' in algo and algo['optimal'] and algo['result'] != "跳过":
                        optimal_count += 1
        
        if times:
            avg_time = sum(times) / len(times)
            min_time = min(times)
            max_time = max(times)
            
            # 格式化时间，确保使用十进制小数
            avg_time_str = format_time(avg_time)
            min_time_str = format_time(min_time)
            max_time_str = format_time(max_time)
        else:
            avg_time_str = min_time_str = max_time_str = "N/A"
        
        table_data.append([
            algo_name,
            avg_time_str,
            min_time_str,
            max_time_str,
            f"{optimal_count}/{len(all_results)}"
        ])
    
    headers = ["算法", "平均时间(秒)", "最短时间(秒)", "最长时间(秒)", "最优解次数"]
    print(tabulate(table_data, headers=headers, tablefmt="grid"))


def compare_algorithms_theory():
    """
    理论算法比较
    """
    print(f"\n{'='*60}")
    print("算法理论比较")
    print('='*60)
    
    comparison = [
        ["贪心算法", "O(n log n)", "O(n)", "不保证", "快速近似"],
        ["二维DP", "O(n*capacity)", "O(n*capacity)", "保证", "易于理解"],
        ["回溯法", "O(2ⁿ)", "O(n)", "保证", "小规模验证"]
    ]
    
    headers = ["算法", "时间复杂度", "空间复杂度", "最优性", "适用场景"]
    print(tabulate(comparison, headers=headers, tablefmt="grid"))


def manual_test():
    """
    手动输入测试
    """
    print("\n手动测试模式")
    print("输入物品信息（用空格分隔）:")
    
    values_input = input("物品价值: ")
    weights_input = input("物品重量: ")
    capacity_input = input("背包容量: ")
    
    if values_input and weights_input and capacity_input:
        values = list(map(int, values_input.split()))
        weights = list(map(int, weights_input.split()))
        capacity = int(capacity_input)
        
        if len(values) == len(weights):
            n = len(values)
            print(f"\n物品数量: {n}")
            
            # 如果物品数量多，回溯法会很慢
            skip_backtrack = False
            if n > 15:
                print(f"注意: 回溯法的时间复杂度为 O(2ⁿ)，物品数量 {n} 可能导致运行时间较长。")
                print(f"      2^{n} = {2**n:,} 种可能组合")
                skip_backtrack = input("是否跳过回溯法？(y/n, 默认n): ").strip().lower() in ['y', 'yes']
            
            print(f"\n正在运行测试...")
            results = run_test_with_timing(values, weights, capacity, skip_backtrack)
            print_results(results, "手动测试")
        else:
            print("错误: 价值和重量数量不匹配！")
    else:
        print("测试已取消")


def custom_random_tests():
    """
    自定义随机测试：用户可以输入每个测试用例的物品数量
    """
    while True:
        try:
            num_tests = int(input("请输入测试用例数量 (1-30): ").strip())
            if 1 <= num_tests <= 30:
                break
            else:
                print("请输入1到30之间的数字！")
        except ValueError:
            print("请输入有效的数字！")
    
    all_results = []
    
    for i in range(1, num_tests + 1):
        print(f"\n{'='*60}")
        print(f"正在设置测试用例 #{i}")
        
        while True:
            try:
                n = int(input(f"请输入测试用例 #{i} 的物品数量 (1-10000): ").strip())
                if 1 <= n <= 10000:
                    break
                else:
                    print("请输入1到10000之间的数字！")
            except ValueError:
                print("请输入有效的数字！")
        
        # 警告：如果物品数量多，回溯法会很慢
        skip_backtrack = False
        if n > 15:
            print(f"\n注意: 回溯法的时间复杂度为 O(2ⁿ)，物品数量 {n} 可能导致运行时间较长。")
            print(f"      2^{n} = {2**n:,} 种可能组合")
            if n > 20:
                print(f"      强烈建议跳过回溯法，否则可能需要等待很长时间！")
            skip_choice = input("是否跳过回溯法？(y/n, 默认n): ").strip().lower()
            skip_backtrack = skip_choice in ['y', 'yes']
        
        # 询问用户是否自定义参数
        custom_params = input("\n是否自定义生成参数？(y/n, 默认n): ").strip().lower()
        
        if custom_params == 'y' or custom_params == 'yes':
            while True:
                try:
                    max_value = int(input("请输入最大物品价值 (1-1000, 默认100): ") or "100")
                    max_weight = int(input("请输入最大物品重量 (1-500, 默认50): ") or "50")
                    max_capacity_multiplier = float(input("请输入容量倍数 (1.0-5.0, 默认2.0): ") or "2.0")
                    
                    if max_value > 0 and max_weight > 0 and max_capacity_multiplier > 0:
                        break
                    else:
                        print("所有参数必须为正数！")
                except ValueError:
                    print("请输入有效的数字！")
        else:
            max_value = 100
            max_weight = 50
            max_capacity_multiplier = 2.0
        
        print(f"\n正在生成测试用例 #{i}，包含 {n} 个物品...")
        values, weights, capacity = generate_random_testcase(
            n=n, 
            max_value=max_value, 
            max_weight=max_weight, 
            max_capacity_multiplier=max_capacity_multiplier
        )
        
        results = run_test_with_timing(values, weights, capacity, skip_backtrack)
        print_results(results, i)
        all_results.append(results)
        
        # 短暂暂停，让输出更清晰
        time.sleep(0.1)
    
    # 汇总统计
    print_summary(all_results)


def batch_random_tests():
    """
    批量随机测试：一次性设置所有测试用例的规模，然后一次性运行并输出
    """
    while True:
        try:
            num_tests = int(input("请输入测试用例数量 (1-50): ").strip())
            if 1 <= num_tests <= 50:
                break
            else:
                print("请输入1到50之间的数字！")
        except ValueError:
            print("请输入有效的数字！")
    
    # 选择测试规模设置方式
    print("\n选择物品数量设置方式:")
    print("1. 所有测试用例使用相同物品数量")
    print("2. 为每个测试用例指定不同的物品数量")
    
    choice = input("请选择 (1-2): ").strip()
    
    if choice == '1':
        # 所有测试用例使用相同物品数量
        while True:
            try:
                n = int(input("请输入所有测试用例的物品数量 (1-10000): ").strip())
                if 1 <= n <= 10000:
                    break
                else:
                    print("请输入1到10000之间的数字！")
            except ValueError:
                print("请输入有效的数字！")
        
        item_counts = [n] * num_tests
    
    elif choice == '2':
        # 为每个测试用例指定不同的物品数量
        print(f"\n请为{num_tests}个测试用例分别指定物品数量:")
        item_counts = []
        for i in range(1, num_tests + 1):
            while True:
                try:
                    n = int(input(f"测试用例 #{i} 的物品数量 (1-10000): ").strip())
                    if 1 <= n <= 10000:
                        item_counts.append(n)
                        break
                    else:
                        print("请输入1到10000之间的数字！")
                except ValueError:
                    print("请输入有效的数字！")
    else:
        print("无效选择，使用默认设置（所有测试用例5个物品）")
        item_counts = [5] * num_tests
    
    # 统一设置参数
    print("\n设置生成参数:")
    custom_params = input("是否自定义生成参数？(y/n, 默认n): ").strip().lower()
    
    if custom_params == 'y' or custom_params == 'yes':
        while True:
            try:
                max_value = int(input("请输入最大物品价值 (1-1000, 默认100): ") or "100")
                max_weight = int(input("请输入最大物品重量 (1-500, 默认50): ") or "50")
                max_capacity_multiplier = float(input("请输入容量倍数 (1.0-5.0, 默认2.0): ") or "2.0")
                
                if max_value > 0 and max_weight > 0 and max_capacity_multiplier > 0:
                    break
                else:
                    print("所有参数必须为正数！")
            except ValueError:
                print("请输入有效的数字！")
    else:
        max_value = 100
        max_weight = 50
        max_capacity_multiplier = 2.0
    
    # 统一设置回溯法跳过规则
    print("\n设置回溯法规则:")
    print("1. 自动跳过物品数量大于15的测试用例")
    print("2. 不跳过任何测试用例")
    print("3. 跳过所有测试用例的回溯法")
    
    backtrack_choice = input("请选择 (1-3): ").strip()
    
    all_results = []
    
    print(f"\n正在生成并运行 {num_tests} 个测试用例...")
    
    for i in range(1, num_tests + 1):
        n = item_counts[i-1]
        
        # 根据选择决定是否跳过回溯法
        if backtrack_choice == '1':
            skip_backtrack = (n > 15)
        elif backtrack_choice == '2':
            skip_backtrack = False
        elif backtrack_choice == '3':
            skip_backtrack = True
        else:
            skip_backtrack = (n > 15)  # 默认
        
        if skip_backtrack and n > 15:
            print(f"测试用例 #{i} (物品数量: {n}): 自动跳过回溯法")
        
        # 生成测试用例
        values, weights, capacity = generate_random_testcase(
            n=n, 
            max_value=max_value, 
            max_weight=max_weight, 
            max_capacity_multiplier=max_capacity_multiplier
        )
        
        # 运行测试
        results = run_test_with_timing(values, weights, capacity, skip_backtrack)
        all_results.append(results)
        
        # 显示进度
        if num_tests > 10 and i % 10 == 0:
            print(f"  已完成 {i}/{num_tests} 个测试用例")
    
    # 一次性输出所有测试结果
    print(f"\n{'='*80}")
    print(f"测试结果汇总 ({num_tests}个测试用例)")
    print('='*80)
    
    for i, results in enumerate(all_results, 1):
        print_results(results, i)
        
        # 每5个测试用例暂停一下，避免输出过快
        if i % 5 == 0 and i < len(all_results):
            input("\n按Enter键继续查看下一个测试结果...")
    
    # 汇总统计
    print_summary(all_results)


def main():
    """
    主函数
    """
    print("01背包问题算法性能测试")
    print("=" * 60)
    print("注意：可以测试最多10000个物品，但回溯法仅适用于小规模问题")
    
    while True:
        print("\n请选择测试模式:")
        print("1. 批量随机测试（一次性设置所有测试用例）")
        print("2. 交互式随机测试（逐个设置测试用例）")
        print("3. 手动输入测试")
        print("4. 查看算法理论比较")
        print("5. 退出")
        
        choice = input("请输入选择 (1-5): ").strip()
        
        if choice == '1':
            batch_random_tests()
        elif choice == '2':
            custom_random_tests()
        elif choice == '3':
            manual_test()
        elif choice == '4':
            compare_algorithms_theory()
        elif choice == '5':
            print("感谢使用，再见！")
            break
        else:
            print("无效选择，请重新输入！")


if __name__ == "__main__":
    # 如果没有安装tabulate，使用简单格式输出
    try:
        from tabulate import tabulate
    except ImportError:
        print("检测到未安装tabulate库，使用简单格式输出...")
        
        # 简化版本的tabulate函数
        def tabulate(data, headers, tablefmt="simple"):
            # 计算每列的最大宽度
            col_widths = [len(str(h)) for h in headers]
            for row in data:
                for i, cell in enumerate(row):
                    col_widths[i] = max(col_widths[i], len(str(cell)))
            
            # 创建分隔线
            sep = "+" + "+".join(["-" * (w + 2) for w in col_widths]) + "+"
            
            # 打印表头
            result = sep + "\n"
            header_row = "| " + " | ".join([str(h).ljust(col_widths[i]) 
                                          for i, h in enumerate(headers)]) + " |"
            result += header_row + "\n" + sep + "\n"
            
            # 打印数据行
            for row in data:
                data_row = "| " + " | ".join([str(cell).ljust(col_widths[i]) 
                                            for i, cell in enumerate(row)]) + " |"
                result += data_row + "\n"
            
            result += sep
            return result
        
        # 重新定义print_summary和compare_algorithms_theory使用自定义tabulate
        import types
        
        # 保存原始函数
        original_print_summary = print_summary
        original_compare_algorithms_theory = compare_algorithms_theory
        
        # 重写函数
        def print_summary(all_results):
            print(f"\n{'='*60}")
            print("汇总统计")
            print('='*60)
            
            table_data = []
            algorithms = ['贪心算法', '二维DP', '回溯法']
            
            for algo_name in algorithms:
                times = []
                optimal_count = 0
                result_count = 0
                
                for result in all_results:
                    for algo in result['algorithms']:
                        if algo['name'] == algo_name:
                            if algo['time'] != "N/A":
                                times.append(algo['time'])
                                result_count += 1
                            if 'optimal' in algo and algo['optimal'] and algo['result'] != "跳过":
                                optimal_count += 1
                
                if times:
                    avg_time = sum(times) / len(times)
                    min_time = min(times)
                    max_time = max(times)
                    
                    # 格式化时间，确保使用十进制小数
                    avg_time_str = format_time(avg_time)
                    min_time_str = format_time(min_time)
                    max_time_str = format_time(max_time)
                else:
                    avg_time_str = min_time_str = max_time_str = "N/A"
                
                table_data.append([
                    algo_name,
                    avg_time_str,
                    min_time_str,
                    max_time_str,
                    f"{optimal_count}/{len(all_results)}"
                ])
            
            headers = ["算法", "平均时间(秒)", "最短时间(秒)", "最长时间(秒)", "最优解次数"]
            print(tabulate(table_data, headers=headers))
        
        def compare_algorithms_theory():
            print(f"\n{'='*60}")
            print("算法理论比较")
            print('='*60)
            
            comparison = [
                ["贪心算法", "O(n log n)", "O(n)", "不保证", "快速近似"],
                ["二维DP", "O(n*capacity)", "O(n*capacity)", "保证", "易于理解"],
                ["回溯法", "O(2ⁿ)", "O(n)", "保证", "小规模验证"]
            ]
            
            headers = ["算法", "时间复杂度", "空间复杂度", "最优性", "适用场景"]
            print(tabulate(comparison, headers=headers))
    
    main()