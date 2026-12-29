import re
import sys
import json
import copy
from typing import Tuple, Optional

def is_json_task(instruction: str) -> bool:
    """判断是否为要求输出 JSON 的任务"""
    json_keywords = [
        "仅输出一个 JSON 对象",
        "不要输出任何多余文字",
        "除 JSON 以外不要输出",
        "输出必须是紧凑 JSON",
        "可被 json.loads 解析",
        "只输出最终 JSON",
        "你是一个专业的系统运维专家,当前性能指标未达到预期，请你基于以下调优思路、当前环境的配置信息、可调整参数，选出可调整参数值。",
        "你是一个专业的系统运维专家,当前性能指标未达到预期，请你基于以下分析报告、当前环境的配置信息、可调整参数，选出可调整参数值。",
        "请在“心中完成推理”，只输出最终 JSON；除 JSON 以外不要输出任何文字、代码块或注释。"
    ]
    return any(kw in instruction for kw in json_keywords)

def clean_json_output(output: str) -> str:
    """将 output 标准化为 Qwen3 风格的纯净 JSON 字符串"""
    if not output:
        return "{}"

    # 尝试修复常见问题
    s = output.strip()

    # 移除可能的 Markdown 代码块
    s = re.sub(r'^```(?:json)?\s*', '', s)
    s = re.sub(r'\s*```$', '', s)

    # 移除行首/尾空格、注释（简单处理）
    lines = []
    for line in s.splitlines():
        line = line.strip()
        if line.startswith("//") or line.startswith("#"):
            continue
        lines.append(line)
    s = "".join(lines)

    # 尝试解析并重新序列化（确保合法）
    try:
        obj = json.loads(s)
        return json.dumps(obj, ensure_ascii=False, separators=(',', ':'))  # 紧凑格式
    except json.JSONDecodeError:
        # 如果无法解析，保留原样（或返回空）
        # 可选：记录日志或标记为 bad sample
        return s  # 或 return "{}"

def clean_natural_output(output: str) -> str:
    """标准化自然语言输出（保留结构，去除多余空行/空格）"""
    if not output:
        return ""
    lines = [line.rstrip() for line in output.splitlines()]
    # 移除首尾空行
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)

def extract_instruction_and_input(instruction_text: str) -> Tuple[str, str]:
    # 同前一版本（略，此处复用逻辑）
    text = instruction_text.strip()
    split_patterns = [
        r"当前环境配置信息：",
        r"历史调优信息",
        r"调优思路：",
        r"可调整参数全集",
        r"严格规则（务必遵守）：",
        r"输出格式（必须严格遵守）：",
        r"# CONTEXT #",
        r"本次性能优化的目标为：",
        r"性能分析报告：",
        r"你可以分析的参数有：",
        r"以下内容是linux系统中磁盘相关的性能信息:",
        r"基于采集的系统指标, 磁盘初步的性能分析报告如下:",
    ]
    earliest_pos = len(text)
    for pattern in split_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match and match.start() < earliest_pos:
            earliest_pos = match.start()
    if earliest_pos == len(text):
        return text, ""
    generic_instr = text[:earliest_pos].strip()
    context_input = text[earliest_pos:].strip()
    lines = generic_instr.splitlines()
    cleaned_lines = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if any(kw in line for kw in [
            "你是", "你是一个", "请", "输出", "仅输出", "不要", "必须", "严格", "JSON", "格式"
        ]):
            cleaned_lines.append(line)
    clean_instr = " ".join(cleaned_lines).strip()
    if not clean_instr:
        clean_instr = "请根据提供的系统性能信息完成任务。"
    json_hints = ["仅输出一个 JSON 对象", "不要输出任何多余文字"]
    has_json_hint = any(hint in text for hint in json_hints)
    if has_json_hint and "JSON" not in clean_instr:
        clean_instr += " 仅输出一个合法的 JSON 对象，不要包含任何解释、Markdown 或额外文本。"
    return clean_instr, context_input

def process_sample(sample: dict, augment: bool = True) -> list:
    """
    处理单个样本，返回 1 或 2 个标准化样本
    - 始终返回 1 个 cleaned 样本
    - 若 augment=True 且为 JSON 任务，可尝试生成“更严格”的副本（可选）
    """
    old_instr = sample.get("instruction", "").strip()
    output = sample.get("output", "")
    old_input = sample.get("input", "")

    if old_input:
        old_instr = old_instr + "\n\n" + old_input

    # instr, inp = extract_instruction_and_input(old_instr)
    instr = old_instr
    inp = old_input
    is_json = is_json_task(instr)

    if is_json:
        cleaned_output = clean_json_output(output)
    else:
        cleaned_output = clean_natural_output(output)

    base_sample = {
        "instruction": instr,
        "input": inp,
        "output": cleaned_output
    }

    extra_samples = []
    if augment and is_json:
        strict_instr = "你是专业的系统运维专家。请严格遵循以下规则：仅输出一个可被 json.loads 直接解析的 JSON 对象，不要包含任何解释、注释、Markdown 代码块或额外文本。"
        extra_samples.append({
            "instruction": strict_instr,
            "input": instr + inp,
            "output": cleaned_output
        })

    return [base_sample] + extra_samples

def standardize_dataset(input_file: str, output_file: str, augment_ratio: float = 0.15):
    """
    augment_ratio: 控制多少比例的 JSON 样本会生成强化副本（0.0~1.0）
    """
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    new_data = []
    json_count = 0
    augmented_count = 0

    for i, sample in enumerate(data):
        is_json = is_json_task(sample.get("instruction", ""))
        if is_json:
            json_count += 1

        # 决定是否 augment
        do_augment = is_json and (augmented_count / max(json_count, 1) < augment_ratio)

        samples = process_sample(sample, augment=do_augment)
        new_data.extend(samples)

        if len(samples) > 1:
            augmented_count += 1

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(new_data, f, ensure_ascii=False, indent=2)

    print(f"\n处理完成！")
    print(f"原始样本数: {len(data)}")
    print(f"新样本数: {len(new_data)}")
    print(f"JSON 任务数: {json_count}")
    print(f"增强样本数: {augmented_count}")
    print(f"输出文件: {output_file}")

# ================================
if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("用法: python script.py <输入JSON文件>")
        sys.exit(1)

    INPUT_JSON = sys.argv[1]
    OUTPUT_JSON = "standard_" + INPUT_JSON
    standardize_dataset(
        input_file=INPUT_JSON,
        output_file=OUTPUT_JSON,
        augment_ratio=0.15  # 15% 的 JSON 样本生成强化副本
    )
