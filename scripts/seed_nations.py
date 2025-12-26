#!/usr/bin/env python3
"""
Seed the database with initial nation data.
Run after migrations: python scripts/seed_nations.py
"""
import sys
sys.path.insert(0, ".")

from src.database import SessionLocal
from src.models import Nation, NationAlias


NATIONS = [
    {
        "key": "rome",
        "display_name": "Roman Empire",
        "color": "#8B0000",
        "category": "empire",
        "region": "mediterranean",
        "founded_year": -753,
        "dissolved_year": 476,
        "wiki_url": "https://en.wikipedia.org/wiki/Roman_Empire",
        "aliases": ["roman_empire", "roman_republic", "spqr"],
    },
]


def seed_nations():
    db = SessionLocal()

    try:
        for nation_data in NATIONS:
            aliases = nation_data.pop("aliases", [])

            # Check if exists
            existing = db.query(Nation).filter(Nation.key == nation_data["key"]).first()
            if existing:
                print(f"Nation '{nation_data['key']}' already exists, skipping")
                continue

            # Create nation
            nation = Nation(**nation_data)
            db.add(nation)
            db.flush()

            # Create aliases
            for alias in aliases:
                db.add(NationAlias(alias=alias, nation_key=nation.key))

            print(f"Created nation: {nation.display_name}")

        db.commit()
        print("Done!")

    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_nations()
