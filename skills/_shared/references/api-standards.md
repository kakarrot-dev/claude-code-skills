# API 调用规范

**版本**: v1.0
**更新日期**: 2026-03-27

---

## 一、通用原则

### 1.1 API Key 管理
- ✅ 使用环境变量存储
- ❌ 禁止硬编码在代码中
- ❌ 禁止提交到 Git

```python
# 正确方式
api_key = os.environ.get("POE_API_KEY", "")
if not api_key:
    raise ValueError("请设置环境变量 POE_API_KEY")

# 错误方式
api_key = "sk-xxxxx"  # ❌ 硬编码
```

### 1.2 重试机制
- 默认重试次数：3-8 次
- 重试间隔：指数退避或固定间隔
- 记录失败原因

```python
MAX_RETRIES = 8
RETRY_INTERVAL = 20  # 秒

for attempt in range(MAX_RETRIES):
    try:
        result = api_call()
        return result
    except Exception as e:
        if attempt < MAX_RETRIES - 1:
            await asyncio.sleep(RETRY_INTERVAL)
        else:
            raise
```

---

## 二、Poe API

### 2.1 使用共享封装
```python
from _shared.scripts.poe_api import PoeClient

client = PoeClient()
success, text = await client.generate_image(
    prompt="...",
    output_path=Path("output.png"),
)
```

### 2.2 模型选择
- **nano-banana-pro**: 默认推荐，摄影质感最佳
- 其他模型可在 `poe_api.py` 中配置

---

## 三、Whisper API

### 3.1 使用共享封装
```python
from _shared.scripts.whisper_api import WhisperClient

client = WhisperClient(model="base")
text = client.transcribe_video(
    video_path=Path("video.mp4"),
    language="zh",
)
```

### 3.2 模型选择
- **tiny**: 最快，准确度较低
- **base**: 平衡（推荐）
- **small/medium/large**: 更准确，更慢

---

## 四、速率限制

### 4.1 添加延迟
```python
import asyncio

# 批量调用时添加延迟
for item in items:
    result = await api_call(item)
    await asyncio.sleep(1)  # 1秒延迟
```

### 4.2 并发控制
```python
import asyncio

# 限制并发数
semaphore = asyncio.Semaphore(3)  # 最多3个并发

async def limited_call(item):
    async with semaphore:
        return await api_call(item)
```

---

## 五、错误处理

### 5.1 常见错误
- **401 Unauthorized**: API Key 无效
- **429 Too Many Requests**: 超过速率限制
- **500 Server Error**: 服务器错误

### 5.2 处理策略
```python
try:
    result = await api_call()
except AuthenticationError:
    print("API Key 无效，请检查环境变量")
except RateLimitError:
    print("超过速率限制，等待后重试")
    await asyncio.sleep(60)
except ServerError:
    print("服务器错误，稍后重试")
```
