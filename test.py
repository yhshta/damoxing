from openai import OpenAI
import os
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

client = OpenAI(
    api_key="", 
    base_url="http://localhost:8000/v1"
)

def normalize_answer(answer_str):
    if not isinstance(answer_str, str):
        return ""
    letters = sorted(re.findall(r'[A-F]', answer_str.upper()))
    return "".join(letters)

def load_questions(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return json.load(file)
    except json.JSONDecodeError as e:
        print(f"JSON解析错误: {e}")
        return []
    except Exception as e:
        print(f"读取JSON文件出错: {e}")
        return []

def extract_json(answer_content):
    """
    尝试从模型输出中提取JSON或答案。
    """
    try:
        match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', answer_content, re.DOTALL)
        if match:
            return json.loads(match.group(1))
        return json.loads(answer_content)
    except json.JSONDecodeError:
        pattern = r'"?(?:问题答案|答案)"?\s*[:：]\s*"?([A-F](?:,\s*[A-F])*)'
        match = re.search(pattern, answer_content, re.IGNORECASE)
        if match:
            answer = match.group(1)
            return {
                "问题答案": answer,
                "推理过程": answer_content
            }

        return {
            "问题答案": "无法解析",
            "推理过程": answer_content
        }

def process_single_question(index, q):
    """处理单个问题的核心逻辑"""
    try:
        question_text = q.get("Question", "").strip()
        
        options_list = []
        for key in ['A', 'B', 'C', 'D', 'E', 'F']:
            if key in q and q.get(key):
                options_list.append(f"{key}. {q[key].strip()}")
        options_text = "\n".join(options_list)
        standard_answer = q.get("Answer", "")
        prompt_content = (
            "你是一个计算机领域的专家，请根据以下提供的\"问题\"和选项，从选项中选出一个或者多个符合题目要求的作为“问题答案。\n"
            "### 输出格式要求\n"
            "1. 你的回答必须严格按照以下JSON格式。\n"
            "```json\n"
            "{\n"
            f"\"问题id\": \"{q.get('Id', f'{index + 1}')}\",\n"
            "\"问题答案\": \"<这里只填写选项字母，例如 A 或 B,D>\",\n"
            "}\n"
            "```\n"
            "-------------------\n"
            f"## 问题\n"
            f"{question_text}\n"
            f"{options_text}\n"
        )
        completion = client.chat.completions.create(
            model="test",
            messages=[{"role": "user", "content": prompt_content}],
        )
        answer_content = completion.choices[0].message.content
        model_answer_json = extract_json(answer_content
        if "问题id" not in model_answer_json or not str(model_answer_json.get("问题id", "")).strip():
            model_answer_json["问题id"] = str(q.get("Id", f"{index + 1}"))
        model_answer_str = model_answer_json.get("问题答案", "")
        norm_model_answer = normalize_answer(model_answer_str)
        norm_standard_answer = normalize_answer(standard_answer)
        is_correct = (norm_model_answer == norm_standard_answer) and (norm_model_answer != "")
        model_answer_json["standard_answer_normalized"] = norm_standard_answer
        model_answer_json["model_answer_normalized"] = norm_model_answer
        model_answer_json["is_correct"] = is_correct
        return index, model_answer_json

    except Exception as e:
        print(f"处理问题 {index + 1} (ID: {q.get('Id', 'N/A')}) 时出错: {str(e)}")
        return index, {
            "问题id": q.get("Id", f"N/A_{index + 1}"),
            "错误信息": f"处理过程中出错: {str(e)}",
            "standard_answer": q.get("Answer", ""),
            "is_correct": False
        }

def process_all_questions(file_path, output_path="answers.json", max_workers=5):
    all_questions = load_questions(file_path)
    if not all_questions:
        print("未找到问题，请检查文件路径和格式")
        return
    target_formats = ["Multiple-choice", "choose"]
    questions_to_process = [
        q for q in all_questions
        if q.get("Format") in target_formats
    ]
    original_total = len(all_questions)
    filtered_total = len(questions_to_process)
    if filtered_total == 0:
        print(f"从 {original_total} 个总问题中没有筛选到 'Multiple-choice' 或 'choose' 类型的问题。程序退出。")
        return
    print(f"从 {original_total} 个总问题中筛选出 {filtered_total} 个 'Multiple-choice' 或 'choose' 类型的问题进行处理。")
    all_answers = [None] * filtered_total
    correct_count = 0
    lock = threading.Lock()

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(process_single_question, i, q) for i, q in enumerate(questions_to_process)]

        for future in as_completed(futures):
            index, result = future.result()
            all_answers[index] = result
            
            if result and result.get("is_correct", False):
                with lock:
                    correct_count += 1
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(all_answers, f, ensure_ascii=False, indent=2)
        print(f"\n处理完成！结果已保存至: {output_path}")
    except Exception as e:
        print(f"保存结果文件失败: {str(e)}")

    if filtered_total > 0:
        accuracy = (correct_count / filtered_total) * 100
    else:
        accuracy = 0
    
    print("\n" + "="*20 + " 评估结果 " + "="*20)
    print(f"原始文件总题数: {original_total}")
    print(f"已处理题数 ('Multiple-choice'/'choose'): {filtered_total}")
    print(f"回答正确数: {correct_count}")
    print(f"准确率: {accuracy:.2f}%")
    print("="*52)
    return all_answers

if __name__ == "__main__":
    json_file_path = "/home/shusuan/LLaMA-Factory-main/data/clean_test_set_7.27(1).json" 
    output_path = "/home/shusuan/LLaMA-Factory-main/data/eval.json"
    process_all_questions(json_file_path, output_path, max_workers=10)