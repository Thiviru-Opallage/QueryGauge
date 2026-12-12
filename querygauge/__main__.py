import argparse

from querygauge.db import initialize_database, make_engine
from querygauge.settings import Settings


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage the QueryGauge database.")
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init-db", help="Create the initial database schema.")
    init.add_argument("--seed-demo", action="store_true", help="Seed an empty database.")
    arguments = parser.parse_args()
    engine = make_engine(Settings.from_env().database_path)
    try:
        initialize_database(engine, demo=arguments.seed_demo)
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
