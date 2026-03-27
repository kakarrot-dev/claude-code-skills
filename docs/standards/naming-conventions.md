# 命名规范

**版本**: v1.0
**更新日期**: 2026-03-27

---

## 一、Skill 命名

### 1.1 主 Skill
- **格式**: `lowercase-with-hyphens`
- **长度**: 2-4 个单词
- **语义**: 清晰表达功能

**示例**：
```
✅ image-prompt-generator
✅ daily-report
✅ obsidian-knowledge-writer

❌ ImagePromptGenerator  (驼峰命名)
❌ img-gen              (缩写不清晰)
❌ my-awesome-super-cool-skill  (过长)
```

### 1.2 子 Skill
- **格式**: `parent:sub`
- **sub 部分**: 动词或名词

**示例**：
```
✅ xiaohongshu-replicator:plan
✅ xiaohongshu-replicator:generate
✅ daily-report:daily

❌ xiaohongshu-replicator-plan  (应该用冒号)
❌ xiaohongshu-replicator:Plan  (大写)
```

---

## 二、文件命名

### 2.1 Python 脚本
- **格式**: `snake_case.py`
- **动词开头**: 表示动作

**示例**：
```
✅ generate_image.py
✅ parse_commits.py
✅ file_utils.py

❌ GenerateImage.py  (驼峰)
❌ generate-image.py (连字符)
```

### 2.2 Markdown 文档
- **格式**: `kebab-case.md`

**示例**：
```
✅ api-guide.md
✅ skill-structure-guide.md
✅ cursor-mechanism.md

❌ API_Guide.md
❌ api_guide.md
```

### 2.3 配置文件
- **格式**: `kebab-case.json` 或 `snake_case.json`

**示例**：
```
✅ project-config.json
✅ scene_objects.json
✅ eval_metadata.json
```

---

## 三、目录命名

### 3.1 Skill 目录
- **格式**: 与 skill name 一致
- **位置**: `skills/<skill-name>/`

### 3.2 子目录
- **格式**: `lowercase` 或 `kebab-case`

**标准子目录**：
```
references/
scripts/
memory/
assets/
```

---

## 四、变量和函数命名

### 4.1 Python
```python
# 函数：snake_case
def generate_image():
    pass

# 类：PascalCase
class PoeClient:
    pass

# 常量：UPPER_SNAKE_CASE
MAX_RETRIES = 8

# 变量：snake_case
output_path = Path("...")
```

### 4.2 JavaScript/TypeScript
```javascript
// 函数：camelCase
function generateImage() {}

// 类：PascalCase
class PoeClient {}

// 常量：UPPER_SNAKE_CASE
const MAX_RETRIES = 8;

// 变量：camelCase
const outputPath = "...";
```

---

## 五、特殊命名约定

### 5.1 临时文件
```
temp_<timestamp>.json
tmp_<random>.txt
```

### 5.2 备份文件
```
<original-name>.backup
<original-name>.bak
<original-name>.old
```

### 5.3 测试文件
```
test_<module>.py
<module>_test.py
```

---

## 六、命名检查清单

创建新文件时检查：

- [ ] Skill 名称使用 kebab-case
- [ ] Python 脚本使用 snake_case
- [ ] Markdown 文档使用 kebab-case
- [ ] 目录名称小写
- [ ] 子 skill 使用冒号分隔
- [ ] 名称语义清晰，无缩写
