import time
import random
from tabulate import tabulate

def knapsack_greedy(values, weights, capacity):
    """
    Greedy algorithm (sort by value/weight ratio in descending order)
    Note: This does NOT guarantee the optimal solution for 0/1 knapsack!
    """
    n = len(values)
    # Calculate value density and sort
    items = [(values[i], weights[i], values[i] / weights[i]) for i in range(n)]
    items.sort(key=lambda x: x[2], reverse=True)  # Sort by value density descending
    
    total_value = 0
    remaining_capacity = capacity
    
    for v, w, _ in items:
        if remaining_capacity >= w:
            total_value += v
            remaining_capacity -= w
            
    return total_value


def knapsack_dp_2d(values, weights, capacity):
    """
    2D DP solution
    Returns the maximum value
    """
    n = len(values)
    
    # Create 2D DP table
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    
    # Fill DP table
    for i in range(1, n + 1):
        for c in range(capacity + 1):
            if weights[i-1] <= c:
                dp[i][c] = max(dp[i-1][c], dp[i-1][c - weights[i-1]] + values[i-1])
            else:
                dp[i][c] = dp[i-1][c]
    
    return dp[n][capacity]


def knapsack_backtrack(values, weights, capacity):
    """
    Brute-force backtracking, recursively explores all possibilities
    """
    n = len(values)
    best_value = 0
    
    def backtrack(index, current_weight, current_value):
        nonlocal best_value
        
        if index == n:
            if current_value > best_value:
                best_value = current_value
            return
        
        # Skip current item
        backtrack(index + 1, current_weight, current_value)
        
        # Take current item (if capacity allows)
        if current_weight + weights[index] <= capacity:
            backtrack(index + 1, 
                     current_weight + weights[index], 
                     current_value + values[index])
    
    backtrack(0, 0, 0)
    return best_value


def generate_random_testcase(n=5, max_value=100, max_weight=50, max_capacity_multiplier=2):
    """
    Generate random test cases
    
    Args:
        n: Number of items
        max_value: Maximum value
        max_weight: Maximum weight
        max_capacity_multiplier: Capacity multiplier (capacity = average weight * multiplier)
        
    Returns:
        tuple: (values, weights, capacity)
    """
    values = [random.randint(1, max_value) for _ in range(n)]
    weights = [random.randint(1, max_weight) for _ in range(n)]
    
    # Calculate total weight
    total_weight = sum(weights)
    avg_weight = total_weight / n
    
    # Set capacity as a multiple of average weight
    capacity = int(avg_weight * random.uniform(1.5, max_capacity_multiplier))
    
    return values, weights, capacity


def run_test_with_timing(values, weights, capacity, skip_backtrack=False):
    """
    Run all algorithms and measure execution time
    
    Args:
        values: List of item values
        weights: List of item weights
        capacity: Knapsack capacity
        skip_backtrack: Whether to skip backtracking (for large number of items)
        
    Returns:
        dict: Contains algorithm name, result, and execution time
    """
    results = {}
    
    # Greedy algorithm
    start_time = time.perf_counter()
    greedy_result = knapsack_greedy(values, weights, capacity)
    greedy_time = time.perf_counter() - start_time
    
    # 2D DP
    start_time = time.perf_counter()
    dp2d_result = knapsack_dp_2d(values, weights, capacity)
    dp2d_time = time.perf_counter() - start_time
    
    # Backtracking (skip if number of items is large)
    if skip_backtrack:
        backtrack_result = "Skipped"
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
                'name': 'Greedy',
                'result': greedy_result,
                'time': greedy_time,
                'optimal': greedy_result == dp2d_result
            },
            {
                'name': '2D DP',
                'result': dp2d_result,
                'time': dp2d_time,
                'optimal': True
            },
            {
                'name': 'Backtracking',
                'result': backtrack_result,
                'time': backtrack_time,
                'optimal': backtrack_optimal
            }
        ]
    }


def format_time(seconds):
    """Format time to avoid scientific notation, force decimal output"""
    if seconds == "N/A":
        return "N/A"
    
    # Convert to decimal string, no scientific notation
    if seconds == 0:
        return "0.000000"
    elif seconds < 0.000000001:  # Less than 1 nanosecond
        return f"{seconds:.12f}"
    elif seconds < 0.000001:     # Less than 1 microsecond
        return f"{seconds:.10f}"
    elif seconds < 0.001:        # Less than 1 millisecond
        return f"{seconds:.8f}"
    elif seconds < 0.1:          # Less than 100 milliseconds
        return f"{seconds:.6f}"
    elif seconds < 1:            # Less than 1 second
        return f"{seconds:.4f}"
    elif seconds < 10:           # Less than 10 seconds
        return f"{seconds:.3f}"
    elif seconds < 100:          # Less than 100 seconds
        return f"{seconds:.2f}"
    else:                        # 100 seconds or more
        return f"{seconds:.1f}"


def print_results(results, test_num):
    """
    Print test results
    """
    print(f"\n{'='*60}")
    print(f"Test #{test_num}")
    print('='*60)
    
    print(f"Number of items: {len(results['values'])}")
    
    # If too many items, show only first and last 5
    if len(results['values']) > 10:
        print(f"Item values: {results['values'][:5]}...{results['values'][-5:]}")
        print(f"Item weights: {results['weights'][:5]}...{results['weights'][-5:]}")
    else:
        print(f"Item values: {results['values']}")
        print(f"Item weights: {results['weights']}")
    
    print(f"Knapsack capacity: {results['capacity']}")
    
    print(f"\n{'Algorithm':<12} {'Result':<12} {'Time(s)':<15} {'Optimal':<10}")
    print('-'*49)
    
    for algo in results['algorithms']:
        time_str = format_time(algo['time'])
        optimal_str = "Yes" if algo['optimal'] else "No"
        
        # Handle backtracking result "Skipped"
        result_str = str(algo['result'])
        if result_str == "Skipped":
            optimal_str = "N/A"
        
        print(f"{algo['name']:<12} {result_str:<12} {time_str:<15} {optimal_str:<10}")


def print_summary(all_results):
    """
    Print summary statistics
    """
    print(f"\n{'='*60}")
    print("Summary Statistics")
    print('='*60)
    
    # Prepare table data
    table_data = []
    algorithms = ['Greedy', '2D DP', 'Backtracking']
    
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
                    if 'optimal' in algo and algo['optimal'] and algo['result'] != "Skipped":
                        optimal_count += 1
        
        if times:
            avg_time = sum(times) / len(times)
            min_time = min(times)
            max_time = max(times)
            
            # Format time to ensure decimal output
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
    
    headers = ["Algorithm", "Avg Time(s)", "Min Time(s)", "Max Time(s)", "Optimal Count"]
    print(tabulate(table_data, headers=headers, tablefmt="grid"))


def compare_algorithms_theory():
    """
    Theoretical algorithm comparison
    """
    print(f"\n{'='*60}")
    print("Algorithm Theory Comparison")
    print('='*60)
    
    comparison = [
        ["Greedy", "O(n log n)", "O(n)", "Not Guaranteed", "Fast approximation"],
        ["2D DP", "O(n*capacity)", "O(n*capacity)", "Guaranteed", "Easy to understand"],
        ["Backtracking", "O(2ⁿ)", "O(n)", "Guaranteed", "Small-scale verification"]
    ]
    
    headers = ["Algorithm", "Time Complexity", "Space Complexity", "Optimality", "Use Case"]
    print(tabulate(comparison, headers=headers, tablefmt="grid"))


def manual_test():
    """
    Manual test mode
    """
    print("\nManual Test Mode")
    print("Enter item information (separated by spaces):")
    
    values_input = input("Item values: ")
    weights_input = input("Item weights: ")
    capacity_input = input("Knapsack capacity: ")
    
    if values_input and weights_input and capacity_input:
        values = list(map(int, values_input.split()))
        weights = list(map(int, weights_input.split()))
        capacity = int(capacity_input)
        
        if len(values) == len(weights):
            n = len(values)
            print(f"\nNumber of items: {n}")
            
            # Backtracking is slow for many items
            skip_backtrack = False
            if n > 15:
                print(f"Note: Backtracking time complexity is O(2ⁿ), {n} items may cause long runtime.")
                print(f"      2^{n} = {2**n:,} possible combinations")
                skip_backtrack = input("Skip backtracking? (y/n, default n): ").strip().lower() in ['y', 'yes']
            
            print(f"\nRunning test...")
            results = run_test_with_timing(values, weights, capacity, skip_backtrack)
            print_results(results, "Manual Test")
        else:
            print("Error: Number of values and weights do not match!")
    else:
        print("Test cancelled")


def custom_random_tests():
    """
    Custom random tests: User can input number of items for each test case
    """
    while True:
        try:
            num_tests = int(input("Enter number of test cases (1-30): ").strip())
            if 1 <= num_tests <= 30:
                break
            else:
                print("Please enter a number between 1 and 30!")
        except ValueError:
            print("Please enter a valid number!")
    
    all_results = []
    
    for i in range(1, num_tests + 1):
        print(f"\n{'='*60}")
        print(f"Setting up test case #{i}")
        
        while True:
            try:
                n = int(input(f"Enter number of items for test case #{i} (1-10000): ").strip())
                if 1 <= n <= 10000:
                    break
                else:
                    print("Please enter a number between 1 and 10000!")
            except ValueError:
                print("Please enter a valid number!")
        
        # Warning: Backtracking is slow for many items
        skip_backtrack = False
        if n > 15:
            print(f"\nNote: Backtracking time complexity is O(2ⁿ), {n} items may cause long runtime.")
            print(f"      2^{n} = {2**n:,} possible combinations")
            if n > 20:
                print(f"      Strongly recommend skipping backtracking, otherwise may wait very long!")
            skip_choice = input("Skip backtracking? (y/n, default n): ").strip().lower()
            skip_backtrack = skip_choice in ['y', 'yes']
        
        # Ask if user wants custom parameters
        custom_params = input("\nCustomize generation parameters? (y/n, default n): ").strip().lower()
        
        if custom_params == 'y' or custom_params == 'yes':
            while True:
                try:
                    max_value = int(input("Enter max item value (1-1000, default 100): ") or "100")
                    max_weight = int(input("Enter max item weight (1-500, default 50): ") or "50")
                    max_capacity_multiplier = float(input("Enter capacity multiplier (1.0-5.0, default 2.0): ") or "2.0")
                    
                    if max_value > 0 and max_weight > 0 and max_capacity_multiplier > 0:
                        break
                    else:
                        print("All parameters must be positive!")
                except ValueError:
                    print("Please enter valid numbers!")
        else:
            max_value = 100
            max_weight = 50
            max_capacity_multiplier = 2.0
        
        print(f"\nGenerating test case #{i} with {n} items...")
        values, weights, capacity = generate_random_testcase(
            n=n, 
            max_value=max_value, 
            max_weight=max_weight, 
            max_capacity_multiplier=max_capacity_multiplier
        )
        
        results = run_test_with_timing(values, weights, capacity, skip_backtrack)
        print_results(results, i)
        all_results.append(results)
        
        # Brief pause for clearer output
        time.sleep(0.1)
    
    # Summary statistics
    print_summary(all_results)


def batch_random_tests():
    """
    Batch random tests: Set scale for all test cases at once, then run and output all at once
    """
    while True:
        try:
            num_tests = int(input("Enter number of test cases (1-50): ").strip())
            if 1 <= num_tests <= 50:
                break
            else:
                print("Please enter a number between 1 and 50!")
        except ValueError:
            print("Please enter a valid number!")
    
    # Choose test scale setting method
    print("\nChoose item count setting method:")
    print("1. Use same number of items for all test cases")
    print("2. Specify different number of items for each test case")
    
    choice = input("Select (1-2): ").strip()
    
    if choice == '1':
        # Same number of items for all test cases
        while True:
            try:
                n = int(input("Enter number of items for all test cases (1-10000): ").strip())
                if 1 <= n <= 10000:
                    break
                else:
                    print("Please enter a number between 1 and 10000!")
            except ValueError:
                print("Please enter a valid number!")
        
        item_counts = [n] * num_tests
    
    elif choice == '2':
        # Different number of items for each test case
        print(f"\nPlease specify number of items for each of {num_tests} test cases:")
        item_counts = []
        for i in range(1, num_tests + 1):
            while True:
                try:
                    n = int(input(f"Test case #{i} number of items (1-10000): ").strip())
                    if 1 <= n <= 10000:
                        item_counts.append(n)
                        break
                    else:
                        print("Please enter a number between 1 and 10000!")
                except ValueError:
                    print("Please enter a valid number!")
    else:
        print("Invalid choice, using default (5 items for all test cases)")
        item_counts = [5] * num_tests
    
    # Unified parameter settings
    print("\nSet generation parameters:")
    custom_params = input("Customize generation parameters? (y/n, default n): ").strip().lower()
    
    if custom_params == 'y' or custom_params == 'yes':
        while True:
            try:
                max_value = int(input("Enter max item value (1-1000, default 100): ") or "100")
                max_weight = int(input("Enter max item weight (1-500, default 50): ") or "50")
                max_capacity_multiplier = float(input("Enter capacity multiplier (1.0-5.0, default 2.0): ") or "2.0")
                
                if max_value > 0 and max_weight > 0 and max_capacity_multiplier > 0:
                    break
                else:
                    print("All parameters must be positive!")
            except ValueError:
                print("Please enter valid numbers!")
    else:
        max_value = 100
        max_weight = 50
        max_capacity_multiplier = 2.0
    
    # Unified backtracking skip rules
    print("\nSet backtracking rules:")
    print("1. Automatically skip test cases with more than 15 items")
    print("2. Don't skip any test cases")
    print("3. Skip backtracking for all test cases")
    
    backtrack_choice = input("Select (1-3): ").strip()
    
    all_results = []
    
    print(f"\nGenerating and running {num_tests} test cases...")
    
    for i in range(1, num_tests + 1):
        n = item_counts[i-1]
        
        # Decide whether to skip backtracking based on choice
        if backtrack_choice == '1':
            skip_backtrack = (n > 15)
        elif backtrack_choice == '2':
            skip_backtrack = False
        elif backtrack_choice == '3':
            skip_backtrack = True
        else:
            skip_backtrack = (n > 15)  # Default
        
        if skip_backtrack and n > 15:
            print(f"Test case #{i} (items: {n}): Automatically skipping backtracking")
        
        # Generate test case
        values, weights, capacity = generate_random_testcase(
            n=n, 
            max_value=max_value, 
            max_weight=max_weight, 
            max_capacity_multiplier=max_capacity_multiplier
        )
        
        # Run test
        results = run_test_with_timing(values, weights, capacity, skip_backtrack)
        all_results.append(results)
        
        # Show progress
        if num_tests > 10 and i % 10 == 0:
            print(f"  Completed {i}/{num_tests} test cases")
    
    # Output all test results at once
    print(f"\n{'='*80}")
    print(f"Test Results Summary ({num_tests} test cases)")
    print('='*80)
    
    for i, results in enumerate(all_results, 1):
        print_results(results, i)
        
        # Pause every 5 test cases to avoid too fast output
        if i % 5 == 0 and i < len(all_results):
            input("\nPress Enter to continue to next test result...")
    
    # Summary statistics
    print_summary(all_results)


def main():
    """
    Main function
    """
    print("0/1 Knapsack Problem Algorithm Performance Test")
    print("=" * 60)
    print("Note: Can test up to 10000 items, but backtracking only suitable for small-scale problems")
    
    while True:
        print("\nSelect test mode:")
        print("1. Batch random tests (set all test cases at once)")
        print("2. Interactive random tests (set each test case individually)")
        print("3. Manual input test")
        print("4. View algorithm theory comparison")
        print("5. Exit")
        
        choice = input("Enter choice (1-5): ").strip()
        
        if choice == '1':
            batch_random_tests()
        elif choice == '2':
            custom_random_tests()
        elif choice == '3':
            manual_test()
        elif choice == '4':
            compare_algorithms_theory()
        elif choice == '5':
            print("Thank you for using, goodbye!")
            break
        else:
            print("Invalid choice, please re-enter!")


if __name__ == "__main__":
    # If tabulate not installed, use simple format output
    try:
        from tabulate import tabulate
    except ImportError:
        print("tabulate library not detected, using simple format output...")
        
        # Simplified version of tabulate function
        def tabulate(data, headers, tablefmt="simple"):
            # Calculate maximum width for each column
            col_widths = [len(str(h)) for h in headers]
            for row in data:
                for i, cell in enumerate(row):
                    col_widths[i] = max(col_widths[i], len(str(cell)))
            
            # Create separator line
            sep = "+" + "+".join(["-" * (w + 2) for w in col_widths]) + "+"
            
            # Print header
            result = sep + "\n"
            header_row = "| " + " | ".join([str(h).ljust(col_widths[i]) 
                                          for i, h in enumerate(headers)]) + " |"
            result += header_row + "\n" + sep + "\n"
            
            # Print data rows
            for row in data:
                data_row = "| " + " | ".join([str(cell).ljust(col_widths[i]) 
                                            for i, cell in enumerate(row)]) + " |"
                result += data_row + "\n"
            
            result += sep
            return result
        
        # Redefine print_summary and compare_algorithms_theory to use custom tabulate
        import types
        
        # Save original functions
        original_print_summary = print_summary
        original_compare_algorithms_theory = compare_algorithms_theory
        
        # Rewrite functions
        def print_summary(all_results):
            print(f"\n{'='*60}")
            print("Summary Statistics")
            print('='*60)
            
            table_data = []
            algorithms = ['Greedy', '2D DP', 'Backtracking']
            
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
                            if 'optimal' in algo and algo['optimal'] and algo['result'] != "Skipped":
                                optimal_count += 1
                
                if times:
                    avg_time = sum(times) / len(times)
                    min_time = min(times)
                    max_time = max(times)
                    
                    # Format time to ensure decimal output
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
            
            headers = ["Algorithm", "Avg Time(s)", "Min Time(s)", "Max Time(s)", "Optimal Count"]
            print(tabulate(table_data, headers=headers))
        
        def compare_algorithms_theory():
            print(f"\n{'='*60}")
            print("Algorithm Theory Comparison")
            print('='*60)
            
            comparison = [
                ["Greedy", "O(n log n)", "O(n)", "Not Guaranteed", "Fast approximation"],
                ["2D DP", "O(n*capacity)", "O(n*capacity)", "Guaranteed", "Easy to understand"],
                ["Backtracking", "O(2ⁿ)", "O(n)", "Guaranteed", "Small-scale verification"]
            ]
            
            headers = ["Algorithm", "Time Complexity", "Space Complexity", "Optimality", "Use Case"]
            print(tabulate(comparison, headers=headers))
    
    main()