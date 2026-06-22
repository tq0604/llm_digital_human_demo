import re

# ASR语音文本清洗函数
def clean_asr_text(text: str) -> str:
    # 去除多余空格、特殊符号
    text = re.sub(r"\s+", "", text)
    text = re.sub(r"[^\u4e00-\u9fa50-9a-zA-Z，。？！]", "", text)
    return text

# 数字转中文（TTS语音合成预处理）
def digit_to_chs(text: str) -> str:
    digit_map = {
        "0": "零", "1": "一", "2": "二", "3": "三", "4": "四",
        "5": "五", "6": "六", "7": "七", "8": "八", "9": "九"
    }
    for num, cn in digit_map.items():
        text = text.replace(num, cn)
    return text

# 上下文截断，控制总长度
def cut_chat_history(history: list, max_length: int = 120) -> list:
    total = sum(length for _, length in history)
    while total > max_length and len(history) > 1:
        remove_len = history.pop(0)[1]
        total -= remove_len
    return history

# 模拟大模型返回结果
def mock_llm_response(context: str) -> str:
    return "好的，明天8点我有空，我们可以准时见面。"
