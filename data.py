import json

# --- 配置项 ---
input_file_path = '/home/shusuan/LLaMA-Factory-main/data/clean_train_set(7.27).json'
# 建议使用新文件名，以防覆盖旧文件
output_file_path = '/home/shusuan/LLaMA-Factory-main/data/educational_qa_sft_final.jsonl'
# System Prompt可以留空，也可以根据需要填写
SYSTEM_PROMPT = ""

# --- 转换逻辑 ---
def convert_dataset():
    """
    读取源 JSON 文件，根据题型动态构建 input，并根据 solution 是否存在来构建 output。
    """
    try:
        with open(input_file_path, 'r', encoding='utf-8') as infile:
            source_data = json.load(infile)
    except FileNotFoundError:
        print(f"错误：找不到输入文件 {input_file_path}")
        return
    except json.JSONDecodeError:
        print(f"错误：输入文件 {input_file_path} 不是有效的 JSON 格式。")
        return

    original_count = len(source_data)
    converted_count = 0
    with open(output_file_path, 'w', encoding='utf-8') as outfile:
        # 遍历每一个原始数据样本
        for item in source_data:
            instruction = SYSTEM_PROMPT
            
            # --- 1. 动态构建 Input ---
            question = item.get("Question", "")
            format_type = item.get("Format", "")
            
            input_parts = [question]
            
            # 检查是否为选择题类型
            # 您可以根据需要添加更多格式，如 "Multiple-choice", "torf" 等
            choice_formats = ['choose', 'torf', 'Multiple-choice']
            if format_type in choice_formats:
                options = []
                # 遍历可能的选项键
                for key in ['A', 'B', 'C', 'D']:
                    if key in item and item[key] is not None:
                        options.append(f"{key}. {item[key]}")
                
                # 如果找到了选项，就将它们加入到input中
                if options:
                    input_parts.append("\n".join(options))
            
            # 将问题和选项（如果存在）用换行符合并成最终的 input
            input_text = "\n\n".join(input_parts)

            # --- 2. 动态构建 Output ---
            solution = item.get("solution")
            answer = item.get("Answer", "")
            
            # 检查 solution 是否有效
            if solution and solution != "none":
                # 有效 solution 的情况
                output_text = f"分析：{solution}\n\n答案：{answer}"
            else:
                # 无效 solution 的情况
                continue
                
            # --- 3. 构建并写入最终的 JSON 对象 ---
            alpaca_item = {
                "instruction": instruction,
                "input": input_text,
                "output": output_text
            }
            
            outfile.write(json.dumps(alpaca_item, ensure_ascii=False) + '\n')
            converted_count += 1

    print(f"转换完成！")
    print(f"共处理了 {converted_count} / {original_count} 条数据。")
    print(f"输出文件已保存至: {output_file_path}")

# --- 运行脚本 ---
if __name__ == "__main__":
    convert_dataset()