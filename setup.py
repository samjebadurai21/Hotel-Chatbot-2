#!/usr/bin/env python
"""
Setup script for Hotel Reservation Assistant.
Handles environment configuration and database initialization.
"""

import sys
from pathlib import Path


def setup_environment():
    """Set up environment and configuration."""
    project_root = Path(__file__).parent
    env_file = project_root / ".env"
    example_env = project_root / ".env.example"

    if not env_file.exists():
        print("[INFO] Creating .env file...")

        if example_env.exists():
            env_file.write_text(example_env.read_text(encoding="utf-8"), encoding="utf-8")
            print("[OK] .env created from .env.example")
        else:
            print("[ERROR] .env.example not found")
            return False

        print("\n[IMPORTANT] Edit .env and add your OpenAI API key")
        print(f"   Location: {env_file}")
    else:
        print("[OK] .env already exists")

    (project_root / "data").mkdir(exist_ok=True)
    (project_root / "uploads").mkdir(exist_ok=True)
    (project_root / "vectorstore" / "faiss").mkdir(parents=True, exist_ok=True)
    print("[OK] Directories created")

    return True


def initialize_database():
    """Initialize database and create tables."""
    try:
        print("\n[INFO] Initializing database...")

        from app.database.db import Base, engine, Room, SessionLocal

        Base.metadata.create_all(bind=engine)
        print("[OK] Database tables created")

        db = SessionLocal()
        try:
            room_count = db.query(Room).count()

            if room_count == 0:
                print("   Adding sample rooms...")
                sample_rooms = [
                    Room(room_number="101", room_type="Single", price_per_night=100, capacity=1),
                    Room(room_number="102", room_type="Double", price_per_night=150, capacity=2),
                    Room(room_number="103", room_type="Double", price_per_night=150, capacity=2),
                    Room(room_number="201", room_type="Suite", price_per_night=250, capacity=4),
                    Room(room_number="202", room_type="Suite", price_per_night=250, capacity=4),
                ]
                db.add_all(sample_rooms)
                db.commit()
                print(f"   [OK] Added {len(sample_rooms)} sample rooms")
            else:
                print(f"   [OK] Database already has {room_count} rooms")
        finally:
            db.close()

    except Exception as exc:
        print(f"[ERROR] Database initialization error: {exc}")
        return False

    return True


def main():
    """Main setup function."""
    print("Hotel Reservation Assistant - Setup\n")
    print("=" * 50)

    if not setup_environment():
        print("\n[ERROR] Setup failed")
        return 1

    if not initialize_database():
        print("\n[ERROR] Setup failed")
        return 1

    print("\n" + "=" * 50)
    print("[OK] Setup complete!\n")
    print("Next steps:")
    print("   1. Edit .env and add your OpenAI API key")
    print("   2. Run: python main.py")
    print("   3. Open: http://localhost:8000")
    print("   4. Upload a hotel PDF document")
    print("   5. Start chatting!\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
