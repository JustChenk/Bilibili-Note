"""
B站API模块

负责与B站API交互，获取视频信息和字幕数据。
"""

import re
import json
import requests
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse, parse_qs
from ..utils.config import config


class BilibiliAPI:
    """B站API接口类"""
    
    def __init__(self):
        """初始化B站API客户端"""
        self.session = requests.Session()
        self.session.headers.update(config.get('bilibili.headers', {}))
        self.timeout = config.get('bilibili.timeout', 30)
    
    def extract_video_info(self, url: str) -> Optional[Dict]:
        """
        从B站URL中提取视频信息
        
        Args:
            url: B站视频URL
            
        Returns:
            包含bvid, aid, cid等信息的字典，失败时返回None
        """
        try:
            # 提取BV号或AV号
            bvid_match = re.search(r'BV[0-9A-Za-z]{10}', url)
            aid_match = re.search(r'av(\d+)', url)
            
            if bvid_match:
                bvid = bvid_match.group()
                return self._get_video_info_by_bvid(bvid)
            elif aid_match:
                aid = aid_match.group(1)
                return self._get_video_info_by_aid(aid)
            else:
                raise ValueError("无法从URL中提取视频ID")
                
        except Exception as e:
            print(f"提取视频信息失败: {e}")
            return None
    
    def _get_video_info_by_bvid(self, bvid: str) -> Optional[Dict]:
        """通过BV号获取视频信息"""
        api_url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
        
        try:
            response = self.session.get(api_url, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            if data.get('code') == 0:
                video_data = data['data']
                return {
                    'bvid': video_data['bvid'],
                    'aid': video_data['aid'],
                    'cid': video_data['cid'],
                    'title': video_data['title'],
                    'desc': video_data['desc'],
                    'owner': video_data['owner']['name'],
                    'duration': video_data['duration'],
                    'pages': video_data.get('pages', [])
                }
            else:
                print(f"API返回错误: {data.get('message', '未知错误')}")
                return None
                
        except Exception as e:
            print(f"获取视频信息失败: {e}")
            return None
    
    def _get_video_info_by_aid(self, aid: str) -> Optional[Dict]:
        """通过AV号获取视频信息"""
        api_url = f"https://api.bilibili.com/x/web-interface/view?aid={aid}"
        
        try:
            response = self.session.get(api_url, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            if data.get('code') == 0:
                video_data = data['data']
                return {
                    'bvid': video_data['bvid'],
                    'aid': video_data['aid'],
                    'cid': video_data['cid'],
                    'title': video_data['title'],
                    'desc': video_data['desc'],
                    'owner': video_data['owner']['name'],
                    'duration': video_data['duration'],
                    'pages': video_data.get('pages', [])
                }
            else:
                print(f"API返回错误: {data.get('message', '未知错误')}")
                return None
                
        except Exception as e:
            print(f"获取视频信息失败: {e}")
            return None
    
    def get_subtitle_url(self, bvid: str, cid: str) -> List[Dict]:
        """
        获取字幕URL列表
        
        Args:
            bvid: 视频BV号
            cid: 视频CID
            
        Returns:
            字幕信息列表，包含语言和URL
        """
        api_url = f"https://api.bilibili.com/x/player/v2"
        params = {
            'bvid': bvid,
            'cid': cid
        }
        
        try:
            response = self.session.get(api_url, params=params, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            if data.get('code') == 0:
                subtitle_info = data['data'].get('subtitle', {})
                subtitles = subtitle_info.get('subtitles', [])
                
                result = []
                for subtitle in subtitles:
                    result.append({
                        'language': subtitle.get('lan_doc', '未知'),
                        'language_code': subtitle.get('lan', ''),
                        'url': f"https:{subtitle['subtitle_url']}" if subtitle.get('subtitle_url') else None
                    })
                
                return result
            else:
                print(f"获取字幕URL失败: {data.get('message', '未知错误')}")
                return []
                
        except Exception as e:
            print(f"获取字幕URL失败: {e}")
            return []
    
    def download_subtitle(self, subtitle_url: str) -> Optional[List[Dict]]:
        """
        下载字幕内容
        
        Args:
            subtitle_url: 字幕URL
            
        Returns:
            字幕内容列表，每个元素包含时间和文本信息
        """
        try:
            response = self.session.get(subtitle_url, timeout=self.timeout)
            response.raise_for_status()
            
            subtitle_data = response.json()
            subtitle_list = subtitle_data.get('body', [])
            
            result = []
            for item in subtitle_list:
                result.append({
                    'from': item.get('from', 0),
                    'to': item.get('to', 0),
                    'content': item.get('content', '').strip()
                })
            
            return result
            
        except Exception as e:
            print(f"下载字幕失败: {e}")
            return None
    
    def get_video_subtitles(self, url: str, language: Optional[str] = None) -> Optional[Tuple[Dict, List[Dict]]]:
        """
        获取视频的完整字幕信息
        
        Args:
            url: B站视频URL
            language: 指定语言代码，如果为None则使用第一个可用字幕
            
        Returns:
            元组：(视频信息, 字幕内容列表)
        """
        # 获取视频信息
        video_info = self.extract_video_info(url)
        if not video_info:
            return None
        
        # 获取字幕URL列表
        subtitle_urls = self.get_subtitle_url(video_info['bvid'], str(video_info['cid']))
        if not subtitle_urls:
            print("该视频没有可用的字幕")
            return video_info, []
        
        # 选择字幕语言
        selected_subtitle = None
        if language:
            # 查找指定语言的字幕
            for subtitle in subtitle_urls:
                if subtitle['language_code'] == language:
                    selected_subtitle = subtitle
                    break
        
        if not selected_subtitle:
            # 使用第一个可用的字幕
            selected_subtitle = subtitle_urls[0]
            print(f"使用字幕语言: {selected_subtitle['language']}")
        
        # 下载字幕内容
        if selected_subtitle['url']:
            subtitle_content = self.download_subtitle(selected_subtitle['url'])
            return video_info, subtitle_content or []
        else:
            print("字幕URL无效")
            return video_info, []