---
name: style-dna-builder:scan
description: 扫描 inbox 目录图片并通过 MD5 哈希去重，输出待分析图片列表。由主入口路由调用。
user-invocable: false
---

# 扫描去重（Scan）

## 职责

扫描 inbox 目录，计算所有图片的 MD5 哈希，执行两级去重（inbox 内部 + 已处理图片），输出去重后的待分析图片路径列表。

**知识库路径：** `/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库/AI图像参考库/`

## 输入

由主 skill 调用，无需用户输入。

## 执行流程

### 1. 扫描 inbox

```bash
find "{知识库路径}/inbox/" \
  -type f \( -iname "*.jpg" -o -iname "*.jpeg" -o -iname "*.png" -o -iname "*.webp" \) \
  -exec md5 {} \;
```

记录每张图的文件路径和 MD5 哈希。

### 2. inbox 内部去重

对比所有哈希值，找到重复项：
- 保留文件名字典序最小的一张
- 删除其余：`rm "{重复文件路径}"`

### 3. 与已处理图片去重

计算 `clusters/*/ref/` 中所有图片的 MD5：
```bash
find "{知识库路径}/clusters/" -path "*/ref/*" \
  -type f \( -iname "*.jpg" -o -iname "*.jpeg" -o -iname "*.png" -o -iname "*.webp" \) \
  -exec md5 {} \;
```

inbox 中哈希已存在于 clusters/ 的 → 删除：`rm "{重复文件路径}"`

## 输出

返回给主 skill 的结构化数据：

```
扫描结果：
- inbox 原始数量：X 张
- inbox 内部重复：Y 张（已删除）
- 与已处理重复：Z 张（已删除）
- 待分析图片：W 张
- 图片列表：
  1. /path/to/image1.jpg (MD5: abc123)
  2. /path/to/image2.png (MD5: def456)
  ...
```
