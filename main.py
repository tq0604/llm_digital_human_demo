from fastapi import FastAPI, HTTPException
import redis
from redis import Redis
from utils import clean_asr_text, digit_to_chs, cut_chat_history, mock_llm_response

app = FastAPI(title="数字人LLM对话服务")
# Redis初始化保留，但是代码里不调用读写，无Redis也能跑
redis_client = Redis(host="127.0.0.1", port=6379, db=0, decode_responses=True)


@app.post("/digital_chat")
def digital_chat(request_data: dict):
    user_id = request_data.get("user_id")
    voice_text = request_data.get("voice_text", "").strip()
    if not voice_text:
        raise HTTPException(status_code=400, detail="语音文本不能为空")

    # 1. ASR文本清洗
    clean_text = clean_asr_text(voice_text)
    cache_key = f"chat:{user_id}"

    # 临时屏蔽Redis读取，无Redis不会加载卡死
    raw_history = []
    # try:
    #     raw_history = redis_client.lrange(cache_key, 0, -1)
    # except (redis.RedisError, Exception) as e:
    #     raw_history = []

    chat_history = []
    for item in raw_history:
        role, length = item.split("|")
        chat_history.append((role, int(length)))

    # 追加当前对话，截断超长上下文
    chat_history.append(("user", len(clean_text)))
    chat_history = cut_chat_history(chat_history, max_length=120)

    # 拼接上下文送入大模型
    context_str = ""
    for role, _ in chat_history:
        context_str += f"{role}:{clean_text} "

    # 模拟LLM回复
    llm_raw_ans = mock_llm_response(context_str)
    # 文本转语音预处理
    tts_input = digit_to_chs(llm_raw_ans)

    # 屏蔽Redis写入，避免无Redis报错
    # redis_client.delete(cache_key)
    # for role, length in chat_history:
    #     redis_client.rpush(cache_key, f"{role}|{length}")

    return {
        "code": 200,
        "clean_text": clean_text,
        "llm_raw": llm_raw_ans,
        "tts_input": tts_input
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
