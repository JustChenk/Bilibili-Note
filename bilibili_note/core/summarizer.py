"""
摘要总结模块

负责对视频字幕内容进行摘要和总结，支持多种摘要方法。
"""

import re
import json
from typing import Dict, List, Optional
from ..utils.config import config


class TextSummarizer:
    """文本摘要器"""
    
    def __init__(self):
        """初始化摘要器"""
        self.api_type = config.get('summarizer.api_type', 'local')
        self.max_tokens = config.get('summarizer.max_tokens', 1000)
        self.temperature = config.get('summarizer.temperature', 0.3)
    
    def summarize(self, text: str, video_info: Optional[Dict] = None) -> Dict:
        """
        生成文本摘要
        
        Args:
            text: 要摘要的文本
            video_info: 视频信息
            
        Returns:
            摘要结果字典
        """
        if not text.strip():
            return {
                'summary': '',
                'key_points': [],
                'topics': [],
                'method': 'none'
            }
        
        if self.api_type == 'openai':
            return self._summarize_with_openai(text, video_info)
        elif self.api_type == 'azure':
            return self._summarize_with_azure(text, video_info)
        else:
            return self._summarize_locally(text, video_info)
    
    def _summarize_locally(self, text: str, video_info: Optional[Dict] = None) -> Dict:
        """
        本地摘要方法
        
        Args:
            text: 要摘要的文本
            video_info: 视频信息
            
        Returns:
            摘要结果
        """
        # 分句
        sentences = self._split_sentences(text)
        
        if len(sentences) <= 3:
            return {
                'summary': text,
                'key_points': sentences,
                'topics': self._extract_topics(text),
                'method': 'local'
            }
        
        # 提取关键句子
        key_sentences = self._extract_key_sentences(sentences)
        
        # 生成摘要
        summary = self._generate_local_summary(key_sentences, video_info)
        
        # 提取要点
        key_points = self._extract_key_points(sentences)
        
        # 提取主题
        topics = self._extract_topics(text)
        
        return {
            'summary': summary,
            'key_points': key_points,
            'topics': topics,
            'method': 'local'
        }
    
    def _summarize_with_openai(self, text: str, video_info: Optional[Dict] = None) -> Dict:
        """
        使用OpenAI API生成摘要
        
        Args:
            text: 要摘要的文本
            video_info: 视频信息
            
        Returns:
            摘要结果
        """
        try:
            import openai
            
            api_key = config.get('summarizer.openai_api_key')
            if not api_key:
                print("警告: 未配置OpenAI API密钥，使用本地摘要方法")
                return self._summarize_locally(text, video_info)
            
            client = openai.OpenAI(api_key=api_key)
            
            # 构建提示词
            video_title = video_info.get('title', '未知视频') if video_info else '未知视频'
            prompt = self._build_openai_prompt(text, video_title)
            
            response = client.chat.completions.create(
                model=config.get('summarizer.model', 'gpt-3.5-turbo'),
                messages=[
                    {"role": "system", "content": "你是一个专业的视频内容摘要助手，擅长从视频字幕中提取关键信息和要点。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            result_text = response.choices[0].message.content
            return self._parse_ai_response(result_text, 'openai')
            
        except Exception as e:
            print(f"OpenAI摘要失败: {e}")
            return self._summarize_locally(text, video_info)
    
    def _summarize_with_azure(self, text: str, video_info: Optional[Dict] = None) -> Dict:
        """
        使用Azure OpenAI生成摘要
        
        Args:
            text: 要摘要的文本
            video_info: 视频信息
            
        Returns:
            摘要结果
        """
        # TODO: 实现Azure OpenAI接口
        print("Azure OpenAI摘要功能尚未实现，使用本地摘要方法")
        return self._summarize_locally(text, video_info)
    
    def _split_sentences(self, text: str) -> List[str]:
        """
        分句
        
        Args:
            text: 输入文本
            
        Returns:
            句子列表
        """
        # 使用正则表达式分句
        sentences = re.split(r'[。！？.!?]+', text)
        
        # 清理空句子和过短的句子
        sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 3]
        
        return sentences
    
    def _extract_key_sentences(self, sentences: List[str], top_k: Optional[int] = None) -> List[str]:
        """
        提取关键句子
        
        Args:
            sentences: 句子列表
            top_k: 返回的句子数量
            
        Returns:
            关键句子列表
        """
        if not sentences:
            return []
        
        if top_k is None:
            top_k = max(3, len(sentences) // 3)
        
        # 简单的关键句提取：根据句子长度和关键词密度
        scored_sentences = []
        
        for sentence in sentences:
            score = self._calculate_sentence_score(sentence, sentences)
            scored_sentences.append((sentence, score))
        
        # 按分数排序并返回前top_k个
        scored_sentences.sort(key=lambda x: x[1], reverse=True)
        return [s[0] for s in scored_sentences[:top_k]]
    
    def _calculate_sentence_score(self, sentence: str, all_sentences: List[str]) -> float:
        """
        计算句子重要性分数
        
        Args:
            sentence: 当前句子
            all_sentences: 所有句子
            
        Returns:
            重要性分数
        """
        score = 0.0
        
        # 长度分数（适中长度的句子更重要）
        length = len(sentence)
        if 10 <= length <= 100:
            score += 1.0
        elif length > 100:
            score += 0.5
        
        # 关键词分数
        keywords = ['重要', '关键', '主要', '核心', '总结', '结论', '因此', '所以', '总之']
        for keyword in keywords:
            if keyword in sentence:
                score += 0.5
        
        # 数字和专业术语分数
        if re.search(r'\d+', sentence):
            score += 0.3
        
        if re.search(r'[A-Za-z]{3,}', sentence):
            score += 0.2
        
        return score
    
    def _extract_key_points(self, sentences: List[str]) -> List[str]:
        """
        提取要点
        
        Args:
            sentences: 句子列表
            
        Returns:
            要点列表
        """
        key_points = []
        
        for sentence in sentences:
            # 寻找包含关键指示词的句子
            if any(keyword in sentence for keyword in ['首先', '其次', '然后', '最后', '第一', '第二', '第三']):
                key_points.append(sentence)
            elif any(keyword in sentence for keyword in ['重要', '关键', '核心', '主要']):
                key_points.append(sentence)
            elif len(sentence) > 15 and any(char in sentence for char in ['：', ':']):
                key_points.append(sentence)
        
        # 如果要点过少，添加一些较长的句子
        if len(key_points) < 3:
            long_sentences = [s for s in sentences if len(s) > 20 and s not in key_points]
            key_points.extend(long_sentences[:3 - len(key_points)])
        
        return key_points[:8]  # 最多返回8个要点
    
    def _extract_topics(self, text: str) -> List[str]:
        """
        提取主题
        
        Args:
            text: 输入文本
            
        Returns:
            主题列表
        """
        # 使用jieba提取关键词作为主题
        try:
            import jieba.analyse
            topics = jieba.analyse.extract_tags(text, topK=5, withWeight=False)
            return [topic for topic in topics if len(topic) > 1]
        except ImportError:
            # 如果jieba不可用，使用简单的关键词提取
            return self._simple_keyword_extraction(text)
    
    def _simple_keyword_extraction(self, text: str) -> List[str]:
        """
        简单的关键词提取
        
        Args:
            text: 输入文本
            
        Returns:
            关键词列表
        """
        # 移除标点符号并分词
        words = re.findall(r'[\u4e00-\u9fff]+', text)
        
        # 统计词频
        word_count = {}
        for word in words:
            if len(word) >= 2:  # 只考虑长度>=2的词
                word_count[word] = word_count.get(word, 0) + 1
        
        # 排序并返回前5个
        sorted_words = sorted(word_count.items(), key=lambda x: x[1], reverse=True)
        return [word for word, count in sorted_words[:5]]
    
    def _generate_local_summary(self, key_sentences: List[str], video_info: Optional[Dict] = None) -> str:
        """
        生成本地摘要
        
        Args:
            key_sentences: 关键句子列表
            video_info: 视频信息
            
        Returns:
            摘要文本
        """
        if not key_sentences:
            return "无法生成摘要"
        
        # 简单的摘要生成：组合关键句子
        summary_parts = []
        
        # 添加视频基本信息
        if video_info:
            title = video_info.get('title', '')
            if title:
                summary_parts.append(f"本视频《{title}》主要内容如下：")
        
        # 添加关键句子
        for i, sentence in enumerate(key_sentences[:5]):  # 最多5个关键句
            if i == 0:
                summary_parts.append(sentence)
            else:
                summary_parts.append(f"此外，{sentence}")
        
        return "".join(summary_parts)
    
    def _build_openai_prompt(self, text: str, video_title: str) -> str:
        """
        构建OpenAI提示词
        
        Args:
            text: 视频字幕文本
            video_title: 视频标题
            
        Returns:
            提示词
        """
        prompt = f"""
请对以下B站视频《{video_title}》的字幕内容进行摘要和分析：

字幕内容：
{text[:3000]}  # 限制长度避免超出token限制

请按以下格式返回结果：

## 摘要
[简洁的内容摘要，200字以内]

## 关键要点
- [要点1]
- [要点2]
- [要点3]
...

## 主要话题
[主要话题1], [主要话题2], [主要话题3]
"""
        return prompt
    
    def _parse_ai_response(self, response_text: str, method: str) -> Dict:
        """
        解析AI响应
        
        Args:
            response_text: AI响应文本
            method: 摘要方法
            
        Returns:
            解析后的结果字典
        """
        result = {
            'summary': '',
            'key_points': [],
            'topics': [],
            'method': method
        }
        
        try:
            # 解析摘要
            summary_match = re.search(r'## 摘要\s*\n(.*?)(?=\n##|\n\n|\Z)', response_text, re.DOTALL)
            if summary_match:
                result['summary'] = summary_match.group(1).strip()
            
            # 解析要点
            points_match = re.search(r'## 关键要点\s*\n(.*?)(?=\n##|\n\n|\Z)', response_text, re.DOTALL)
            if points_match:
                points_text = points_match.group(1)
                points = re.findall(r'- (.*?)(?=\n|$)', points_text)
                result['key_points'] = [point.strip() for point in points if point.strip()]
            
            # 解析主题
            topics_match = re.search(r'## 主要话题\s*\n(.*?)(?=\n##|\n\n|\Z)', response_text, re.DOTALL)
            if topics_match:
                topics_text = topics_match.group(1).strip()
                topics = [topic.strip() for topic in topics_text.split(',') if topic.strip()]
                result['topics'] = topics
            
            # 如果解析失败，使用整个响应作为摘要
            if not result['summary'] and not result['key_points']:
                result['summary'] = response_text.strip()
            
        except Exception as e:
            print(f"解析AI响应失败: {e}")
            result['summary'] = response_text.strip()
        
        return result