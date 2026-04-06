"""Seed the database with mock data by running the full pipeline."""

import asyncio

from pipelines.orchestrator import full_pipeline


async def seed() -> None:
    """Run the full pipeline to populate the database."""
    result = await full_pipeline()
    print(f"Seeding complete: {result}")


if __name__ == "__main__":
    asyncio.run(seed())
