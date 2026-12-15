# 测试指南

**版本**: v1.0
**更新日期**: 2026-03-27

---

## 一、测试原则

### 1.1 何时需要测试
- ✅ 创建新 skill
- ✅ 修改现有 skill
- ✅ 添加新脚本
- ✅ 重构代码

### 1.2 测试层级
1. **格式校验**: `make validate`
2. **功能测试**: 在 Claude Code 中实测
3. **脚本测试**: 单元测试（可选）

---

## 二、格式校验

### 2.1 使用 make validate

在仓库根目录运行，需要 Bash、Make 和 `jq`。GitHub Actions 也使用这条命令。

```bash
make validate
```

只校验单个技能时，传入它的目录。例如检查 `ai-paper-scout`。

```bash
./scripts/validate-skill.sh skills/ai-paper-scout
```

### 2.2 校验内容

`make validate` 检查 `skills/` 下的一级技能目录，跳过共享工具库 `_shared/`。每个技能需要非空的 `SKILL.md`，以及格式正确、含 `name` 和 `description` 的 `skill.json`。全部通过时会显示 `All skills validated successfully!`。

另行核对 `SKILL.md` 的 UTF-8 编码和 YAML frontmatter。检查 `name` 是否与目录名一致，`description` 是否准确说明用途和触发条件。子技能还需核对 `user-invocable: false`。

---

## 三、功能测试

### 3.1 测试流程

1. **创建符号链接**
   ```bash
   make link
   ```

2. **在 Claude Code 中测试**
   ```
   /<skill-name>
   ```

3. **验证输出**
   - 检查是否按预期执行
   - 验证输出格式正确
   - 确认文件生成位置正确

### 3.2 测试用例设计

**基本测试**：
- 正常输入
- 边界条件
- 错误输入

**示例**：
```
# image-prompt-generator 测试用例
1. 单张参考图
2. 多张参考图（3-5张）
3. 无参考图（纯文本）
4. 不存在的文件路径
```

---

## 四、脚本测试

### 4.1 单元测试（可选）

对于复杂脚本，可添加单元测试：

```python
# tests/test_file_utils.py
import pytest
from _shared.scripts.file_utils import detect_file_format

def test_detect_png():
    # 测试 PNG 格式检测
    pass

def test_detect_jpg():
    # 测试 JPG 格式检测
    pass
```

### 4.2 运行测试
```bash
pytest tests/
```

---

## 五、测试检查清单

发布前确保：

- [ ] 通过 `make validate`
- [ ] 在 Claude Code 中实测通过
- [ ] 测试了正常和异常情况
- [ ] 脚本有错误处理
- [ ] 输出符合预期格式
