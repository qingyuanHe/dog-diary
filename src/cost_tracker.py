"""
API cost tracking and monitoring utilities.
"""
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

# Claude Opus 4.6 pricing (as of 2024)
# https://www.anthropic.com/pricing
PRICING = {
    'input_tokens': 0.015 / 1000,   # $0.015 per 1K input tokens
    'output_tokens': 0.075 / 1000,  # $0.075 per 1K output tokens
}

# Cost warning thresholds
DAILY_COST_WARNING = 5.0  # $5 per day
MONTHLY_COST_WARNING = 50.0  # $50 per month


class CostTracker:
    """Track API usage and costs."""

    def __init__(self, data_file: str = "data/api_costs.json"):
        self.data_file = Path(data_file)
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_data_file()

    def _ensure_data_file(self):
        """Ensure the data file exists."""
        if not self.data_file.exists():
            self._save_data({'entries': [], 'summary': {}})

    def _load_data(self) -> dict:
        """Load cost data from file."""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load cost data: {str(e)}")
            return {'entries': [], 'summary': {}}

    def _save_data(self, data: dict):
        """Save cost data to file."""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save cost data: {str(e)}")

    def track_api_call(
        self,
        operation: str,
        input_tokens: int,
        output_tokens: int,
        metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Track an API call and calculate cost.

        Args:
            operation: Name of the operation (e.g., "analyze_image", "generate_title")
            input_tokens: Number of input tokens used
            output_tokens: Number of output tokens used
            metadata: Optional metadata about the call

        Returns:
            Dict with cost information
        """
        # Calculate cost
        input_cost = input_tokens * PRICING['input_tokens']
        output_cost = output_tokens * PRICING['output_tokens']
        total_cost = input_cost + output_cost

        # Create entry
        entry = {
            'timestamp': datetime.now().isoformat(),
            'operation': operation,
            'input_tokens': input_tokens,
            'output_tokens': output_tokens,
            'total_tokens': input_tokens + output_tokens,
            'input_cost': round(input_cost, 6),
            'output_cost': round(output_cost, 6),
            'total_cost': round(total_cost, 6),
            'metadata': metadata or {}
        }

        # Save entry
        data = self._load_data()
        data['entries'].append(entry)
        self._save_data(data)

        logger.info(
            f"API call tracked: {operation}, "
            f"tokens={input_tokens}+{output_tokens}, "
            f"cost=${total_cost:.6f}"
        )

        return entry

    def get_summary(self, days: Optional[int] = None) -> Dict:
        """
        Get cost summary.

        Args:
            days: Number of days to include (None for all time)

        Returns:
            Dict with summary statistics
        """
        data = self._load_data()
        entries = data['entries']

        # Filter by date if specified
        if days is not None:
            cutoff = datetime.now().timestamp() - (days * 24 * 60 * 60)
            entries = [
                e for e in entries
                if datetime.fromisoformat(e['timestamp']).timestamp() > cutoff
            ]

        if not entries:
            return {
                'total_calls': 0,
                'total_tokens': 0,
                'total_cost': 0.0,
                'by_operation': {}
            }

        # Calculate totals
        total_calls = len(entries)
        total_tokens = sum(e['total_tokens'] for e in entries)
        total_cost = sum(e['total_cost'] for e in entries)

        # Group by operation
        by_operation = {}
        for entry in entries:
            op = entry['operation']
            if op not in by_operation:
                by_operation[op] = {
                    'calls': 0,
                    'tokens': 0,
                    'cost': 0.0
                }
            by_operation[op]['calls'] += 1
            by_operation[op]['tokens'] += entry['total_tokens']
            by_operation[op]['cost'] += entry['total_cost']

        # Round costs
        for op in by_operation:
            by_operation[op]['cost'] = round(by_operation[op]['cost'], 6)

        return {
            'total_calls': total_calls,
            'total_tokens': total_tokens,
            'total_cost': round(total_cost, 6),
            'by_operation': by_operation,
            'period_days': days
        }

    def check_warnings(self) -> List[str]:
        """
        Check if cost thresholds are exceeded.

        Returns:
            List of warning messages
        """
        warnings = []

        # Check daily cost
        daily_summary = self.get_summary(days=1)
        if daily_summary['total_cost'] > DAILY_COST_WARNING:
            warnings.append(
                f"⚠️ 今日 API 成本已超过 ${DAILY_COST_WARNING:.2f} "
                f"(当前: ${daily_summary['total_cost']:.2f})"
            )

        # Check monthly cost
        monthly_summary = self.get_summary(days=30)
        if monthly_summary['total_cost'] > MONTHLY_COST_WARNING:
            warnings.append(
                f"⚠️ 本月 API 成本已超过 ${MONTHLY_COST_WARNING:.2f} "
                f"(当前: ${monthly_summary['total_cost']:.2f})"
            )

        return warnings


# Global cost tracker instance
_cost_tracker = None


def get_cost_tracker() -> CostTracker:
    """Get the global cost tracker instance."""
    global _cost_tracker
    if _cost_tracker is None:
        _cost_tracker = CostTracker()
    return _cost_tracker
