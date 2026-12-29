import json
import sys
import re

def clean_text(text: str) -> str:
    """去掉首尾空行，并将连续空格压缩为一个空格，确保末尾无空行"""
    lines = text.splitlines(keepends=True)
    # 去掉首尾的空行
    while lines and lines[0].strip() == "":
        lines.pop(0)
    while lines and lines[-1].strip() == "":
        lines.pop()
    text = "".join(lines)
    # 压缩连续空格为一个空格
    text = re.sub(r" +", " ", text)
    # 去掉首尾空白字符（包括换行）
    text = text.strip()
    return text

def parse_file(input_path):
    # 读取原始文件
    with open(input_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 删除 <think> ... </think> 内容（包括标签行）
    content = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL)

    # 按行处理
    lines = content.splitlines(keepends=True)

    data = []
    instruction_lines = []
    output_lines = []
    mode = None

    for line in lines:
        if line.startswith("===== ask: ====="):
            # 如果之前有数据块，保存
            if instruction_lines or output_lines:
                data.append({
                    "instruction": clean_text("".join(instruction_lines)),
                    "input": "",
                    "output": clean_text("".join(output_lines))
                })
                instruction_lines = []
                output_lines = []
            mode = "instruction"
            continue
        elif line.startswith("===== ans: ====="):
            mode = "output"
            continue

        if mode == "instruction":
            instruction_lines.append(line)
        elif mode == "output":
            output_lines.append(line)

    # 保存最后一个数据块
    if instruction_lines or output_lines:
        data.append({
            "instruction": clean_text("".join(instruction_lines)),
            "input": "",
            "output": clean_text("".join(output_lines))
        })

    # 输出文件名：原文件名 + ".json"
    output_path = input_path + ".json"

    # 输出到 JSON 文件
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    # 自测：尝试加载生成的 JSON 文件
    try:
        with open(output_path, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        print(f"已生成并验证: {output_path}")
    except Exception as e:
        print(f"生成的 JSON 文件格式不符合要求: {e}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("用法: python script.py <输入文件路径>")
        sys.exit(1)
    parse_file(sys.argv[1])
