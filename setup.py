#!/usr/bin/env python3
"""
Bilibili-Note 安装和设置脚本

自动化项目的安装和初始配置过程。
"""

import subprocess
import sys
import os
from pathlib import Path


def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 7):
        print("❌ 错误: 需要Python 3.7或更高版本")
        print(f"当前版本: {sys.version}")
        return False
    
    print(f"✅ Python版本检查通过: {sys.version.split()[0]}")
    return True


def install_dependencies():
    """安装项目依赖"""
    print("📦 安装项目依赖...")
    
    try:
        # 检查requirements.txt是否存在
        if not os.path.exists('requirements.txt'):
            print("❌ 错误: requirements.txt 文件不存在")
            return False
        
        # 安装依赖
        result = subprocess.run([
            sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ 依赖安装完成")
            return True
        else:
            print(f"❌ 依赖安装失败: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ 安装依赖时出错: {e}")
        return False


def create_directories():
    """创建必要的目录"""
    print("📁 创建项目目录...")
    
    directories = ['output', 'logs']
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ 创建目录: {directory}")
    
    return True


def setup_config():
    """设置配置文件"""
    print("⚙️ 设置配置文件...")
    
    config_file = 'config.yaml'
    
    if os.path.exists(config_file):
        print(f"✅ 配置文件已存在: {config_file}")
        return True
    
    # 使用CLI命令创建配置文件
    try:
        result = subprocess.run([
            sys.executable, 'main.py', 'init-config'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ 配置文件创建成功")
            return True
        else:
            print(f"❌ 配置文件创建失败: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ 设置配置时出错: {e}")
        return False


def run_tests():
    """运行测试"""
    print("🧪 运行项目测试...")
    
    try:
        result = subprocess.run([
            sys.executable, 'run_tests.py'
        ], capture_output=True, text=True)
        
        print(result.stdout)
        
        if result.returncode == 0:
            print("✅ 所有测试通过")
            return True
        else:
            print("⚠️ 部分测试失败，但不影响基本功能")
            return True
            
    except Exception as e:
        print(f"⚠️ 运行测试时出错: {e}")
        return True  # 测试失败不阻止安装


def show_usage_examples():
    """显示使用示例"""
    print("\n🎯 使用示例:")
    print("-" * 50)
    
    examples = [
        ("处理单个视频", "python main.py process \"https://www.bilibili.com/video/BV1xx411c7mu\""),
        ("指定输出格式", "python main.py process \"视频URL\" --format json"),
        ("批量处理", "python main.py batch urls.txt"),
        ("查看配置", "python main.py config-show"),
        ("设置OpenAI", "python main.py config-set --api-type openai --openai-key \"your-key\""),
        ("运行演示", "python demo.py"),
        ("运行测试", "python run_tests.py"),
        ("查看帮助", "python main.py --help")
    ]
    
    for description, command in examples:
        print(f"  {description}:")
        print(f"    {command}")
        print()


def main():
    """主安装流程"""
    print("🚀 Bilibili-Note 项目安装程序")
    print("=" * 60)
    
    # 检查Python版本
    if not check_python_version():
        sys.exit(1)
    
    # 安装依赖
    if not install_dependencies():
        print("\n⚠️ 依赖安装失败，某些功能可能无法使用")
        response = input("是否继续安装? (y/N): ").strip().lower()
        if response != 'y':
            sys.exit(1)
    
    # 创建目录
    if not create_directories():
        print("❌ 目录创建失败")
        sys.exit(1)
    
    # 设置配置
    if not setup_config():
        print("⚠️ 配置设置失败，可以稍后手动设置")
    
    # 运行测试
    print("\n" + "=" * 60)
    run_tests()
    
    # 显示完成信息
    print("\n" + "=" * 60)
    print("🎉 安装完成！")
    
    # 显示使用示例
    show_usage_examples()
    
    print("💡 提示:")
    print("  - 如需使用AI摘要功能，请配置OpenAI API密钥")
    print("  - 使用前请确保网络连接正常")
    print("  - 遇到问题请查看README.md或提交Issue")
    
    print("\n🔗 更多信息:")
    print("  - 项目文档: README.md")
    print("  - 配置文件: config.yaml")
    print("  - 输出目录: output/")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ 安装被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 安装过程中出现错误: {e}")
        sys.exit(1)