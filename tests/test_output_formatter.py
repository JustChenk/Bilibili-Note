"""
输出格式化器测试
"""

import pytest
import json
import tempfile
import os
from bilibili_note.output.formatter import OutputFormatter


class TestOutputFormatter:
    """输出格式化器测试类"""
    
    def setup_method(self):
        """测试前的设置"""
        self.temp_dir = tempfile.mkdtemp()
        self.formatter = OutputFormatter()
        self.formatter.output_dir = self.temp_dir
        
        # 测试数据
        self.video_info = {
            'title': '测试视频标题',
            'owner': '测试UP主',
            'duration': 630,  # 10分30秒
            'bvid': 'BV1xx411c7mu',
            'aid': '12345',
            'cid': '67890',
            'desc': '这是一个测试视频的描述信息'
        }
        
        self.subtitle_data = {
            'total_duration': 630,
            'subtitle_count': 50,
            'merged_subtitles': [
                {'from': 0.0, 'to': 2.0, 'content': '大家好，欢迎来到我的频道'},
                {'from': 2.0, 'to': 5.0, 'content': '今天我们要讲解一个重要的话题'}
            ],
            'sentences': ['大家好，欢迎来到我的频道。', '今天我们要讲解一个重要的话题。'],
            'full_text': '大家好，欢迎来到我的频道今天我们要讲解一个重要的话题',
            'keywords': ['频道', '话题', '讲解', '重要']
        }
        
        self.summary_data = {
            'summary': '本视频主要介绍了一个重要话题的基本概念和应用方法。',
            'key_points': [
                '介绍了话题的基本概念',
                '讲解了实际应用方法',
                '分享了相关经验技巧'
            ],
            'topics': ['基本概念', '应用方法', '经验技巧'],
            'method': 'local'
        }
    
    def teardown_method(self):
        """测试后的清理"""
        # 清理临时文件
        for file in os.listdir(self.temp_dir):
            os.remove(os.path.join(self.temp_dir, file))
        os.rmdir(self.temp_dir)
    
    def test_format_markdown(self):
        """测试Markdown格式化"""
        content = self.formatter.format_output(
            self.video_info, self.subtitle_data, self.summary_data, 'markdown'
        )
        
        # 检查基本结构
        assert '# 测试视频标题' in content
        assert '## 视频信息' in content
        assert '## 内容摘要' in content
        assert '## 关键要点' in content
        assert '## 主要话题' in content
        
        # 检查具体内容
        assert '测试UP主' in content
        assert 'BV1xx411c7mu' in content
        assert '10:30' in content  # 格式化的时长
        
        # 检查摘要内容
        assert '本视频主要介绍了' in content
        
        # 检查要点列表
        assert '1. 介绍了话题的基本概念' in content
        assert '2. 讲解了实际应用方法' in content
    
    def test_format_txt(self):
        """测试纯文本格式化"""
        content = self.formatter.format_output(
            self.video_info, self.subtitle_data, self.summary_data, 'txt'
        )
        
        # 检查基本结构
        assert '测试视频标题' in content
        assert '视频信息:' in content
        assert '内容摘要:' in content
        assert '关键要点:' in content
        assert '主要话题:' in content
        
        # 检查分隔符
        assert '=' * 60 in content
        assert '-' * 30 in content
        
        # 检查具体内容
        assert '标题: 测试视频标题' in content
        assert '作者: 测试UP主' in content
        assert '时长: 10:30' in content
    
    def test_format_json(self):
        """测试JSON格式化"""
        content = self.formatter.format_output(
            self.video_info, self.subtitle_data, self.summary_data, 'json'
        )
        
        # 解析JSON
        data = json.loads(content)
        
        # 检查数据结构
        assert 'video_info' in data
        assert 'summary' in data
        assert 'subtitle_stats' in data
        
        # 检查视频信息
        assert data['video_info']['title'] == '测试视频标题'
        assert data['video_info']['owner'] == '测试UP主'
        assert data['video_info']['bvid'] == 'BV1xx411c7mu'
        assert data['video_info']['duration_formatted'] == '10:30'
        
        # 检查摘要信息
        assert data['summary']['summary_text'] == '本视频主要介绍了一个重要话题的基本概念和应用方法。'
        assert len(data['summary']['key_points']) == 3
        assert len(data['summary']['topics']) == 3
        
        # 检查字幕统计
        assert data['subtitle_stats']['subtitle_count'] == 50
        assert data['subtitle_stats']['total_duration_formatted'] == '10:30'
    
    def test_format_duration(self):
        """测试时长格式化"""
        # 测试秒格式
        assert self.formatter._format_duration(90) == "01:30"
        assert self.formatter._format_duration(125) == "02:05"
        
        # 测试小时格式
        assert self.formatter._format_duration(3661) == "01:01:01"
        assert self.formatter._format_duration(3600) == "01:00:00"
        
        # 测试边界情况
        assert self.formatter._format_duration(0) == "00:00"
        assert self.formatter._format_duration(-1) == "00:00"
    
    def test_clean_filename(self):
        """测试文件名清理"""
        # 测试非法字符替换
        dirty_name = "测试/视频:标题*问号?引号\""
        clean_name = self.formatter._clean_filename(dirty_name)
        
        assert '/' not in clean_name
        assert ':' not in clean_name
        assert '*' not in clean_name
        assert '?' not in clean_name
        assert '"' not in clean_name
        
        # 测试空格处理
        dirty_name = "测试   多个   空格"
        clean_name = self.formatter._clean_filename(dirty_name)
        assert '   ' not in clean_name
    
    def test_generate_filename(self):
        """测试文件名生成"""
        filename = self.formatter._generate_filename(self.video_info, 'markdown')
        
        # 检查基本格式
        assert filename.endswith('.md')
        assert 'BV1xx411c7mu' in filename
        
        # 检查文件名长度
        assert len(filename) <= 255
        
        # 测试不同格式
        filename_txt = self.formatter._generate_filename(self.video_info, 'txt')
        assert filename_txt.endswith('.txt')
        
        filename_json = self.formatter._generate_filename(self.video_info, 'json')
        assert filename_json.endswith('.json')
    
    def test_save_output(self):
        """测试保存输出"""
        content = "测试内容"
        filepath = self.formatter.save_output(content, self.video_info, 'txt')
        
        # 检查文件是否存在
        assert os.path.exists(filepath)
        
        # 检查文件内容
        with open(filepath, 'r', encoding='utf-8') as f:
            saved_content = f.read()
            assert saved_content == content
        
        # 检查文件路径
        assert filepath.startswith(self.temp_dir)
        assert filepath.endswith('.txt')
    
    def test_create_batch_output(self):
        """测试批量输出创建"""
        results = [
            {
                'video_info': self.video_info,
                'subtitle_data': self.subtitle_data,
                'summary_data': self.summary_data
            },
            {
                'video_info': {**self.video_info, 'title': '第二个视频', 'bvid': 'BV2xx411c7mu'},
                'subtitle_data': self.subtitle_data,
                'summary_data': self.summary_data
            }
        ]
        
        # 测试Markdown批量输出
        filepath = self.formatter.create_batch_output(results, 'markdown')
        assert os.path.exists(filepath)
        assert filepath.endswith('.md')
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            assert '测试视频标题' in content
            assert '第二个视频' in content
            assert '---' in content  # Markdown分隔符
        
        # 测试JSON批量输出
        filepath_json = self.formatter.create_batch_output(results, 'json')
        assert os.path.exists(filepath_json)
        assert filepath_json.endswith('.json')
        
        with open(filepath_json, 'r', encoding='utf-8') as f:
            data = json.loads(f.read())
            assert isinstance(data, list)
            assert len(data) == 2
    
    def test_unsupported_format(self):
        """测试不支持的格式"""
        with pytest.raises(ValueError, match="不支持的输出格式"):
            self.formatter.format_output(
                self.video_info, self.subtitle_data, self.summary_data, 'unsupported'
            )
    
    def test_empty_data_handling(self):
        """测试空数据处理"""
        # 测试空字幕数据
        content = self.formatter.format_output(
            self.video_info, {}, self.summary_data, 'markdown'
        )
        assert '测试视频标题' in content
        
        # 测试空摘要数据
        content = self.formatter.format_output(
            self.video_info, self.subtitle_data, {}, 'markdown'
        )
        assert '测试视频标题' in content
        
        # 测试完全空数据
        content = self.formatter.format_output(
            self.video_info, {}, {}, 'markdown'
        )
        assert '测试视频标题' in content
    
    def test_include_timestamp_setting(self):
        """测试时间戳设置"""
        # 启用时间戳
        self.formatter.include_timestamp = True
        content = self.formatter.format_output(
            self.video_info, self.subtitle_data, self.summary_data, 'markdown'
        )
        assert '生成时间:' in content
        
        # 禁用时间戳
        self.formatter.include_timestamp = False
        content = self.formatter.format_output(
            self.video_info, self.subtitle_data, self.summary_data, 'markdown'
        )
        assert '生成时间:' not in content


if __name__ == '__main__':
    pytest.main([__file__])