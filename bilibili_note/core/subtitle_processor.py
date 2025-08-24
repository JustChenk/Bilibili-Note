"""
字幕提取和处理模块

负责处理从B站获取的字幕数据，包括清理、合并、格式化等功能。
"""

import re
import jieba
from typing import List, Dict, Optional
from ..utils.config import config


class SubtitleProcessor:
    """字幕处理器"""
    
    def __init__(self):
        """初始化字幕处理器"""
        self.merge_threshold = config.get('subtitle.merge_threshold', 2.0)
    
    def clean_subtitle_text(self, text: str) -> str:
        """
        清理字幕文本
        
        Args:
            text: 原始字幕文本
            
        Returns:
            清理后的文本
        """
        if not text:
            return ""
        
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text.strip())
        
        # 移除特殊标记
        text = re.sub(r'\[.*?\]', '', text)  # 移除方括号内容
        text = re.sub(r'\(.*?\)', '', text)  # 移除圆括号内容
        text = re.sub(r'<.*?>', '', text)    # 移除尖括号内容
        
        # 移除音效标记
        text = re.sub(r'（.*?）', '', text)
        text = re.sub(r'【.*?】', '', text)
        
        # 移除多余的标点符号
        text = re.sub(r'[，。、；：！？""''（）【】《》〈〉]{2,}', lambda m: m.group()[0], text)
        
        return text.strip()
    
    def merge_consecutive_subtitles(self, subtitles: List[Dict]) -> List[Dict]:
        """
        合并连续的字幕
        
        Args:
            subtitles: 字幕列表
            
        Returns:
            合并后的字幕列表
        """
        if not subtitles:
            return []
        
        merged = []
        current = subtitles[0].copy()
        current['content'] = self.clean_subtitle_text(current['content'])
        
        for i in range(1, len(subtitles)):
            next_subtitle = subtitles[i]
            next_content = self.clean_subtitle_text(next_subtitle['content'])
            
            # 如果内容为空，跳过
            if not next_content:
                continue
            
            # 计算时间间隔
            time_gap = next_subtitle['from'] - current['to']
            
            # 如果时间间隔小于阈值且内容相关，则合并
            if time_gap <= self.merge_threshold and self._should_merge(current['content'], next_content):
                current['to'] = next_subtitle['to']
                current['content'] = self._merge_text(current['content'], next_content)
            else:
                # 保存当前字幕并开始新的
                if current['content']:
                    merged.append(current)
                current = next_subtitle.copy()
                current['content'] = next_content
        
        # 添加最后一个字幕
        if current['content']:
            merged.append(current)
        
        return merged
    
    def _should_merge(self, text1: str, text2: str) -> bool:
        """
        判断两个文本是否应该合并
        
        Args:
            text1: 第一个文本
            text2: 第二个文本
            
        Returns:
            是否应该合并
        """
        # 如果任一文本为空，不合并
        if not text1 or not text2:
            return False
        
        # 如果第一个文本以句号、感叹号、问号结尾，通常不合并
        if text1.endswith(('。', '！', '？', '.', '!', '?')):
            return False
        
        # 如果第二个文本是独立的句子（首字母大写或以标点开头），不合并
        if text2[0].isupper() or text2[0] in ('。', '！', '？', '.', '!', '?'):
            return False
        
        # 如果文本长度差异过大，不合并
        if abs(len(text1) - len(text2)) > 50:
            return False
        
        return True
    
    def _merge_text(self, text1: str, text2: str) -> str:
        """
        合并两个文本
        
        Args:
            text1: 第一个文本
            text2: 第二个文本
            
        Returns:
            合并后的文本
        """
        # 确保文本之间有适当的分隔
        if text1.endswith(('，', '、', ',')) or text2.startswith(('，', '、', ',')):
            return text1 + text2
        else:
            return text1 + '，' + text2
    
    def extract_sentences(self, subtitles: List[Dict]) -> List[str]:
        """
        从字幕中提取完整的句子
        
        Args:
            subtitles: 字幕列表
            
        Returns:
            句子列表
        """
        sentences = []
        current_sentence = ""
        
        for subtitle in subtitles:
            content = subtitle['content']
            if not content:
                continue
            
            # 将内容添加到当前句子
            if current_sentence:
                current_sentence += content
            else:
                current_sentence = content
            
            # 检查是否是完整句子
            if self._is_complete_sentence(current_sentence):
                sentences.append(current_sentence.strip())
                current_sentence = ""
        
        # 添加最后一个未完成的句子
        if current_sentence.strip():
            sentences.append(current_sentence.strip())
        
        return sentences
    
    def _is_complete_sentence(self, text: str) -> bool:
        """
        判断是否是完整的句子
        
        Args:
            text: 文本
            
        Returns:
            是否是完整句子
        """
        if not text:
            return False
        
        # 检查是否以句号、感叹号、问号结尾
        return text.strip().endswith(('。', '！', '？', '.', '!', '?'))
    
    def segment_text(self, text: str) -> List[str]:
        """
        对文本进行分词
        
        Args:
            text: 输入文本
            
        Returns:
            分词结果列表
        """
        return list(jieba.cut(text))
    
    def extract_keywords(self, text: str, top_k: int = 10) -> List[str]:
        """
        提取文本关键词
        
        Args:
            text: 输入文本
            top_k: 返回的关键词数量
            
        Returns:
            关键词列表
        """
        import jieba.analyse
        
        # 使用TF-IDF提取关键词
        keywords = jieba.analyse.extract_tags(text, topK=top_k, withWeight=False)
        return keywords
    
    def format_time(self, seconds: float) -> str:
        """
        格式化时间显示
        
        Args:
            seconds: 秒数
            
        Returns:
            格式化的时间字符串 (MM:SS)
        """
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{minutes:02d}:{seconds:02d}"
    
    def process_subtitles(self, raw_subtitles: List[Dict]) -> Dict:
        """
        处理原始字幕数据，生成结构化信息
        
        Args:
            raw_subtitles: 原始字幕数据
            
        Returns:
            处理后的字幕信息字典
        """
        if not raw_subtitles:
            return {
                'total_duration': 0,
                'subtitle_count': 0,
                'merged_subtitles': [],
                'sentences': [],
                'full_text': '',
                'keywords': []
            }
        
        # 合并连续字幕
        merged_subtitles = self.merge_consecutive_subtitles(raw_subtitles)
        
        # 提取句子
        sentences = self.extract_sentences(merged_subtitles)
        
        # 合并所有文本
        full_text = ''.join([subtitle['content'] for subtitle in merged_subtitles])
        
        # 提取关键词
        keywords = self.extract_keywords(full_text) if full_text else []
        
        # 计算总时长
        total_duration = max([s['to'] for s in raw_subtitles]) if raw_subtitles else 0
        
        return {
            'total_duration': total_duration,
            'subtitle_count': len(merged_subtitles),
            'merged_subtitles': merged_subtitles,
            'sentences': sentences,
            'full_text': full_text,
            'keywords': keywords
        }