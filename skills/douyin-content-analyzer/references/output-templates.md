# 输出模板

**版本**: v1.0
**更新日期**: 2026-03-27

---

## 转录文本格式

转录完成后，文本将传递给 `obsidian-knowledge-writer` skill 生成知识库文档。

**传递内容**：
- 视频文件名
- 作者名（可选）
- 转录文本
- 视频时长

---

## 委托给 obsidian-knowledge-writer

```
/obsidian-knowledge-writer

来源：抖音视频 - {文件名}
作者：{作者名}

{转录文本}
```

由 `obsidian-knowledge-writer` 负责：
- AI 深度分析
- 生成 Obsidian 格式文档
- 智能分类和标签
- 保存到 OneDrive 知识库
