"""
配置管理模块

负责管理项目的各种配置项，包括API设置、输出设置等。
"""

import os
import yaml
from typing import Dict, Any, Optional


class Config:
    """配置管理类"""
    
    def __init__(self, config_file: str = "config.yaml"):
        """
        初始化配置
        
        Args:
            config_file: 配置文件路径
        """
        self.config_file = config_file
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        default_config = {
            "bilibili": {
                "headers": {
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
                    "Referer": "https://www.bilibili.com/"
                },
                "timeout": 30
            },
            "summarizer": {
                "api_type": "local",  # local, openai, azure
                "openai_api_key": "",
                "model": "gpt-3.5-turbo",
                "max_tokens": 1000,
                "temperature": 0.3
            },
            "output": {
                "format": "markdown",  # markdown, txt, json
                "output_dir": "output",
                "include_timestamp": True
            },
            "subtitle": {
                "language": "zh-CN",
                "merge_threshold": 2.0  # 合并字幕的时间阈值（秒）
            }
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    user_config = yaml.safe_load(f)
                    if user_config:
                        self._merge_config(default_config, user_config)
            except Exception as e:
                print(f"警告: 加载配置文件失败: {e}")
        
        return default_config
    
    def _merge_config(self, default: Dict[str, Any], user: Dict[str, Any]) -> None:
        """合并用户配置到默认配置"""
        for key, value in user.items():
            if key in default and isinstance(default[key], dict) and isinstance(value, dict):
                self._merge_config(default[key], value)
            else:
                default[key] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置项
        
        Args:
            key: 配置键，支持点分隔的嵌套键如 'bilibili.timeout'
            default: 默认值
            
        Returns:
            配置值
        """
        keys = key.split('.')
        current = self.config
        
        for k in keys:
            if isinstance(current, dict) and k in current:
                current = current[k]
            else:
                return default
        
        return current
    
    def set(self, key: str, value: Any) -> None:
        """
        设置配置项
        
        Args:
            key: 配置键
            value: 配置值
        """
        keys = key.split('.')
        current = self.config
        
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]
        
        current[keys[-1]] = value
    
    def save(self) -> None:
        """保存配置到文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)
        except Exception as e:
            print(f"保存配置文件失败: {e}")
    
    def create_default_config(self) -> None:
        """创建默认配置文件"""
        if not os.path.exists(self.config_file):
            self.save()


# 全局配置实例
config = Config()