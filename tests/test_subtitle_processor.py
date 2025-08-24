"""
字幕处理器测试
"""

import pytest
from bilibili_note.core.subtitle_processor import SubtitleProcessor


class TestSubtitleProcessor:
    """字幕处理器测试类"""
    
    def setup_method(self):
        """测试前的设置"""
        self.processor = SubtitleProcessor()
    
    def test_clean_subtitle_text(self):
        """测试字幕文本清理"""
        # 测试基本清理
        text = "  这是一段  字幕  "
        cleaned = self.processor.clean_subtitle_text(text)
        assert cleaned == "这是一段 字幕"
        
        # 测试标记移除
        text = "[音乐]这是字幕内容（背景音）"
        cleaned = self.processor.clean_subtitle_text(text)
        assert cleaned == "这是字幕内容"
        
        # 测试空文本
        assert self.processor.clean_subtitle_text("") == ""
        assert self.processor.clean_subtitle_text(None) == ""
    
    def test_merge_consecutive_subtitles(self):
        """测试连续字幕合并"""
        subtitles = [
            {'from': 0.0, 'to': 2.0, 'content': '这是第一句'},
            {'from': 2.5, 'to': 4.0, 'content': '这是第二句'},
            {'from': 4.1, 'to': 6.0, 'content': '这是第三句'}
        ]
        
        merged = self.processor.merge_consecutive_subtitles(subtitles)
        
        # 应该有合并发生
        assert len(merged) <= len(subtitles)
        
        # 检查合并结果
        for subtitle in merged:
            assert subtitle['content'] != ""
            assert subtitle['from'] <= subtitle['to']
    
    def test_extract_sentences(self):
        """测试句子提取"""
        subtitles = [
            {'from': 0.0, 'to': 2.0, 'content': '大家好，欢迎来到'},
            {'from': 2.0, 'to': 4.0, 'content': '我的频道。今天我们'},
            {'from': 4.0, 'to': 6.0, 'content': '要讲解一个重要的话题。'}
        ]
        
        sentences = self.processor.extract_sentences(subtitles)
        
        assert len(sentences) > 0
        # 检查是否包含完整句子
        assert any('。' in sentence for sentence in sentences)
    
    def test_segment_text(self):
        """测试分词功能"""
        text = "这是一个测试文本"
        segments = self.processor.segment_text(text)
        
        assert isinstance(segments, list)
        assert len(segments) > 0
        assert all(isinstance(seg, str) for seg in segments)
    
    def test_extract_keywords(self):
        """测试关键词提取"""
        text = "人工智能是计算机科学的一个重要分支，它研究如何让计算机模拟人类的智能行为。机器学习是人工智能的核心技术之一。"
        
        keywords = self.processor.extract_keywords(text, top_k=5)
        
        assert isinstance(keywords, list)
        assert len(keywords) <= 5
        assert all(isinstance(keyword, str) for keyword in keywords)
    
    def test_format_time(self):
        """测试时间格式化"""
        # 测试分钟格式
        assert self.processor.format_time(90) == "01:30"
        assert self.processor.format_time(125) == "02:05"
        assert self.processor.format_time(0) == "00:00"
        assert self.processor.format_time(59) == "00:59"
    
    def test_process_subtitles(self):
        """测试完整字幕处理流程"""
        raw_subtitles = [
            {'from': 0.0, 'to': 2.0, 'content': '大家好'},
            {'from': 2.0, 'to': 4.0, 'content': '欢迎来到我的频道'},
            {'from': 4.0, 'to': 6.0, 'content': '今天我们要讲一个重要话题。'}
        ]
        
        result = self.processor.process_subtitles(raw_subtitles)
        
        # 检查返回的数据结构
        assert 'total_duration' in result
        assert 'subtitle_count' in result
        assert 'merged_subtitles' in result
        assert 'sentences' in result
        assert 'full_text' in result
        assert 'keywords' in result
        
        # 检查数据有效性
        assert result['total_duration'] == 6.0
        assert result['subtitle_count'] > 0
        assert isinstance(result['merged_subtitles'], list)
        assert isinstance(result['sentences'], list)
        assert isinstance(result['full_text'], str)
        assert isinstance(result['keywords'], list)
    
    def test_process_empty_subtitles(self):
        """测试空字幕处理"""
        result = self.processor.process_subtitles([])
        
        assert result['total_duration'] == 0
        assert result['subtitle_count'] == 0
        assert result['merged_subtitles'] == []
        assert result['sentences'] == []
        assert result['full_text'] == ''
        assert result['keywords'] == []
    
    def test_should_merge(self):
        """测试字幕合并判断"""
        # 应该合并的情况
        assert self.processor._should_merge("这是一句", "没有完成的话")
        
        # 不应该合并的情况
        assert not self.processor._should_merge("这是完整的一句。", "这是另一句。")
        assert not self.processor._should_merge("", "任何内容")
        assert not self.processor._should_merge("内容", "")
    
    def test_merge_text(self):
        """测试文本合并"""
        # 测试正常合并
        merged = self.processor._merge_text("第一部分", "第二部分")
        assert "第一部分" in merged
        assert "第二部分" in merged
        
        # 测试有标点的合并
        merged = self.processor._merge_text("第一部分，", "第二部分")
        assert merged == "第一部分，第二部分"
    
    def test_is_complete_sentence(self):
        """测试完整句子判断"""
        assert self.processor._is_complete_sentence("这是完整的句子。")
        assert self.processor._is_complete_sentence("这是问句吗？")
        assert self.processor._is_complete_sentence("多么棒啊！")
        
        assert not self.processor._is_complete_sentence("这不是完整的")
        assert not self.processor._is_complete_sentence("")


if __name__ == '__main__':
    pytest.main([__file__])