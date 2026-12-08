from scraper import fetch_jobs
from excel_manager import append_jobs_to_excel


def run_agent():
    print("🚀 Starting job agent run...")

    jobs_df = fetch_jobs(location="India")

    if jobs_df.empty:
        print("❌ Scraper returned 0 jobs. Stopping agent.")
        return

    append_jobs_to_excel(jobs_df)
    print("✅ Agent run complete.\n")


if __name__ == "__main__":
    run_agent()
