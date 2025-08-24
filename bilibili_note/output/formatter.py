"""
输出格式化模块

负责将处理后的视频信息和摘要格式化为不同的输出格式。
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from ..utils.config import config


class OutputFormatter:
    """输出格式化器"""
    
    def __init__(self):
        """初始化格式化器"""
        self.output_dir = config.get('output.output_dir', 'output')
        self.include_timestamp = config.get('output.include_timestamp', True)
        
        # 确保输出目录存在
        os.makedirs(self.output_dir, exist_ok=True)
    
    def format_output(self, video_info: Dict, subtitle_data: Dict, summary_data: Dict, format_type: Optional[str] = None) -> str:
        """
        格式化输出
        
        Args:
            video_info: 视频信息
            subtitle_data: 字幕数据
            summary_data: 摘要数据
            format_type: 输出格式类型
            
        Returns:
            格式化后的内容
        """
        if format_type is None:
            format_type = config.get('output.format', 'markdown')
        
        if format_type.lower() == 'markdown':
            return self._format_markdown(video_info, subtitle_data, summary_data)
        elif format_type.lower() == 'txt':
            return self._format_txt(video_info, subtitle_data, summary_data)
        elif format_type.lower() == 'json':
            return self._format_json(video_info, subtitle_data, summary_data)
        else:
            raise ValueError(f"不支持的输出格式: {format_type}")
    
    def save_output(self, content: str, video_info: Dict, format_type: Optional[str] = None) -> str:
        """
        保存输出到文件
        
        Args:
            content: 要保存的内容
            video_info: 视频信息
            format_type: 输出格式
            
        Returns:
            保存的文件路径
        """
        if format_type is None:
            format_type = config.get('output.format', 'markdown')
        
        # 生成文件名
        filename = self._generate_filename(video_info, format_type)
        filepath = os.path.join(self.output_dir, filename)
        
        # 保存文件
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath
    
    def _format_markdown(self, video_info: Dict, subtitle_data: Dict, summary_data: Dict) -> str:
        """
        格式化为Markdown格式
        
        Args:
            video_info: 视频信息
            subtitle_data: 字幕数据
            summary_data: 摘要数据
            
        Returns:
            Markdown格式的内容
        """
        lines = []
        
        # 标题
        title = video_info.get('title', '未知视频')
        lines.append(f"# {title}")
        lines.append("")
        
        # 视频信息
        lines.append("## 视频信息")
        lines.append("")
        lines.append(f"- **标题**: {title}")
        lines.append(f"- **作者**: {video_info.get('owner', '未知')}")
        lines.append(f"- **时长**: {self._format_duration(video_info.get('duration', 0))}")
        lines.append(f"- **BV号**: {video_info.get('bvid', '未知')}")
        
        if video_info.get('desc'):
            lines.append(f"- **简介**: {video_info['desc'][:200]}{'...' if len(video_info['desc']) > 200 else ''}")
        
        lines.append("")
        
        # 摘要
        if summary_data.get('summary'):
            lines.append("## 内容摘要")
            lines.append("")
            lines.append(summary_data['summary'])
            lines.append("")
        
        # 关键要点
        if summary_data.get('key_points'):
            lines.append("## 关键要点")
            lines.append("")
            for i, point in enumerate(summary_data['key_points'], 1):
                lines.append(f"{i}. {point}")
            lines.append("")
        
        # 主要话题
        if summary_data.get('topics'):
            lines.append("## 主要话题")
            lines.append("")
            topics_str = " | ".join([f"`{topic}`" for topic in summary_data['topics']])
            lines.append(topics_str)
            lines.append("")
        
        # 字幕统计
        if subtitle_data:
            lines.append("## 字幕统计")
            lines.append("")
            lines.append(f"- **总时长**: {self._format_duration(subtitle_data.get('total_duration', 0))}")
            lines.append(f"- **字幕段数**: {subtitle_data.get('subtitle_count', 0)}")
            lines.append(f"- **句子数**: {len(subtitle_data.get('sentences', []))}")
            
            if subtitle_data.get('keywords'):
                lines.append(f"- **关键词**: {', '.join(subtitle_data['keywords'][:10])}")
            
            lines.append("")
        
        # 详细字幕（可选）
        if subtitle_data.get('merged_subtitles') and len(subtitle_data['merged_subtitles']) <= 50:
            lines.append("## 详细字幕")
            lines.append("")
            
            for subtitle in subtitle_data['merged_subtitles']:
                start_time = self._format_time(subtitle['from'])
                end_time = self._format_time(subtitle['to'])
                content = subtitle['content']
                lines.append(f"**{start_time} - {end_time}**: {content}")
                lines.append("")
        
        # 生成时间
        if self.include_timestamp:
            lines.append("---")
            lines.append(f"*生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        
        return "\n".join(lines)
    
    def _format_txt(self, video_info: Dict, subtitle_data: Dict, summary_data: Dict) -> str:
        """
        格式化为纯文本格式
        
        Args:
            video_info: 视频信息
            subtitle_data: 字幕数据
            summary_data: 摘要数据
            
        Returns:
            纯文本格式的内容
        """
        lines = []
        
        # 标题
        title = video_info.get('title', '未知视频')
        lines.append("=" * 60)
        lines.append(f" {title}")
        lines.append("=" * 60)
        lines.append("")
        
        # 视频信息
        lines.append("视频信息:")
        lines.append("-" * 30)
        lines.append(f"标题: {title}")
        lines.append(f"作者: {video_info.get('owner', '未知')}")
        lines.append(f"时长: {self._format_duration(video_info.get('duration', 0))}")
        lines.append(f"BV号: {video_info.get('bvid', '未知')}")
        
        if video_info.get('desc'):
            lines.append(f"简介: {video_info['desc'][:200]}{'...' if len(video_info['desc']) > 200 else ''}")
        
        lines.append("")
        
        # 摘要
        if summary_data.get('summary'):
            lines.append("内容摘要:")
            lines.append("-" * 30)
            lines.append(summary_data['summary'])
            lines.append("")
        
        # 关键要点
        if summary_data.get('key_points'):
            lines.append("关键要点:")
            lines.append("-" * 30)
            for i, point in enumerate(summary_data['key_points'], 1):
                lines.append(f"{i}. {point}")
            lines.append("")
        
        # 主要话题
        if summary_data.get('topics'):
            lines.append("主要话题:")
            lines.append("-" * 30)
            lines.append(", ".join(summary_data['topics']))
            lines.append("")
        
        # 字幕统计
        if subtitle_data:
            lines.append("字幕统计:")
            lines.append("-" * 30)
            lines.append(f"总时长: {self._format_duration(subtitle_data.get('total_duration', 0))}")
            lines.append(f"字幕段数: {subtitle_data.get('subtitle_count', 0)}")
            lines.append(f"句子数: {len(subtitle_data.get('sentences', []))}")
            
            if subtitle_data.get('keywords'):
                lines.append(f"关键词: {', '.join(subtitle_data['keywords'][:10])}")
            
            lines.append("")
        
        # 生成时间
        if self.include_timestamp:
            lines.append("-" * 60)
            lines.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        return "\n".join(lines)
    
    def _format_json(self, video_info: Dict, subtitle_data: Dict, summary_data: Dict) -> str:
        """
        格式化为JSON格式
        
        Args:
            video_info: 视频信息
            subtitle_data: 字幕数据
            summary_data: 摘要数据
            
        Returns:
            JSON格式的内容
        """
        output_data = {
            'video_info': {
                'title': video_info.get('title', '未知视频'),
                'owner': video_info.get('owner', '未知'),
                'duration': video_info.get('duration', 0),
                'duration_formatted': self._format_duration(video_info.get('duration', 0)),
                'bvid': video_info.get('bvid', '未知'),
                'aid': video_info.get('aid', '未知'),
                'cid': video_info.get('cid', '未知'),
                'description': video_info.get('desc', '')
            },
            'summary': {
                'summary_text': summary_data.get('summary', ''),
                'key_points': summary_data.get('key_points', []),
                'topics': summary_data.get('topics', []),
                'method': summary_data.get('method', 'unknown')
            },
            'subtitle_stats': {
                'total_duration': subtitle_data.get('total_duration', 0) if subtitle_data else 0,
                'total_duration_formatted': self._format_duration(subtitle_data.get('total_duration', 0)) if subtitle_data else '00:00',
                'subtitle_count': subtitle_data.get('subtitle_count', 0) if subtitle_data else 0,
                'sentence_count': len(subtitle_data.get('sentences', [])) if subtitle_data else 0,
                'keywords': subtitle_data.get('keywords', []) if subtitle_data else [],
                'full_text': subtitle_data.get('full_text', '') if subtitle_data else ''
            }
        }
        
        # 添加详细字幕（如果不太长）
        if subtitle_data and subtitle_data.get('merged_subtitles') and len(subtitle_data['merged_subtitles']) <= 100:
            output_data['subtitles'] = []
            for subtitle in subtitle_data['merged_subtitles']:
                output_data['subtitles'].append({
                    'start_time': subtitle['from'],
                    'end_time': subtitle['to'],
                    'start_time_formatted': self._format_time(subtitle['from']),
                    'end_time_formatted': self._format_time(subtitle['to']),
                    'content': subtitle['content']
                })
        
        # 添加生成时间
        if self.include_timestamp:
            output_data['generated_at'] = datetime.now().isoformat()
            output_data['generated_at_formatted'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        return json.dumps(output_data, ensure_ascii=False, indent=2)
    
    def _format_duration(self, seconds: float) -> str:
        """
        格式化时长显示
        
        Args:
            seconds: 秒数
            
        Returns:
            格式化的时长字符串
        """
        if seconds < 0:
            return "00:00"
        
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes:02d}:{seconds:02d}"
    
    def _format_time(self, seconds: float) -> str:
        """
        格式化时间点显示
        
        Args:
            seconds: 秒数
            
        Returns:
            格式化的时间字符串
        """
        return self._format_duration(seconds)
    
    def _generate_filename(self, video_info: Dict, format_type: str) -> str:
        """
        生成输出文件名
        
        Args:
            video_info: 视频信息
            format_type: 输出格式
            
        Returns:
            文件名
        """
        # 清理标题中的非法字符
        title = video_info.get('title', '未知视频')
        title = self._clean_filename(title)
        
        # 添加BV号
        bvid = video_info.get('bvid', 'unknown')
        
        # 添加时间戳
        timestamp = ""
        if self.include_timestamp:
            timestamp = f"_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # 确定文件扩展名
        ext_map = {
            'markdown': 'md',
            'txt': 'txt',
            'json': 'json'
        }
        ext = ext_map.get(format_type.lower(), 'txt')
        
        filename = f"{title}_{bvid}{timestamp}.{ext}"
        
        # 确保文件名不超过255个字符
        if len(filename) > 255:
            title_max_len = 255 - len(f"_{bvid}{timestamp}.{ext}")
            filename = f"{title[:title_max_len]}_{bvid}{timestamp}.{ext}"
        
        return filename
    
    def _clean_filename(self, filename: str) -> str:
        """
        清理文件名中的非法字符
        
        Args:
            filename: 原始文件名
            
        Returns:
            清理后的文件名
        """
        # 移除或替换非法字符
        illegal_chars = ['/', '\\', ':', '*', '?', '"', '<', '>', '|']
        for char in illegal_chars:
            filename = filename.replace(char, '_')
        
        # 移除多余的空格和点
        filename = filename.strip().strip('.')
        
        # 替换多个连续的下划线或空格
        import re
        filename = re.sub(r'[_\s]+', '_', filename)
        
        return filename
    
    def create_batch_output(self, results: List[Dict], format_type: Optional[str] = None) -> str:
        """
        创建批量输出
        
        Args:
            results: 结果列表，每个元素包含video_info, subtitle_data, summary_data
            format_type: 输出格式
            
        Returns:
            批量输出的文件路径
        """
        if format_type is None:
            format_type = config.get('output.format', 'markdown')
        
        if format_type.lower() == 'json':
            # JSON格式：创建数组
            output_data = []
            for result in results:
                content = self._format_json(
                    result['video_info'], 
                    result['subtitle_data'], 
                    result['summary_data']
                )
                output_data.append(json.loads(content))
            
            content = json.dumps(output_data, ensure_ascii=False, indent=2)
        else:
            # Markdown或TXT格式：连接所有内容
            contents = []
            for i, result in enumerate(results):
                if i > 0:
                    if format_type.lower() == 'markdown':
                        contents.append("\n---\n")
                    else:
                        contents.append("\n" + "=" * 60 + "\n")
                
                content = self.format_output(
                    result['video_info'],
                    result['subtitle_data'],
                    result['summary_data'],
                    format_type
                )
                contents.append(content)
            
            content = "\n".join(contents)
        
        # 保存批量文件
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        ext_map = {'markdown': 'md', 'txt': 'txt', 'json': 'json'}
        ext = ext_map.get(format_type.lower(), 'txt')
        
        filename = f"batch_output_{timestamp}.{ext}"
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath