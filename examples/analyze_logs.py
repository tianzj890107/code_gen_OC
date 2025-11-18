"""分析 LLM 调用日志的示例脚本"""

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List


def load_jsonl(file_path: Path) -> List[Dict]:
    """加载 JSONL 文件

    Args:
        file_path: JSONL 文件路径

    Returns:
        日志记录列表
    """
    logs = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            logs.append(json.loads(line))
    return logs


def analyze_llm_calls(logs: List[Dict]):
    """分析 LLM 调用统计信息

    Args:
        logs: 日志记录列表
    """
    # 过滤出 LLM 调用记录
    llm_calls = [log for log in logs if log.get("type") == "llm_call"]

    if not llm_calls:
        print("未找到 LLM 调用记录")
        return

    print("\n" + "=" * 80)
    print("LLM 调用统计")
    print("=" * 80)

    # 基本统计
    print(f"\n📊 总调用次数: {len(llm_calls)}")

    # 按 Agent 统计
    agent_counts = Counter(log["agent"] for log in llm_calls)
    print(f"\n👥 按 Agent 统计:")
    for agent, count in agent_counts.most_common():
        print(f"  {agent}: {count} 次")

    # 按模型统计
    model_counts = Counter(
        f"{log['provider']}/{log['model']}" for log in llm_calls
    )
    print(f"\n🤖 按模型统计:")
    for model, count in model_counts.most_common():
        print(f"  {model}: {count} 次")

    # 耗时统计
    durations = [log["duration"] for log in llm_calls]
    total_duration = sum(durations)
    avg_duration = total_duration / len(durations)
    max_duration = max(durations)
    min_duration = min(durations)

    print(f"\n⏱️ 耗时统计:")
    print(f"  总耗时: {total_duration:.2f} 秒")
    print(f"  平均耗时: {avg_duration:.2f} 秒")
    print(f"  最长耗时: {max_duration:.2f} 秒")
    print(f"  最短耗时: {min_duration:.2f} 秒")

    # 错误统计
    errors = [log for log in llm_calls if log.get("error")]
    print(f"\n❌ 错误统计:")
    print(f"  失败次数: {len(errors)}")
    if errors:
        print(f"  失败率: {len(errors) / len(llm_calls) * 100:.1f}%")
        print(f"\n  错误详情:")
        for i, log in enumerate(errors, 1):
            print(f"    {i}. {log['agent']}: {log['error'][:100]}...")

    # 最耗时的调用
    sorted_calls = sorted(llm_calls, key=lambda x: x["duration"], reverse=True)
    print(f"\n🐌 最耗时的 5 次调用:")
    for i, log in enumerate(sorted_calls[:5], 1):
        print(f"  {i}. {log['agent']} - {log['model']}: {log['duration']:.2f} 秒")

    # Token 使用估算（如果有）
    print(f"\n💰 成本估算:")
    print(f"  总调用次数: {len(llm_calls)}")
    print(f"  总耗时: {total_duration:.2f} 秒")
    print(f"  平均 tokens: {sum(log.get('max_tokens', 0) for log in llm_calls) / len(llm_calls):.0f}")


def analyze_agent_execution(logs: List[Dict]):
    """分析 Agent 执行统计信息

    Args:
        logs: 日志记录列表
    """
    # 过滤出 Agent 执行记录
    agent_logs = [log for log in logs if log.get("type") == "agent_execution"]

    if not agent_logs:
        return

    print("\n" + "=" * 80)
    print("Agent 执行统计")
    print("=" * 80)

    # 成功/失败统计
    success_count = sum(1 for log in agent_logs if log.get("success"))
    failed_count = len(agent_logs) - success_count

    print(f"\n✅ 成功: {success_count} 次")
    print(f"❌ 失败: {failed_count} 次")

    if failed_count > 0:
        print(f"\n失败的 Agent 执行:")
        for log in agent_logs:
            if not log.get("success"):
                print(f"  - {log['agent']} - {log['action']}: {log.get('error', 'Unknown error')}")


def analyze_task_execution(logs: List[Dict]):
    """分析任务执行统计信息

    Args:
        logs: 日志记录列表
    """
    # 过滤出任务执行记录
    task_logs = [log for log in logs if log.get("type") == "task_execution"]

    if not task_logs:
        return

    print("\n" + "=" * 80)
    print("任务执行统计")
    print("=" * 80)

    # 成功/失败统计
    success_count = sum(1 for log in task_logs if log.get("success"))
    failed_count = len(task_logs) - success_count

    print(f"\n📋 总任务数: {len(task_logs)}")
    print(f"✅ 成功: {success_count} 次")
    print(f"❌ 失败: {failed_count} 次")

    # 生成的文件
    all_files = []
    for log in task_logs:
        all_files.extend(log.get("files_generated", []))

    print(f"\n📁 生成文件: {len(all_files)} 个")

    # 耗时统计
    durations = [log["duration"] for log in task_logs]
    total_duration = sum(durations)
    avg_duration = total_duration / len(durations)

    print(f"\n⏱️ 耗时:")
    print(f"  总耗时: {total_duration:.2f} 秒")
    print(f"  平均耗时: {avg_duration:.2f} 秒")

    if failed_count > 0:
        print(f"\n失败的任务:")
        for log in task_logs:
            if not log.get("success"):
                print(f"  - {log['task_name']}: {log.get('error', 'Unknown error')}")


def show_session_summary(logs: List[Dict]):
    """显示会话摘要

    Args:
        logs: 日志记录列表
    """
    # 查找会话摘要
    summary_logs = [log for log in logs if log.get("type") == "session_summary"]

    if not summary_logs:
        return

    print("\n" + "=" * 80)
    print("会话摘要")
    print("=" * 80)

    for summary_log in summary_logs:
        summary = summary_log.get("summary", {})
        print(f"\n输入文件: {summary.get('markdown_file', 'N/A')}")
        print(f"Blueprint: {summary.get('blueprint_path', 'N/A')}")
        print(f"目标目录: {summary.get('target_dir', 'N/A')}")
        print(f"总任务数: {summary.get('total_tasks', 0)}")
        print(f"成功任务: {summary.get('success_tasks', 0)}")
        print(f"失败任务: {summary.get('failed_tasks', 0)}")


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("用法: python analyze_logs.py <日志文件路径>")
        print("\n示例:")
        print("  python analyze_logs.py logs/llm_session_20241117_103015.jsonl")
        sys.exit(1)

    log_file = Path(sys.argv[1])

    if not log_file.exists():
        print(f"错误: 文件不存在: {log_file}")
        sys.exit(1)

    print(f"\n分析日志文件: {log_file}")

    try:
        logs = load_jsonl(log_file)
        print(f"加载了 {len(logs)} 条记录")

        # 分析各个部分
        analyze_llm_calls(logs)
        analyze_agent_execution(logs)
        analyze_task_execution(logs)
        show_session_summary(logs)

        print("\n" + "=" * 80)
        print("分析完成")
        print("=" * 80)

    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

