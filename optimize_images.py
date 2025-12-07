#!/usr/bin/env python3
"""
图片压缩优化脚本
功能：
1. 压缩JPG/PNG图片（减少60-80%体积）
2. 生成WebP格式（更小的体积）
3. 保留原图备份
"""

import os
from pathlib import Path
from PIL import Image
import sys

# 配置
IMG_DIR = Path("img")
BACKUP_DIR = IMG_DIR / "originals_backup"
QUALITY_JPG = 85  # JPG质量 (0-100)
QUALITY_PNG = 85  # PNG质量
QUALITY_WEBP = 80  # WebP质量
MAX_WIDTH = 1920  # 最大宽度（超过则缩放）
MAX_HEIGHT = 1920  # 最大高度

# 需要压缩的文件扩展名
EXTENSIONS = {'.jpg', '.jpeg', '.png'}

def get_file_size_mb(file_path):
    """获取文件大小（MB）"""
    return file_path.stat().st_size / (1024 * 1024)

def optimize_image(img_path):
    """优化单张图片"""
    try:
        # 打开图片
        img = Image.open(img_path)

        # 获取原始信息
        original_size = get_file_size_mb(img_path)
        original_format = img.format
        width, height = img.size

        print(f"\n处理: {img_path.name}")
        print(f"  原始大小: {original_size:.2f} MB")
        print(f"  原始尺寸: {width}x{height}")

        # 如果图片过大，按比例缩放
        if width > MAX_WIDTH or height > MAX_HEIGHT:
            ratio = min(MAX_WIDTH / width, MAX_HEIGHT / height)
            new_width = int(width * ratio)
            new_height = int(height * ratio)
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            print(f"  缩放至: {new_width}x{new_height}")

        # 转换RGBA到RGB（WebP不支持透明PNG）
        if img.mode == 'RGBA':
            # 创建白色背景
            background = Image.new('RGB', img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[3])  # 使用alpha通道作为mask
            img = background
        elif img.mode != 'RGB':
            img = img.convert('RGB')

        # 保存压缩后的图片（覆盖原图）
        if img_path.suffix.lower() in {'.jpg', '.jpeg'}:
            img.save(img_path, 'JPEG', quality=QUALITY_JPG, optimize=True)
        elif img_path.suffix.lower() == '.png':
            img.save(img_path, 'PNG', optimize=True, compress_level=9)

        compressed_size = get_file_size_mb(img_path)

        # 生成WebP版本
        webp_path = img_path.with_suffix('.webp')
        img.save(webp_path, 'WEBP', quality=QUALITY_WEBP, method=6)
        webp_size = get_file_size_mb(webp_path)

        # 计算压缩率
        reduction = (1 - compressed_size / original_size) * 100
        webp_reduction = (1 - webp_size / original_size) * 100

        print(f"  ✓ 压缩后: {compressed_size:.2f} MB (减少 {reduction:.1f}%)")
        print(f"  ✓ WebP版: {webp_size:.2f} MB (减少 {webp_reduction:.1f}%)")

        return {
            'original': original_size,
            'compressed': compressed_size,
            'webp': webp_size
        }

    except Exception as e:
        print(f"  ✗ 错误: {str(e)}")
        return None

def backup_images():
    """备份原始图片"""
    if not BACKUP_DIR.exists():
        BACKUP_DIR.mkdir(parents=True)
        print(f"创建备份目录: {BACKUP_DIR}")

    backup_count = 0
    for img_path in IMG_DIR.glob('*'):
        if img_path.suffix.lower() in EXTENSIONS:
            backup_path = BACKUP_DIR / img_path.name
            if not backup_path.exists():
                import shutil
                shutil.copy2(img_path, backup_path)
                backup_count += 1

    if backup_count > 0:
        print(f"✓ 已备份 {backup_count} 张原始图片到 {BACKUP_DIR}")
    else:
        print("✓ 所有图片已有备份")

def main():
    print("=" * 60)
    print("蜂鸟创新工作室 - 图片压缩优化工具")
    print("=" * 60)

    if not IMG_DIR.exists():
        print(f"错误: 找不到图片目录 {IMG_DIR}")
        sys.exit(1)

    # 获取所有需要处理的图片
    images = [p for p in IMG_DIR.glob('*') if p.suffix.lower() in EXTENSIONS]

    if not images:
        print(f"在 {IMG_DIR} 中没有找到图片文件")
        sys.exit(0)

    print(f"\n找到 {len(images)} 张图片待处理\n")

    # 询问是否备份
    response = input("是否先备份原始图片? (y/n，默认y): ").strip().lower()
    if response != 'n':
        backup_images()

    print("\n开始压缩优化...")

    # 统计数据
    total_original = 0
    total_compressed = 0
    total_webp = 0
    success_count = 0

    # 处理每张图片
    for img_path in images:
        result = optimize_image(img_path)
        if result:
            total_original += result['original']
            total_compressed += result['compressed']
            total_webp += result['webp']
            success_count += 1

    # 打印总结
    print("\n" + "=" * 60)
    print("压缩完成！")
    print("=" * 60)
    print(f"成功处理: {success_count}/{len(images)} 张图片")
    print(f"\n原始总大小: {total_original:.2f} MB")
    print(f"压缩后总大小: {total_compressed:.2f} MB (减少 {(1-total_compressed/total_original)*100:.1f}%)")
    print(f"WebP总大小: {total_webp:.2f} MB (减少 {(1-total_webp/total_original)*100:.1f}%)")
    print(f"\n节省空间: {total_original - total_compressed:.2f} MB")

    print("\n注意事项：")
    print("1. 原始图片已备份到 img/originals_backup/")
    print("2. WebP图片已生成，可配合<picture>标签使用")
    print("3. 如需恢复原图，从备份文件夹复制回来即可")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n操作已取消")
        sys.exit(0)
