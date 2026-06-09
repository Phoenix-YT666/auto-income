"""
套利监控模块 (Arbitrage Monitor)
监控加密货币、外汇市场的套利机会。
使用 CCXT 库获取真实交易所数据。
"""

from typing import List, Dict, Optional, Tuple
from datetime import datetime
import json
import os


class ArbitrageMonitor:
    """套利机会监控器"""

    def __init__(self, min_profit_pct: float = 0.5,
                alert_enabled: bool = True,
                auto_execute: bool = False,
                max_position: float = 1000.0):
        """
        Args:
            min_profit_pct: 最小利润率阈值 (%)
            alert_enabled: 是否发送提醒
            auto_execute: 是否自动执行（危险！）
            max_position: 最大单次仓位
        """
        self.min_profit_pct = min_profit_pct
        self.alert_enabled = alert_enabled
        self.auto_execute = auto_execute
        self.max_position = max_position
        self.opportunities_log: List[Dict] = []
        self._exchanges = None

    def scan_crypto_arbitrage(self, exchanges: List[str] = None,
                             symbols: List[str] = None) -> List[Dict]:
        """扫描加密货币跨交易所套利机会

        Args:
            exchanges: 交易所列表 (默认: ["binance","okx","bybit","kraken"])
            symbols: 币对列表 (默认: ["BTC/USDT","ETH/USDT","SOL/USDT","BNB/USDT"])

        Returns:
            套利机会列表 [{symbol, buy_exchange, sell_exchange, buy_price, sell_price, profit_pct, timestamp}]
        """
        exchanges = exchanges or ["binance", "okx", "bybit", "kraken"]
        symbols = symbols or ["BTC/USDT", "ETH/USDT", "SOL/USDT", "BNB/USDT",
                             "XRP/USDT", "DOGE/USDT", "ADA/USDT", "AVAX/USDT"]

        opportunities = []

        try:
            import ccxt

            # 初始化交易所连接
            if self._exchanges is None:
                self._exchanges = {}
                for ex_id in exchanges:
                    try:
                        exchange_class = getattr(ccxt, ex_id)
                        self._exchanges[ex_id] = exchange_class({
                            'enableRateLimit': True,
                            'timeout': 10000,
                        })
                    except Exception as e:
                        print(f"    ⚠️ {ex_id}: 连接失败 ({e})")

            # 获取所有交易所的 ticker 数据
            tickers = {}
            for ex_id, exchange in self._exchanges.items():
                try:
                    tickers[ex_id] = exchange.fetch_tickers(symbols)
                    print(f"    ✓ {ex_id}: 获取 {len(tickers[ex_id])} 个 ticker")
                except Exception as e:
                    print(f"    ⚠️ {ex_id}: 获取 ticker 失败 ({e})")

            # 对每个币对，找最低买价和最高卖价
            for symbol in symbols:
                best_bid = None
                best_ask = None
                best_bid_ex = None
                best_ask_ex = None

                for ex_id, ticker_data in tickers.items():
                    if symbol not in ticker_data:
                        continue

                    ticker = ticker_data[symbol]
                    bid = ticker.get("bid", 0)
                    ask = ticker.get("ask", 0)

                    if bid and ask and bid > 0 and ask > 0:
                        if best_bid is None or ask < best_ask:
                            best_ask = ask
                            best_ask_ex = ex_id
                        if best_bid is None or bid > best_bid:
                            best_bid = bid
                            best_bid_ex = ex_id

                # 计算套利利润
                if (best_bid and best_ask and best_bid_ex != best_ask_ex and
                        best_bid > best_ask):
                    profit_pct = (best_bid - best_ask) / best_ask * 100

                    if profit_pct >= self.min_profit_pct:
                        opp = {
                            "symbol": symbol,
                            "buy_exchange": best_ask_ex,
                            "sell_exchange": best_bid_ex,
                            "buy_price": best_ask,
                            "sell_price": best_bid,
                            "profit_pct": round(profit_pct, 4),
                            "spread": round(best_bid - best_ask, 6),
                            "timestamp": datetime.now().isoformat(),
                        }
                        opportunities.append(opp)
                        self.opportunities_log.append(opp)

        except ImportError:
            print("  ⚠️ ccxt 未安装。请运行: pip install ccxt")
            # 返回模拟数据作为演示
            opportunities = self._get_demo_opportunities()

        return sorted(opportunities, key=lambda x: x["profit_pct"], reverse=True)

    def scan_forex_triangular(self, currencies: List[str] = None) -> List[Dict]:
        """扫描外汇三角套利机会

        原理: A→B→C→A 的循环汇率如果乘积 > 1，则存在套利机会
        """
        # 外汇三角套利需要 OANDA API key
        print("  ⚠️ 外汇套利需要 OANDA/Interactive Brokers API")
        print("  💡 配置 OANDA_API_KEY 环境变量以启用")
        return []

    def alert(self, opportunity: Dict, method: str = "telegram"):
        """发送套利提醒"""
        if not self.alert_enabled:
            return

        msg = (
            f"🔔 发现套利机会!\n"
            f"币对: {opportunity['symbol']}\n"
            f"买入: {opportunity['buy_exchange']} @ ${opportunity['buy_price']}\n"
            f"卖出: {opportunity['sell_exchange']} @ ${opportunity['sell_price']}\n"
            f"利润率: {opportunity['profit_pct']}%\n"
            f"时间: {opportunity['timestamp']}"
        )

        print(f"\n  {msg}")

        # Telegram 通知
        if method == "telegram":
            bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
            chat_id = os.environ.get("TELEGRAM_CHAT_ID")
            if bot_token and chat_id:
                try:
                    import requests
                    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
                    requests.post(url, json={
                        "chat_id": chat_id,
                        "text": msg,
                        "parse_mode": "Markdown",
                    })
                except Exception as e:
                    print(f"  ⚠️ Telegram 通知发送失败: {e}")

    def log_opportunity(self, opp: Dict):
        """记录套利机会"""
        self.opportunities_log.append(opp)

    def export_log(self, output_path: str = "arbitrage_log.json"):
        """导出套利日志"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.opportunities_log, f, ensure_ascii=False, indent=2)
        print(f"  💾 套利日志已保存到: {output_path}")

    def get_stats(self) -> Dict:
        """套利统计数据"""
        if not self.opportunities_log:
            return {"total_opportunities": 0}

        profits = [o["profit_pct"] for o in self.opportunities_log]
        return {
            "total_opportunities": len(self.opportunities_log),
            "best_profit": max(profits),
            "avg_profit": sum(profits) / len(profits),
            "best_opportunity": max(self.opportunities_log, key=lambda x: x["profit_pct"]),
            "recent": self.opportunities_log[-10:],
        }

    def _get_demo_opportunities(self) -> List[Dict]:
        """演示数据（当 CCXT 不可用时）"""
        return [
            {
                "symbol": "BTC/USDT",
                "buy_exchange": "kraken",
                "sell_exchange": "binance",
                "buy_price": 67000.00,
                "sell_price": 67235.50,
                "profit_pct": 0.35,
                "spread": 235.50,
                "timestamp": datetime.now().isoformat(),
                "note": "演示数据 - 安装 ccxt 以获取实时数据",
            },
            {
                "symbol": "ETH/USDT",
                "buy_exchange": "okx",
                "sell_exchange": "bybit",
                "buy_price": 3450.00,
                "sell_price": 3465.00,
                "profit_pct": 0.43,
                "spread": 15.00,
                "timestamp": datetime.now().isoformat(),
                "note": "演示数据 - 安装 ccxt 以获取实时数据",
            },
        ]


def run_arbitrage_scan(markets: str = "crypto", min_profit: float = 0.5,
                      alert: bool = True) -> List[Dict]:
    """运行套利扫描的便捷函数"""
    monitor = ArbitrageMonitor(
        min_profit_pct=min_profit,
        alert_enabled=alert,
    )

    markets_list = markets.split(",")
    all_opps = []

    for market in markets_list:
        market = market.strip()
        if market == "crypto":
            print(f"\n  📊 扫描加密货币套利...")
            opps = monitor.scan_crypto_arbitrage()
            all_opps.extend(opps)

            for opp in opps:
                monitor.alert(opp)
        elif market == "forex":
            print(f"\n  💱 扫描外汇套利...")
            opps = monitor.scan_forex_triangular()
            all_opps.extend(opps)

    return all_opps
