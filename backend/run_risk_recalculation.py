"""Run once from backend: python run_risk_recalculation.py"""

import asyncio
import json

from app.db.session import SessionFactory, engine
from app.services.risk_engine import recalculate_shortage_risks


async def main():
    try:
        async with SessionFactory() as session:
            result = await recalculate_shortage_risks(session)
            print(json.dumps(result, ensure_ascii=False))
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
