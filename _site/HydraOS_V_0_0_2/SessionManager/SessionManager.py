import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DRIVERS_DIR = ROOT_DIR / "Data" / "Core" / "Drivers"
sys.path.insert(0, str(DRIVERS_DIR))

from system_discovery_driver import SystemDiscoveryDriver


def main():
    driver = SystemDiscoveryDriver(ROOT_DIR)
    res = driver.run()

    print("=====================================================")
    print(" HYDRA OS v0.0.2 // SYSTEM DISCOVERY & DB SEEDED")
    print("=====================================================")
    print(f" First Use       : {res['first_use']}")
    print(f" Git Repository  : {res['is_git_repo']}")
    print(f" Paths Recorded  : {res['paths_count']}")
    print(f" Drivers Loaded  : {res['drivers_count']}")
    print(f" Tools Available : {', '.join(res['tools_available'])}")
    print("=====================================================")
    input("\nPress ENTER to exit...")


if __name__ == "__main__":
    main()

