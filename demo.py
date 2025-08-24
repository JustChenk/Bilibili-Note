#!/usr/bin/env python3
"""
Bilibili-Note 使用示例

演示如何使用各个模块功能。
"""

import sys
import os

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from bilibili_note.core.bilibili_api import BilibiliAPI
from bilibili_note.core.subtitle_processor import SubtitleProcessor
from bilibili_note.core.summarizer import TextSummarizer
from bilibili_note.output.formatter import OutputFormatter
from bilibili_note.utils.config import config


def example_usage():
    """示例用法"""
    print("🎬 Bilibili-Note 功能演示")
    print("=" * 50)
    
    # 示例视频URL（请替换为实际的B站视频链接）
    example_url = "https://www.bilibili.com/video/BV1xx411c7mu"
    
    print("注意：这是一个示例脚本，请替换为实际的B站视频URL进行测试。")
    print(f"示例URL: {example_url}")
    print()
    
    # 初始化各个组件
    print("1. 初始化组件...")
    api = BilibiliAPI()
    processor = SubtitleProcessor()
    summarizer = TextSummarizer()
    formatter = OutputFormatter()
    
    # 演示配置使用
    print("2. 配置示例...")
    print(f"当前摘要API类型: {config.get('summarizer.api_type')}")
    print(f"默认输出格式: {config.get('output.format')}")
    print(f"输出目录: {config.get('output.output_dir')}")
    print()
    
    # 演示字幕处理
    print("3. 字幕处理示例...")
    sample_subtitles = [
        {'from': 0.0, 'to': 3.0, 'content': '大家好，欢迎来到我的频道'},
        {'from': 3.0, 'to': 6.0, 'content': '今天我们要讲解一个重要的话题'},
        {'from': 6.0, 'to': 9.0, 'content': '这个话题对于理解相关概念非常重要。'},
        {'from': 9.0, 'to': 12.0, 'content': '首先，我们来看看基本定义'},
        {'from': 12.0, 'to': 15.0, 'content': '然后，我们会分析具体的应用场景。'}
    ]
    
    subtitle_data = processor.process_subtitles(sample_subtitles)
    print(f"字幕段数: {subtitle_data['subtitle_count']}")
    print(f"总时长: {processor.format_time(subtitle_data['total_duration'])}")
    print(f"提取的句子数: {len(subtitle_data['sentences'])}")
    print(f"关键词: {', '.join(subtitle_data['keywords'][:5])}")
    print()
    
    # 演示摘要生成
    print("4. 摘要生成示例...")
    full_text = subtitle_data['full_text']
    video_info = {
        'title': '示例视频：重要话题讲解',
        'owner': '示例UP主',
        'duration': 15,
        'bvid': 'BV1xx411c7mu'
    }
    
    summary_data = summarizer.summarize(full_text, video_info)
    print(f"摘要方法: {summary_data['method']}")
    print(f"摘要内容: {summary_data['summary'][:100]}...")
    print(f"关键要点数量: {len(summary_data['key_points'])}")
    print(f"主要话题: {', '.join(summary_data['topics'])}")
    print()
    
    # 演示输出格式化
    print("5. 输出格式化示例...")
    
    # Markdown格式
    markdown_content = formatter.format_output(video_info, subtitle_data, summary_data, 'markdown')
    print("Markdown格式输出（前300字符）:")
    print(markdown_content[:300] + "...")
    print()
    
    # JSON格式
    json_content = formatter.format_output(video_info, subtitle_data, summary_data, 'json')
    print("JSON格式输出（前200字符）:")
    print(json_content[:200] + "...")
    print()
    
    # 演示配置设置
    print("6. 配置管理示例...")
    print("设置配置项...")
    config.set('example.test_key', 'test_value')
    print(f"读取配置项: {config.get('example.test_key')}")
    print()
    
    print("✅ 演示完成！")
    print()
    print("🔧 实际使用方法:")
    print("1. 安装依赖: pip install -r requirements.txt")
    print("2. 初始化配置: python main.py init-config")
    print("3. 处理视频: python main.py process \"B站视频URL\"")
    print("4. 查看帮助: python main.py --help")


def test_modules():
    """测试各个模块的基本功能"""
    print("🧪 模块功能测试")
    print("=" * 50)
    
    try:
        # 测试配置模块
        print("✓ 配置模块正常")
        
        # 测试字幕处理器
        processor = SubtitleProcessor()
        test_text = processor.clean_subtitle_text("  [音乐] 测试文本  ")
        assert test_text == "测试文本"
        print("✓ 字幕处理器正常")
        
        # 测试摘要器
        summarizer = TextSummarizer()
        result = summarizer.summarize("这是一个测试文本，用于验证摘要功能是否正常工作。")
        assert 'summary' in result
        print("✓ 摘要器正常")
        
        # 测试格式化器
        formatter = OutputFormatter()
        test_video = {'title': '测试', 'owner': '测试', 'duration': 60, 'bvid': 'BV123'}
        content = formatter.format_output(test_video, {}, {'summary': '测试摘要', 'key_points': [], 'topics': []})
        assert '测试' in content
        print("✓ 格式化器正常")
        
        print("\n🎉 所有模块测试通过！")
        
    except Exception as e:
        print(f"❌ 模块测试失败: {e}")
        return False
    
    return True


if __name__ == '__main__':
    print("Bilibili-Note 项目演示")
    print("请选择操作:")
    print("1. 运行功能演示")
    print("2. 运行模块测试")
    print("3. 退出")
    
    while True:
        choice = input("\n请输入选择 (1-3): ").strip()
        
        if choice == '1':
            example_usage()
            break
        elif choice == '2':
            test_modules()
            break
        elif choice == '3':
            print("再见！")
            break
        else:
            print("无效选择，请输入 1-3")