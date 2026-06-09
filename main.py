"""
💰 自动化赚钱工具集 - 主入口
Automated income generation toolkit with multiple revenue streams.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from auto_income.engine import IncomeEngine


def main():
    parser = argparse.ArgumentParser(
        description="💰 自动化赚钱工具集 - Auto Income Toolkit",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例 (Examples):
  # 启动所有赚钱模块
  python main.py run --modules all

  # 内容创作变现
  python main.py content --platform zhihu --topic 科技

  # 自媒体运营
  python main.py media --platforms toutiao,bilibili,douyin

  # 电商自动化
  python main.py ecommerce --mode dropshipping

  # 套利监控
  python main.py arbitrage --markets crypto,forex

  # 流量变现
  python main.py traffic --niche 编程教程

  # 启动收入仪表盘
  python main.py dashboard
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # === run: 运行赚钱模块 ===
    run_parser = subparsers.add_parser("run", help="运行自动化赚钱模块")
    run_parser.add_argument("--modules", default="all",
                          help="模块列表: content,media,ecommerce,arbitrage,traffic,all")
    run_parser.add_argument("--mode", default="auto", choices=["auto", "manual", "simulate"])
    run_parser.add_argument("--budget", type=float, help="预算限制")
    run_parser.add_argument("--daemon", action="store_true", help="后台持续运行")

    # === content: 内容创作变现 ===
    content_parser = subparsers.add_parser("content", help="内容创作与变现")
    content_parser.add_argument("--platform", default="auto",
                              choices=["auto", "zhihu", "wechat", "toutiao", "jianshu",
                                       "medium", "substack", "wordpress"])
    content_parser.add_argument("--topic", default="auto", help="创作主题")
    content_parser.add_argument("--schedule", default="daily",
                              choices=["hourly", "daily", "weekly", "custom"])
    content_parser.add_argument("--ai_model", default="claude",
                              choices=["claude", "gpt", "local"])
    content_parser.add_argument("--monetize", action="store_true", help="启用变现优化")
    content_parser.add_argument("--translate", help="翻译成其他语言(逗号分隔)")

    # === media: 自媒体运营 ===
    media_parser = subparsers.add_parser("media", help="自媒体多平台运营")
    media_parser.add_argument("--platforms", default="auto",
                            help="平台: toutiao,bilibili,douyin,kuaishou,xiaohongshu,youtube,tiktok")
    media_parser.add_argument("--niche", default="auto", help="内容领域")
    media_parser.add_argument("--schedule", default="smart", help="发布策略")
    media_parser.add_argument("--cross-post", action="store_true", help="一键分发到多平台")
    media_parser.add_argument("--analytics", action="store_true", help="查看数据分析")

    # === ecommerce: 电商自动化 ===
    ecom_parser = subparsers.add_parser("ecommerce", help="电商自动化运营")
    ecom_parser.add_argument("--mode", default="dropshipping",
                           choices=["dropshipping", "affiliate", "print_on_demand",
                                    "digital_products", "course", "saas_template"])
    ecom_parser.add_argument("--platform", default="auto")
    ecom_parser.add_argument("--products", help="产品列表文件")
    ecom_parser.add_argument("--price-range", help="价格区间,如 50-500")
    ecom_parser.add_argument("--auto-list", action="store_true", help="自动上架")
    ecom_parser.add_argument("--optimize", action="store_true", help="优化标题和描述")

    # === arbitrage: 套利监控 ===
    arb_parser = subparsers.add_parser("arbitrage", help="套利机会监控")
    arb_parser.add_argument("--markets", default="crypto",
                          help="市场: crypto,forex,nft,amazon,ebay,combined")
    arb_parser.add_argument("--min-profit", type=float, default=0.5, help="最小利润率(%)")
    arb_parser.add_argument("--alert", action="store_true", help="发现机会时发送提醒")
    arb_parser.add_argument("--auto-execute", action="store_true", help="自动执行套利(谨慎!)")
    arb_parser.add_argument("--max-position", type=float, help="最大仓位")

    # === traffic: 流量获取 ===
    traffic_parser = subparsers.add_parser("traffic", help="流量获取与变现")
    traffic_parser.add_argument("--niche", required=True, help="领域/利基市场")
    traffic_parser.add_argument("--strategy", default="seo",
                              choices=["seo", "social", "paid_ads", "affiliate", "email", "combined"])
    traffic_parser.add_argument("--language", default="zh", choices=["zh", "en", "multi"])
    traffic_parser.add_argument("--budget", type=float, help="广告预算")
    traffic_parser.add_argument("--target", help="目标网站/页面")

    # === dashboard: 收入仪表盘 ===
    dash_parser = subparsers.add_parser("dashboard", help="收入仪表盘")
    dash_parser.add_argument("--port", type=int, default=8080)
    dash_parser.add_argument("--host", default="127.0.0.1")

    # === stats: 收入统计 ===
    stats_parser = subparsers.add_parser("stats", help="收入统计分析")
    stats_parser.add_argument("--period", default="month",
                            choices=["today", "week", "month", "quarter", "year", "all"])
    stats_parser.add_argument("--export", help="导出路径")
    stats_parser.add_argument("--breakdown", action="store_true", help="按来源细分")

    # === strategy: AI策略建议 ===
    strategy_parser = subparsers.add_parser("strategy", help="AI赚钱策略建议")
    strategy_parser.add_argument("--skill", help="你的技能(逗号分隔)")
    strategy_parser.add_argument("--budget", type=float, help="可用资金")
    strategy_parser.add_argument("--time", help="可用时间: full_time/part_time/weekend")
    strategy_parser.add_argument("--goal", help="收入目标")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    engine = IncomeEngine()

    if args.command == "run":
        print("🚀 启动自动化赚钱系统...")
        modules = args.modules.split(",")
        engine.run_modules(
            modules=modules,
            mode=args.mode,
            budget=args.budget,
            daemon=args.daemon,
        )

    elif args.command == "content":
        print(f"📝 启动内容创作变现...")
        result = engine.content_monetization(
            platform=args.platform,
            topic=args.topic,
            schedule=args.schedule,
            ai_model=args.ai_model,
            monetize=args.monetize,
            translate=args.translate,
        )
        engine.print_content_plan(result)

    elif args.command == "media":
        print("📱 启动自媒体运营...")
        result = engine.media_operation(
            platforms=args.platforms,
            niche=args.niche,
            schedule=args.schedule,
            cross_post=args.cross_post,
            analytics=args.analytics,
        )
        engine.print_media_plan(result)

    elif args.command == "ecommerce":
        print("🛒 启动电商自动化...")
        result = engine.ecommerce_automation(
            mode=args.mode,
            platform=args.platform,
            products=args.products,
            price_range=args.price_range,
            auto_list=args.auto_list,
            optimize=args.optimize,
        )
        engine.print_ecommerce_plan(result)

    elif args.command == "arbitrage":
        print("📊 启动套利监控...")
        engine.start_arbitrage_monitor(
            markets=args.markets,
            min_profit=args.min_profit,
            alert=args.alert,
            auto_execute=args.auto_execute,
            max_position=args.max_position,
        )

    elif args.command == "traffic":
        print(f"📈 启动流量获取...")
        result = engine.traffic_acquisition(
            niche=args.niche,
            strategy=args.strategy,
            language=args.language,
            budget=args.budget,
            target=args.target,
        )
        engine.print_traffic_plan(result)

    elif args.command == "dashboard":
        print(f"📊 启动收入仪表盘: http://{args.host}:{args.port}")
        engine.launch_dashboard(host=args.host, port=args.port)

    elif args.command == "stats":
        result = engine.income_stats(
            period=args.period,
            export_path=args.export,
            breakdown=args.breakdown,
        )
        engine.print_stats(result)

    elif args.command == "strategy":
        skills = args.skill.split(",") if args.skill else []
        result = engine.ai_strategy(
            skills=skills,
            budget=args.budget,
            time=args.time,
            goal=args.goal,
        )
        engine.print_strategy(result)


if __name__ == "__main__":
    main()
