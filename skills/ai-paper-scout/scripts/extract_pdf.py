import fitz  # PyMuPDF
import requests
from pathlib import Path
import time

def download_pdf(url, output_path, max_retries=3):
    """下载 PDF 文件（带重试）"""
    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=60, stream=True)
            response.raise_for_status()

            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            return output_path
        except Exception as e:
            if attempt == max_retries - 1:
                raise e
            time.sleep(2)

    return output_path

def extract_text_from_pdf(pdf_path, max_pages=None):
    """从 PDF 提取文本"""
    doc = fitz.open(pdf_path)
    text_parts = []

    pages_to_read = min(len(doc), max_pages) if max_pages else len(doc)

    for page_num in range(pages_to_read):
        page = doc[page_num]
        text_parts.append(page.get_text())

    doc.close()
    return '\n\n'.join(text_parts)

def validate_fulltext(fulltext, min_length=1000):
    """验证正文完整性

    Returns:
        (bool, str): (是否通过, 原因)
    """
    if not fulltext:
        return False, "下载失败"

    if len(fulltext) < min_length:
        return False, f"正文过短({len(fulltext)}字)"

    # 检查乱码率
    ascii_ratio = sum(c.isascii() for c in fulltext) / len(fulltext)
    if ascii_ratio < 0.5:
        return False, "疑似乱码"

    return True, "验证通过"


def get_paper_fulltext(paper, cache_dir='./cache/pdfs', max_pages=None):
    """获取论文完整文本（下载+提取）"""
    pdf_url = paper.get('pdf_url')
    if not pdf_url:
        return None

    cache_path = Path(cache_dir)
    cache_path.mkdir(parents=True, exist_ok=True)

    arxiv_id = paper.get('arxiv_id', 'unknown')
    pdf_file = cache_path / f"{arxiv_id}.pdf"

    # 下载 PDF
    if not pdf_file.exists():
        try:
            download_pdf(pdf_url, pdf_file)
        except Exception as e:
            print(f"  ⚠️  PDF 下载失败: {e}")
            return None

    # 提取文本
    try:
        fulltext = extract_text_from_pdf(pdf_file, max_pages=max_pages)
        return fulltext
    except Exception as e:
        print(f"  ⚠️  PDF 解析失败: {e}")
        return None
