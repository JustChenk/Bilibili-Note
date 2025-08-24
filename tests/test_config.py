"""
配置模块测试
"""

import pytest
import os
import tempfile
import yaml
from bilibili_note.utils.config import Config


class TestConfig:
    """配置管理测试类"""
    
    def setup_method(self):
        """测试前的设置"""
        self.temp_dir = tempfile.mkdtemp()
        self.config_file = os.path.join(self.temp_dir, "test_config.yaml")
        
    def teardown_method(self):
        """测试后的清理"""
        if os.path.exists(self.config_file):
            os.remove(self.config_file)
        os.rmdir(self.temp_dir)
    
    def test_default_config(self):
        """测试默认配置"""
        config = Config(self.config_file)
        
        # 检查默认值
        assert config.get('bilibili.timeout') == 30
        assert config.get('summarizer.api_type') == 'local'
        assert config.get('output.format') == 'markdown'
        assert config.get('subtitle.language') == 'zh-CN'
    
    def test_get_config(self):
        """测试配置获取"""
        config = Config(self.config_file)
        
        # 测试嵌套键
        assert config.get('bilibili.timeout') == 30
        assert config.get('summarizer.model') == 'gpt-3.5-turbo'
        
        # 测试不存在的键
        assert config.get('nonexistent.key') is None
        assert config.get('nonexistent.key', 'default') == 'default'
    
    def test_set_config(self):
        """测试配置设置"""
        config = Config(self.config_file)
        
        # 设置配置
        config.set('test.key', 'test_value')
        assert config.get('test.key') == 'test_value'
        
        # 设置嵌套配置
        config.set('test.nested.key', 'nested_value')
        assert config.get('test.nested.key') == 'nested_value'
    
    def test_save_load_config(self):
        """测试配置保存和加载"""
        config = Config(self.config_file)
        
        # 设置一些值
        config.set('test.value1', 'hello')
        config.set('test.value2', 42)
        config.save()
        
        # 创建新的配置实例并加载
        new_config = Config(self.config_file)
        assert new_config.get('test.value1') == 'hello'
        assert new_config.get('test.value2') == 42
    
    def test_merge_config(self):
        """测试配置合并"""
        # 创建用户配置文件
        user_config = {
            'bilibili': {
                'timeout': 60
            },
            'summarizer': {
                'api_type': 'openai',
                'model': 'gpt-4'
            }
        }
        
        with open(self.config_file, 'w', encoding='utf-8') as f:
            yaml.dump(user_config, f, allow_unicode=True)
        
        config = Config(self.config_file)
        
        # 检查合并结果
        assert config.get('bilibili.timeout') == 60  # 用户配置
        assert config.get('summarizer.api_type') == 'openai'  # 用户配置
        assert config.get('summarizer.model') == 'gpt-4'  # 用户配置
        assert config.get('output.format') == 'markdown'  # 默认配置
    
    def test_create_default_config(self):
        """测试创建默认配置文件"""
        config = Config(self.config_file)
        config.create_default_config()
        
        assert os.path.exists(self.config_file)
        
        # 验证文件内容
        with open(self.config_file, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
            assert 'bilibili' in data
            assert 'summarizer' in data
            assert 'output' in data
            assert 'subtitle' in data


if __name__ == '__main__':
    pytest.main([__file__])