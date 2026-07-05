import asyncio
from datetime import datetime, timezone

from ..repositories.snapshot_repository import SnapshotRepository
from .market_service import scan_bist

class WeeklyService:
    def __init__(self, repository: SnapshotRepository | None = None):
        self.repository = repository or SnapshotRepository()
        self._lock = asyncio.Lock()

    async def refresh(self) -> dict:
        async with self._lock:
            rows = await scan_bist(force=True)
            ranked = sorted(rows, key=lambda x: x.week_change or 0, reverse=True)
            payload = {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "winners": [x.model_dump() for x in ranked[:10]],
                "losers": [x.model_dump() for x in ranked[-10:][::-1]],
            }
            if rows: self.repository.write(payload)
            return payload

    async def get(self) -> dict:
        cached = self.repository.read()
        return cached or await self.refresh()

weekly_service = WeeklyService()

async def friday_snapshot_worker() -> None:
    """Tek süreçli geliştirme için saatlik kontrol. Prod'da aynı iş ayrı scheduler/worker'a taşınır."""
    last_date = None
    while True:
        now = datetime.now()
        if now.weekday() == 4 and now.hour >= 18 and last_date != now.date():
            await weekly_service.refresh(); last_date = now.date()
        await asyncio.sleep(3600)
