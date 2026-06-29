"""Token cost tracking and budget management."""

from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.system_extended import ApiUsage


class CostCalculator:
    """Calculate API costs per model."""

    # Cost per 1M tokens (input, output) in USD
    MODEL_PRICING: Dict[str, tuple[float, float]] = {
        "gemini-3.5-flash": (0.35, 0.70),
        "gemini-3.1-pro": (2.50, 5.00),
        "gemini-3.1-flash-lite": (0.10, 0.20),
        "gemini-2.5-flash": (0.35, 0.70),
        "gemini-2.5-pro": (2.50, 5.00),
    }

    @classmethod
    def calculate_cost(cls, model_name: str, tokens_input: int, tokens_output: int) -> float:
        """Calculate cost in USD for a given model and token usage."""
        pricing = cls.MODEL_PRICING.get(model_name, (0.50, 1.00))
        input_cost = (tokens_input / 1_000_000) * pricing[0]
        output_cost = (tokens_output / 1_000_000) * pricing[1]
        return round(input_cost + output_cost, 6)

    @classmethod
    def get_cheapest_model(cls, complexity: str = "standard") -> str:
        """Return the most cost-effective model for a given complexity."""
        if complexity == "simple":
            return settings.gemini_model_lite
        elif complexity == "deep_reasoning":
            return settings.gemini_model_pro
        return settings.gemini_model_flash


class CostTracker:
    """Track and report API usage costs."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def log_usage(
        self,
        user_id: str,
        model_name: str,
        tokens_input: int,
        tokens_output: int,
        endpoint: str,
    ) -> ApiUsage:
        """Log an API usage event."""
        cost = CostCalculator.calculate_cost(model_name, tokens_input, tokens_output)
        usage = ApiUsage(
            user_id=user_id,
            model_name=model_name,
            tokens_input=tokens_input,
            tokens_output=tokens_output,
            cost_usd=cost,
            endpoint=endpoint,
        )
        self.session.add(usage)
        await self.session.commit()
        return usage

    async def get_user_daily_cost(self, user_id: str) -> float:
        """Get total cost for a user today."""
        today = datetime.now(timezone.utc).date()
        result = await self.session.execute(
            select(func.coalesce(func.sum(ApiUsage.cost_usd), 0.0)).where(
                ApiUsage.user_id == user_id,
                func.date(ApiUsage.created_at) == today,
            )
        )
        return float(result.scalar_one())

    async def get_user_monthly_cost(self, user_id: str) -> float:
        """Get total cost for a user this month."""
        now = datetime.now(timezone.utc)
        start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        result = await self.session.execute(
            select(func.coalesce(func.sum(ApiUsage.cost_usd), 0.0)).where(
                ApiUsage.user_id == user_id,
                ApiUsage.created_at >= start_of_month,
            )
        )
        return float(result.scalar_one())

    async def get_usage_breakdown(
        self,
        user_id: str,
        days: int = 30,
    ) -> List[Dict]:
        """Get daily usage breakdown for a user."""
        start_date = datetime.now(timezone.utc) - timedelta(days=days)
        result = await self.session.execute(
            select(
                func.date(ApiUsage.created_at).label("date"),
                ApiUsage.model_name,
                func.sum(ApiUsage.tokens_input).label("total_input"),
                func.sum(ApiUsage.tokens_output).label("total_output"),
                func.sum(ApiUsage.cost_usd).label("total_cost"),
            )
            .where(
                ApiUsage.user_id == user_id,
                ApiUsage.created_at >= start_date,
            )
            .group_by(func.date(ApiUsage.created_at), ApiUsage.model_name)
            .order_by(func.date(ApiUsage.created_at).desc())
        )
        rows = result.all()
        return [
            {
                "date": str(row.date),
                "model": row.model_name,
                "tokens_input": row.total_input,
                "tokens_output": row.total_output,
                "cost_usd": float(row.total_cost),
            }
            for row in rows
        ]

    async def check_budget_alert(self, user_id: str, threshold: float = 10.0) -> bool:
        """Check if user has exceeded daily cost threshold."""
        daily_cost = await self.get_user_daily_cost(user_id)
        return daily_cost >= threshold
