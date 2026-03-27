# 错误处理模式

**版本**: v1.0
**更新日期**: 2026-03-27

---

## 一、基本原则

### 1.1 错误分类
- **预期错误**: 用户输入错误、文件不存在等
- **系统错误**: API 失败、网络问题等
- **编程错误**: Bug、逻辑错误等

### 1.2 处理策略
- 预期错误：友好提示，引导用户
- 系统错误：重试或降级
- 编程错误：记录日志，快速失败

---

## 二、Python 错误处理

### 2.1 基本模式
```python
try:
    result = risky_operation()
except SpecificError as e:
    # 处理特定错误
    print(f"错误：{e}")
    return None
except Exception as e:
    # 处理未知错误
    print(f"未知错误：{e}")
    raise
```

### 2.2 文件操作
```python
from pathlib import Path

def read_file(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"文件不存在：{path}")

    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        print(f"警告：文件编码错误，尝试其他编码")
        return path.read_text(encoding="gbk")
```

### 2.3 API 调用
```python
async def api_call_with_retry(url: str, max_retries: int = 3):
    for attempt in range(max_retries):
        try:
            response = await fetch(url)
            return response
        except TimeoutError:
            if attempt < max_retries - 1:
                await asyncio.sleep(2 ** attempt)
            else:
                raise
```

---

## 三、错误消息规范

### 3.1 清晰的错误提示
```python
# ✅ 好的错误消息
raise ValueError(
    f"无效的模型 '{model}'，"
    f"可用模型：{list(MODELS.keys())}"
)

# ❌ 不好的错误消息
raise ValueError("Invalid model")
```

### 3.2 包含上下文
```python
try:
    process_file(file_path)
except Exception as e:
    print(f"处理文件 {file_path} 时出错：{e}")
```

---

## 四、常见场景

### 4.1 依赖检查
```python
try:
    import required_lib
except ImportError:
    print("请安装依赖：pip install required_lib")
    sys.exit(1)
```

### 4.2 环境变量检查
```python
api_key = os.environ.get("API_KEY")
if not api_key:
    raise EnvironmentError(
        "未设置 API_KEY 环境变量\n"
        "请运行：export API_KEY=your_key"
    )
```

### 4.3 路径验证
```python
def validate_path(path: Path):
    if not path.exists():
        raise FileNotFoundError(f"路径不存在：{path}")
    if not path.is_file():
        raise ValueError(f"不是文件：{path}")
```
