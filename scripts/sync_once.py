from app.services.sync import run_sync


if __name__ == "__main__":
    stats = run_sync()
    print("Sync complete:", stats)
