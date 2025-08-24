#!/usr/bin/env python3
"""
测试运行器

运行所有单元测试并生成报告。
"""

import subprocess
import sys
import os

def run_tests():
    """运行所有测试"""
    print("🧪 运行 Bilibili-Note 单元测试...")
    print("=" * 50)
    
    # 添加项目根目录到Python路径
    project_root = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, project_root)
    
    try:
        # 运行pytest
        result = subprocess.run([
            sys.executable, '-m', 'pytest', 
            'tests/', 
            '-v',  # verbose输出
            '--tb=short',  # 简短的错误信息
            '--color=yes'  # 彩色输出
        ], cwd=project_root, capture_output=True, text=True)
        
        print(result.stdout)
        if result.stderr:
            print("错误信息:")
            print(result.stderr)
        
        if result.returncode == 0:
            print("\n✅ 所有测试通过！")
        else:
            print(f"\n❌ 测试失败，退出代码: {result.returncode}")
            return False
            
    except FileNotFoundError:
        print("❌ pytest未安装，请运行: pip install pytest")
        return False
    except Exception as e:
        print(f"❌ 运行测试时出错: {e}")
        return False
    
    return True

def run_specific_test(test_file):
    """运行特定测试文件"""
    print(f"🧪 运行测试文件: {test_file}")
    print("=" * 50)
    
    project_root = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, project_root)
    
    try:
        result = subprocess.run([
            sys.executable, '-m', 'pytest', 
            f'tests/{test_file}', 
            '-v',
            '--tb=short',
            '--color=yes'
        ], cwd=project_root, capture_output=True, text=True)
        
        print(result.stdout)
        if result.stderr:
            print("错误信息:")
            print(result.stderr)
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"❌ 运行测试时出错: {e}")
        return False

if __name__ == '__main__':
    if len(sys.argv) > 1:
        # 运行特定测试文件
        test_file = sys.argv[1]
        if not test_file.startswith('test_'):
            test_file = f'test_{test_file}'
        if not test_file.endswith('.py'):
            test_file = f'{test_file}.py'
        
        success = run_specific_test(test_file)
    else:
        # 运行所有测试
        success = run_tests()
    
    sys.exit(0 if success else 1)