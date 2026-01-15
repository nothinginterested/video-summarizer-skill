#!/usr/bin/env python3
"""
依赖检查脚本 - 验证所需工具是否已安装
"""

import subprocess
import shutil
import sys
import json


def check_command(cmd: str, version_flag: str = '--version') -> dict:
    """检查命令是否可用"""
    path = shutil.which(cmd)
    if not path:
        return {'installed': False, 'command': cmd}

    try:
        result = subprocess.run([cmd, version_flag],
                                capture_output=True, text=True, timeout=5)
        version = result.stdout.strip() or result.stderr.strip()
        # 取第一行
        version = version.split('\n')[0][:100]
        return {'installed': True, 'command': cmd, 'path': path, 'version': version}
    except Exception:
        return {'installed': True, 'command': cmd, 'path': path, 'version': 'unknown'}


def check_python_package(package: str) -> dict:
    """检查 Python 包是否已安装"""
    try:
        __import__(package)
        return {'installed': True, 'package': package}
    except ImportError:
        return {'installed': False, 'package': package}


def main():
    results = {
        'commands': {},
        'python_packages': {},
        'all_ok': True,
        'missing': []
    }

    # 必需的命令行工具
    required_commands = [
        ('yt-dlp', '--version'),
        ('ffmpeg', '-version'),
    ]

    # 可选的命令行工具
    optional_commands = [
        ('ffprobe', '-version'),
    ]

    # 必需的 Python 包
    required_packages = [
        'openai',  # OpenAI API
    ]

    # 可选的 Python 包（本地 Whisper）
    optional_packages = [
        'whisper',  # 本地 Whisper
    ]

    print("=== 视频总结 Skill 依赖检查 ===\n")

    # 检查命令行工具
    print("必需的命令行工具:")
    for cmd, flag in required_commands:
        result = check_command(cmd, flag)
        results['commands'][cmd] = result
        status = "OK" if result['installed'] else "MISSING"
        print(f"  {cmd}: {status}")
        if result.get('version'):
            print(f"    版本: {result['version']}")
        if not result['installed']:
            results['all_ok'] = False
            results['missing'].append(cmd)

    print("\n可选的命令行工具:")
    for cmd, flag in optional_commands:
        result = check_command(cmd, flag)
        results['commands'][cmd] = result
        status = "OK" if result['installed'] else "未安装"
        print(f"  {cmd}: {status}")

    # 检查 Python 包
    print("\n必需的 Python 包:")
    for pkg in required_packages:
        result = check_python_package(pkg)
        results['python_packages'][pkg] = result
        status = "OK" if result['installed'] else "MISSING"
        print(f"  {pkg}: {status}")
        if not result['installed']:
            results['all_ok'] = False
            results['missing'].append(f"python:{pkg}")

    print("\n可选的 Python 包 (本地转录):")
    for pkg in optional_packages:
        result = check_python_package(pkg)
        results['python_packages'][pkg] = result
        status = "OK" if result['installed'] else "未安装"
        print(f"  {pkg}: {status}")

    # 检查环境变量
    import os
    print("\n环境变量:")
    api_key = os.environ.get('OPENAI_API_KEY')
    if api_key:
        print(f"  OPENAI_API_KEY: 已设置 ({api_key[:8]}...)")
        results['openai_api_key'] = True
    else:
        print("  OPENAI_API_KEY: 未设置 (Whisper API 需要)")
        results['openai_api_key'] = False

    # 总结
    print("\n=== 检查结果 ===")
    if results['all_ok']:
        print("所有必需依赖已安装!")
    else:
        print(f"缺少以下依赖: {', '.join(results['missing'])}")
        print("\n安装命令:")
        if 'yt-dlp' in results['missing']:
            print("  brew install yt-dlp  # 或 pip install yt-dlp")
        if 'ffmpeg' in results['missing']:
            print("  brew install ffmpeg")
        if 'python:openai' in results['missing']:
            print("  pip install openai")

    if not results['openai_api_key']:
        print("\n提示: 如果要使用 Whisper API 转录，请设置 OPENAI_API_KEY:")
        print("  export OPENAI_API_KEY='sk-...'")

    # 输出 JSON 结果
    print("\n" + json.dumps(results, indent=2))

    sys.exit(0 if results['all_ok'] else 1)


if __name__ == '__main__':
    main()
