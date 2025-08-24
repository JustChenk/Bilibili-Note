#!/usr/bin/env python3
"""
Bilibili-Note 主程序

B站视频字幕摘要总结工具的命令行界面。
"""

import click
import os
import sys
from typing import Optional
from colorama import init, Fore, Style
from tqdm import tqdm

# 初始化colorama，支持Windows控制台颜色
init()

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bilibili_note.core.bilibili_api import BilibiliAPI
from bilibili_note.core.subtitle_processor import SubtitleProcessor
from bilibili_note.core.summarizer import TextSummarizer
from bilibili_note.output.formatter import OutputFormatter
from bilibili_note.utils.config import config


class BilibiliNote:
    """B站视频字幕摘要工具主类"""
    
    def __init__(self):
        """初始化工具"""
        self.api = BilibiliAPI()
        self.processor = SubtitleProcessor()
        self.summarizer = TextSummarizer()
        self.formatter = OutputFormatter()
    
    def process_video(self, url: str, output_format: Optional[str] = None, language: Optional[str] = None, save_file: bool = True) -> Optional[str]:
        """
        处理单个视频
        
        Args:
            url: 视频URL
            output_format: 输出格式
            language: 字幕语言
            save_file: 是否保存到文件
            
        Returns:
            输出文件路径（如果保存）或内容（如果不保存）
        """
        try:
            # 步骤1：获取视频信息和字幕
            click.echo(f"{Fore.BLUE}📥 正在获取视频信息...{Style.RESET_ALL}")
            result = self.api.get_video_subtitles(url, language)
            
            if not result:
                click.echo(f"{Fore.RED}❌ 无法获取视频信息{Style.RESET_ALL}")
                return None
            
            video_info, raw_subtitles = result
            
            if not raw_subtitles:
                click.echo(f"{Fore.YELLOW}⚠️  该视频没有可用的字幕{Style.RESET_ALL}")
                # 仍然生成基本信息输出
                subtitle_data = {}
                summary_data = {'summary': '该视频没有可用的字幕，无法生成摘要。', 'key_points': [], 'topics': [], 'method': 'none'}
            else:
                # 步骤2：处理字幕
                click.echo(f"{Fore.BLUE}🔧 正在处理字幕数据...{Style.RESET_ALL}")
                subtitle_data = self.processor.process_subtitles(raw_subtitles)
                
                # 步骤3：生成摘要
                click.echo(f"{Fore.BLUE}🤖 正在生成摘要...{Style.RESET_ALL}")
                summary_data = self.summarizer.summarize(subtitle_data.get('full_text', ''), video_info)
            
            # 步骤4：格式化输出
            click.echo(f"{Fore.BLUE}📝 正在格式化输出...{Style.RESET_ALL}")
            content = self.formatter.format_output(video_info, subtitle_data, summary_data, output_format)
            
            if save_file:
                # 保存到文件
                filepath = self.formatter.save_output(content, video_info, output_format)
                click.echo(f"{Fore.GREEN}✅ 处理完成！输出文件: {filepath}{Style.RESET_ALL}")
                return filepath
            else:
                return content
                
        except Exception as e:
            click.echo(f"{Fore.RED}❌ 处理失败: {str(e)}{Style.RESET_ALL}")
            return None
    
    def process_batch(self, urls: list, output_format: Optional[str] = None, language: Optional[str] = None) -> Optional[str]:
        """
        批量处理视频
        
        Args:
            urls: 视频URL列表
            output_format: 输出格式
            language: 字幕语言
            
        Returns:
            批量输出文件路径
        """
        results = []
        
        with tqdm(total=len(urls), desc="处理视频", unit="个") as pbar:
            for url in urls:
                try:
                    result = self.api.get_video_subtitles(url, language)
                    if result:
                        video_info, raw_subtitles = result
                        subtitle_data = self.processor.process_subtitles(raw_subtitles) if raw_subtitles else {}
                        summary_data = self.summarizer.summarize(subtitle_data.get('full_text', ''), video_info)
                        
                        results.append({
                            'video_info': video_info,
                            'subtitle_data': subtitle_data,
                            'summary_data': summary_data
                        })
                    
                    pbar.update(1)
                    
                except Exception as e:
                    click.echo(f"{Fore.YELLOW}⚠️  跳过处理失败的视频: {url} ({str(e)}){Style.RESET_ALL}")
                    pbar.update(1)
                    continue
        
        if results:
            filepath = self.formatter.create_batch_output(results, output_format)
            click.echo(f"{Fore.GREEN}✅ 批量处理完成！输出文件: {filepath}{Style.RESET_ALL}")
            return filepath
        else:
            click.echo(f"{Fore.RED}❌ 没有成功处理任何视频{Style.RESET_ALL}")
            return None


@click.group()
@click.version_option(version="1.0.0", prog_name="Bilibili-Note")
def cli():
    """
    Bilibili-Note - B站视频字幕摘要总结工具
    
    一个用于获取B站视频字幕并生成摘要的命令行工具。
    """
    pass


@cli.command()
@click.argument('url')
@click.option('--format', '-f', type=click.Choice(['markdown', 'txt', 'json'], case_sensitive=False), 
              default=None, help='输出格式 (默认: markdown)')
@click.option('--language', '-l', default=None, help='字幕语言代码 (如: zh-CN)')
@click.option('--output', '-o', default=None, help='输出文件路径')
@click.option('--no-save', is_flag=True, help='不保存文件，直接输出到控制台')
def process(url, format, language, output, no_save):
    """
    处理单个B站视频
    
    URL: B站视频链接
    """
    click.echo(f"{Fore.CYAN}🎬 Bilibili-Note - 视频处理工具{Style.RESET_ALL}")
    click.echo(f"📹 视频链接: {url}")
    
    tool = BilibiliNote()
    
    if no_save:
        # 直接输出到控制台
        content = tool.process_video(url, format, language, save_file=False)
        if content:
            click.echo("\n" + "=" * 60)
            click.echo(content)
        else:
            sys.exit(1)
    else:
        # 保存到文件
        result = tool.process_video(url, format, language, save_file=True)
        if not result:
            sys.exit(1)


@cli.command()
@click.argument('file')
@click.option('--format', '-f', type=click.Choice(['markdown', 'txt', 'json'], case_sensitive=False),
              default=None, help='输出格式 (默认: markdown)')
@click.option('--language', '-l', default=None, help='字幕语言代码 (如: zh-CN)')
def batch(file, format, language):
    """
    批量处理B站视频
    
    FILE: 包含视频链接的文本文件（每行一个链接）
    """
    if not os.path.exists(file):
        click.echo(f"{Fore.RED}❌ 文件不存在: {file}{Style.RESET_ALL}")
        sys.exit(1)
    
    # 读取URL列表
    urls = []
    with open(file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                urls.append(line)
    
    if not urls:
        click.echo(f"{Fore.RED}❌ 文件中没有找到有效的视频链接{Style.RESET_ALL}")
        sys.exit(1)
    
    click.echo(f"{Fore.CYAN}🎬 Bilibili-Note - 批量处理工具{Style.RESET_ALL}")
    click.echo(f"📁 输入文件: {file}")
    click.echo(f"📊 视频数量: {len(urls)}")
    
    tool = BilibiliNote()
    result = tool.process_batch(urls, format, language)
    
    if not result:
        sys.exit(1)


@cli.command()
@click.option('--api-type', type=click.Choice(['local', 'openai', 'azure'], case_sensitive=False),
              help='摘要API类型')
@click.option('--openai-key', help='OpenAI API密钥')
@click.option('--model', help='使用的模型名称')
@click.option('--output-format', type=click.Choice(['markdown', 'txt', 'json'], case_sensitive=False),
              help='默认输出格式')
@click.option('--output-dir', help='输出目录')
def config_set(api_type, openai_key, model, output_format, output_dir):
    """
    配置工具设置
    """
    click.echo(f"{Fore.CYAN}⚙️  配置工具设置{Style.RESET_ALL}")
    
    changed = False
    
    if api_type:
        config.set('summarizer.api_type', api_type)
        click.echo(f"✅ 摘要API类型设置为: {api_type}")
        changed = True
    
    if openai_key:
        config.set('summarizer.openai_api_key', openai_key)
        click.echo("✅ OpenAI API密钥已设置")
        changed = True
    
    if model:
        config.set('summarizer.model', model)
        click.echo(f"✅ 模型设置为: {model}")
        changed = True
    
    if output_format:
        config.set('output.format', output_format)
        click.echo(f"✅ 默认输出格式设置为: {output_format}")
        changed = True
    
    if output_dir:
        config.set('output.output_dir', output_dir)
        click.echo(f"✅ 输出目录设置为: {output_dir}")
        changed = True
    
    if changed:
        config.save()
        click.echo(f"{Fore.GREEN}💾 配置已保存{Style.RESET_ALL}")
    else:
        click.echo(f"{Fore.YELLOW}ℹ️  没有修改任何配置{Style.RESET_ALL}")


@cli.command()
def config_show():
    """
    显示当前配置
    """
    click.echo(f"{Fore.CYAN}⚙️  当前配置{Style.RESET_ALL}")
    click.echo("-" * 40)
    
    # 摘要配置
    click.echo(f"摘要API类型: {config.get('summarizer.api_type', 'local')}")
    click.echo(f"使用模型: {config.get('summarizer.model', 'gpt-3.5-turbo')}")
    
    api_key = config.get('summarizer.openai_api_key', '')
    if api_key:
        click.echo(f"OpenAI密钥: {'*' * 8}{api_key[-4:] if len(api_key) > 4 else '****'}")
    else:
        click.echo("OpenAI密钥: 未设置")
    
    # 输出配置
    click.echo(f"默认输出格式: {config.get('output.format', 'markdown')}")
    click.echo(f"输出目录: {config.get('output.output_dir', 'output')}")
    click.echo(f"包含时间戳: {config.get('output.include_timestamp', True)}")


@cli.command()
def init_config():
    """
    初始化配置文件
    """
    click.echo(f"{Fore.CYAN}🔧 初始化配置文件{Style.RESET_ALL}")
    
    config.create_default_config()
    
    click.echo(f"{Fore.GREEN}✅ 默认配置文件已创建: config.yaml{Style.RESET_ALL}")
    click.echo("你可以编辑该文件来自定义设置，或使用 'bilibili-note config-set' 命令进行配置。")


if __name__ == '__main__':
    cli()