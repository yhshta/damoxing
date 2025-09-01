import json
from collections import defaultdict
import operator

def analyze_domain_format_distribution(file_path, output_file="domain_format_analysis.txt"):
    """
    分析JSON文件，统计每个domain下各种format的题目数量，
    输出总的domain数量、所有domain列表、总的format分布情况，
    并将结果写入txt文件。

    Args:
        file_path (str): JSON数据文件的路径。
        output_file (str): 输出结果的txt文件路径，默认是"domain_format_analysis.txt"
    """
    # 使用 defaultdict 嵌套，方便地进行二级计数
    # 结构: {'domain_name': {'format_name_1': count1, 'format_name_2': count2}}
    domain_format_stats = defaultdict(lambda: defaultdict(int))
    
    # 用于统计总的format分布
    total_format_stats = defaultdict(int)

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"错误: 文件未找到 -> '{file_path}'")
        return
    except json.JSONDecodeError:
        print(f"错误: 文件 '{file_path}' 不是有效的JSON格式。")
        return
    except Exception as e:
        print(f"读取文件时发生未知错误: {e}")
        return

    # 遍历数据
    for item in data:
        domain = item.get("Domain")
        format_type = item.get("Format")

        if domain and format_type:
            domain_format_stats[domain][format_type] += 1
            total_format_stats[format_type] += 1  # 累计总的format计数
        else:
            # 打印警告，以便您了解数据质量问题
            print(f"警告: 发现一条缺少 'Domain' 或 'Format' 的记录，已跳过 -> ID: {item.get('Id')}")

    # 准备输出内容
    output_lines = []
    
    # --- 总体统计信息 ---
    output_lines.append("--- 总体统计信息 ---")
    output_lines.append("")
    # 总的domain数量
    total_domains = len(domain_format_stats)
    output_lines.append(f"总领域(Domain)数量: {total_domains}")
    
    # 总的题目数量
    total_questions = sum(sum(counts.values()) for counts in domain_format_stats.values())
    output_lines.append(f"总题目数量: {total_questions}")
    output_lines.append("")
    
    # 总的format分布
    output_lines.append("所有领域的题型(Format)总体分布:")
    sorted_total_formats = sorted(total_format_stats.items(), key=operator.itemgetter(1), reverse=True)
    for format_type, count in sorted_total_formats:
        percentage = (count / total_questions) * 100 if total_questions > 0 else 0
        output_lines.append(f"  - {format_type}: {count} 题 ({percentage:.2f}%)")
    output_lines.append("")
    output_lines.append("-" * 60)
    output_lines.append("")

    # --- 所有领域(Domain)列表 ---
    output_lines.append("--- 所有领域(Domain)列表 ---")
    output_lines.append("")
    # 按领域名称排序并输出
    sorted_domain_list = sorted(domain_format_stats.keys())
    for i, domain in enumerate(sorted_domain_list, 1):
        # 计算每个领域的题目数量
        domain_question_count = sum(domain_format_stats[domain].values())
        output_lines.append(f"{i}. {domain} (题目数量: {domain_question_count})")
    output_lines.append("")
    output_lines.append("-" * 60)
    output_lines.append("")

    # --- 按领域(Domain)统计的题型(Format)分布 ---
    output_lines.append("--- 按领域(Domain)统计的题型(Format)分布 ---")
    output_lines.append("")

    # 按 domain 名称排序，使输出结果更规整
    sorted_domains = sorted(domain_format_stats.items())

    for domain, format_counts in sorted_domains:
        # 计算该 domain 下的总题数
        total_count = sum(format_counts.values())
        
        output_lines.append(f"领域 (Domain): {domain}")
        output_lines.append(f"  - 题目总数: {total_count}")
        output_lines.append("  - 题型分布:")

        # 按题型数量降序排序，方便查看主要题型
        sorted_formats = sorted(format_counts.items(), key=operator.itemgetter(1), reverse=True)
        
        for format_type, count in sorted_formats:
            percentage = (count / total_count) * 100
            output_lines.append(f"    - {format_type}: {count} 题 ({percentage:.2f}%)")
        output_lines.append("-" * 40) # 分隔符
        output_lines.append("")

    output_lines.append("--- 统计结束 ---")

    # 写入文件
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(output_lines))
        print(f"统计结果已成功写入文件: {output_file}")
    except Exception as e:
        print(f"写入文件时发生错误: {e}")

    # 在控制台也输出一份
    print("\n".join(output_lines))


if __name__ == "__main__":
    # --- 使用说明 ---
    # 1. 将此脚本保存为 analyze_domain_format.py。
    # 2. 修改下面的 file_path 变量为您自己的JSON文件名。
    # 3. 可修改 output_file 变量指定输出的txt文件名
    
    file_path = "/home/shusuan/LLaMA-Factory-main/data/clean_test_set_7.27(1).json"
    output_file = "domain_format_analysis1.txt"  # 输出的txt文件名
    
    # 执行分析函数
    analyze_domain_format_distribution(file_path, output_file)
    