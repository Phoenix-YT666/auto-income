"""收入追踪器 — 记录和分析多来源收入"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from pathlib import Path
import json


class IncomeTracker:
    def __init__(self, data_file: str = "income_records.json"):
        self.data_file = Path(data_file)
        self.records: List[Dict] = []
        self._load()

    def record_income(self, source: str, amount: float, currency: str = "USD",
                     description: str = "", timestamp: Optional[str] = None):
        """记录一笔收入"""
        record = {
            "id": len(self.records) + 1,
            "source": source,
            "amount": amount,
            "currency": currency,
            "description": description,
            "timestamp": timestamp or datetime.now().isoformat(),
        }
        self.records.append(record)
        self._save()
        print(f"  ✅ 记录收入: {source} +${amount:.2f}")

    def get_stats(self, period: str = "month") -> Dict:
        """获取收入统计

        Args:
            period: today/week/month/quarter/year/all
        """
        now = datetime.now()
        cutoff = {
            "today": now - timedelta(days=1),
            "week": now - timedelta(weeks=1),
            "month": now - timedelta(days=30),
            "quarter": now - timedelta(days=90),
            "year": now - timedelta(days=365),
            "all": datetime(2000, 1, 1),
        }.get(period, now - timedelta(days=30))

        filtered = [
            r for r in self.records
            if datetime.fromisoformat(r["timestamp"]) >= cutoff
        ]

        total = sum(r["amount"] for r in filtered)
        by_source = {}
        for r in filtered:
            source = r["source"]
            by_source[source] = by_source.get(source, 0) + r["amount"]

        # 日平均
        days = max(1, (now - cutoff).days)
        daily_avg = total / days

        # 趋势（简单对比）
        mid_point = cutoff + (now - cutoff) / 2
        first_half = sum(r["amount"] for r in filtered
                        if datetime.fromisoformat(r["timestamp"]) < mid_point)
        second_half = sum(r["amount"] for r in filtered
                         if datetime.fromisoformat(r["timestamp"]) >= mid_point)

        trend = "up" if second_half > first_half else ("down" if second_half < first_half else "flat")

        return {
            "period": period,
            "total_income": round(total, 2),
            "daily_average": round(daily_avg, 2),
            "by_source": {k: round(v, 2) for k, v in by_source.items()},
            "trend": trend,
            "record_count": len(filtered),
        }

    def plot_income_trend(self, period: str = "month") -> str:
        """生成收入趋势HTML图表（用 Plotly）"""
        stats = self.get_stats(period)
        try:
            import plotly.graph_objects as go
            import plotly.io as pio

            # 按时间分组
            timeline = {}
            for r in self.records:
                date = r["timestamp"][:10]
                timeline[date] = timeline.get(date, 0) + r["amount"]

            dates = sorted(timeline.keys())
            amounts = [timeline[d] for d in dates]
            cumulative = []
            running = 0
            for a in amounts:
                running += a
                cumulative.append(running)

            fig = go.Figure()
            fig.add_trace(go.Bar(x=dates, y=amounts, name="日收入"))
            fig.add_trace(go.Scatter(x=dates, y=cumulative, name="累计收入",
                                    yaxis="y2", line=dict(color="orange", width=2)))
            fig.update_layout(
                title="收入趋势",
                xaxis_title="日期",
                yaxis_title="日收入 ($)",
                yaxis2=dict(title="累计收入 ($)", overlaying="y", side="right"),
                template="plotly_dark",
            )

            html_path = f"income_trend_{period}.html"
            pio.write_html(fig, html_path)
            return html_path
        except ImportError:
            return "⚠️ plotly 未安装"

    def compare_periods(self, current: str = "month",
                       previous: str = "last_month") -> Dict:
        current_stats = self.get_stats(current)
        return {
            "current": current_stats,
            "change": "comparison available with more data",
        }

    def _load(self):
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.records = json.load(f)
            except Exception:
                self.records = []

    def _save(self):
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.records, f, ensure_ascii=False, indent=2)
