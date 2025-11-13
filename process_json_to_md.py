import json
import re

def extract_date(date_str):
    """从日期字符串中提取日期部分"""
    if not date_str:
        return ""
    # 提取 YYYY-MM-DD HH:MM 格式
    match = re.search(r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2})', date_str)
    if match:
        return match.group(1)
    # 如果没有时间，只提取日期
    match = re.search(r'(\d{4}-\d{2}-\d{2})', date_str)
    if match:
        return match.group(1)
    return date_str.split('\n')[0].strip()

def clean_content(content):
    """清理内容，去除开头的标签符号"""
    if not content:
        return ""
    # 去除行首的 #标签 格式（可以匹配多个连续的标签）
    lines = content.split('\n')
    cleaned_lines = []
    for line in lines:
        # 去除行首的所有 #标签（包括多个连续的标签和空格）
        line = re.sub(r'^(#\w+\s*)+', '', line)
        # 去除行中的 #标签（如果整行只有标签）
        if re.match(r'^#\w+\s*$', line.strip()):
            continue
        if line.strip():
            cleaned_lines.append(line)
    return '\n'.join(cleaned_lines).strip()

def extract_tags(item):
    """提取所有标签"""
    tags = []
    # 从 tag 字段提取
    for key in sorted(item.keys()):
        if key == 'tag':
            tag_value = item.get(key, '')
            if tag_value and tag_value not in tags:
                tags.append(tag_value)
        elif key.startswith('tag (') and not key.startswith('tag href'):
            tag_value = item.get(key, '')
            if tag_value and tag_value not in tags:
                tags.append(tag_value)
    return tags

def extract_links(item):
    """提取相关链接（只保留链接，不包含图片和文件）"""
    links = []
    
    # 提取链接 (link-of-topic)
    link_keys = [k for k in item.keys() if k.startswith('link-of-topic') and 'href' in k]
    for href_key in link_keys:
        url = item.get(href_key, '')
        if url:
            # 找到对应的标题
            title_key = href_key.replace(' href', '')
            title = item.get(title_key, url)
            # 使用Markdown链接格式
            links.append(f"[{title}]({url})")
    
    return links

def process_item(item):
    """处理单个条目，转换为Markdown格式"""
    # 只处理 role 为 shadow 的条目
    if item.get('role') != 'shadow':
        return None
    
    parts = []
    
    # 1. 日期
    date_str = extract_date(item.get('date', ''))
    if date_str:
        parts.append(f"**日期**：{date_str}")
    
    # 2. 主要内容
    content = clean_content(item.get('content', ''))
    if content:
        parts.append(f"**主要内容**：\n\n{content}")
    
    # 3. 标签
    tags = extract_tags(item)
    if tags:
        parts.append(f"**标签**：{', '.join(tags)}")
    
    # 4. 相关资源（只保留链接）
    links = extract_links(item)
    if links:
        parts.append(f"**相关资源**：\n\n" + '\n'.join(links))
    
    return '\n\n'.join(parts) if parts else None

# 主处理流程
def main():
    input_file = 'data/shadow的实验室-sample-100.json'
    output_file = 'data/shadow的实验室-processed.md'
    
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    results = []
    for item in data:
        processed = process_item(item)
        if processed:
            results.append(processed)
    
    # 输出到Markdown文件
    with open(output_file, 'w', encoding='utf-8') as f:
        for i, result in enumerate(results):
            f.write(result)
            # 使用 --- 分割内容（最后一个不添加）
            if i < len(results) - 1:
                f.write('\n\n---\n\n')
    
    print(f"处理完成！共处理 {len(results)} 条 shadow 的条目")
    print(f"结果已保存到：{output_file}")

if __name__ == '__main__':
    main()

