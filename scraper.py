import pandas as pd
from datetime import datetime, timedelta
from jobdrop import scrape_jobs


def fetch_jobs(location="India", sources=None, results_per_query=25):
    if sources is None:
        sources = ["linkedin", "indeed", "google", "naukri", "dice", "hiring_cafe"]

    search_queries = [
        "Full Stack Engineer",
        "Forward Deployed Engineer",
        "AI Engineer",
        "Frontend Engineer",
        "Python Developer",
    ]

    all_jobs = []

    for query in search_queries:
        print(f"🔍 Searching for '{query}' in '{location}'...")
        try:
            df = scrape_jobs(
                site_name=sources,
                search_term=query,
                location=location,
                results_wanted=results_per_query,
                hours_old=72,  # Only jobs from last 3 days
                job_type="fulltime",
            )
            if not df.empty:
                df["search_query"] = query
                all_jobs.append(df)
                print(f"   ✅ Found {len(df)} raw jobs for '{query}'")
            else:
                print(f"   ⚠️ No jobs found for '{query}'")
        except Exception as e:
            print(f"   ❌ Error searching for '{query}': {e}")

    if not all_jobs:
        return pd.DataFrame()

    combined_df = pd.concat(all_jobs, ignore_index=True)
    print("\n🧹 Applying advanced local filters...")

    # 1. Drop duplicates
    combined_df.drop_duplicates(subset=["job_url"], keep="first", inplace=True)

    # 2. Exclude Internships, Unpaid, Freelance
    exclude_keywords = r"(?i)intern|unpaid|freelance|contract|volunteer"
    combined_df = combined_df[
        ~combined_df["title"].str.contains(exclude_keywords, na=False, regex=True)
    ]
    combined_df = combined_df[
        ~combined_df["company"].str.contains(exclude_keywords, na=False, regex=True)
    ]

    # 3. Filter by Tech Stack
    def match_tech_stack(row):
        title_desc = (
            str(row["title"]).lower() + " " + str(row.get("description", "")).lower()
        )
        query = row["search_query"]

        if query == "Full Stack Engineer":
            return any(
                word in title_desc
                for word in [
                    "angular",
                    "react",
                    "python",
                    "fastapi",
                    "node",
                    "java",
                    "fullstack",
                    "full stack",
                ]
            )
        elif query == "Forward Deployed Engineer":
            return any(
                word in title_desc
                for word in ["python", "ai", "llm", "forward deployed", "fde"]
            )
        elif query == "AI Engineer":
            return any(
                word in title_desc
                for word in [
                    "ai",
                    "llm",
                    "rag",
                    "generative",
                    "machine learning",
                    "python",
                ]
            )
        elif query == "Frontend Engineer":
            return any(
                word in title_desc
                for word in [
                    "angular",
                    "react",
                    "typescript",
                    "frontend",
                    "front end",
                    "ui",
                ]
            )
        elif query == "Python Developer":
            return any(
                word in title_desc
                for word in [
                    "python",
                    "backend",
                    "fastapi",
                    "rest api",
                    "django",
                    "flask",
                ]
            )
        return True

    combined_df = combined_df[combined_df.apply(match_tech_stack, axis=1)]

    # 4. Date Safety Check
    if "date_posted" in combined_df.columns:
        cutoff_date = datetime.now() - timedelta(days=3)
        combined_df["date_posted"] = pd.to_datetime(
            combined_df["date_posted"], errors="coerce"
        )
        combined_df = combined_df[
            (combined_df["date_posted"] >= cutoff_date)
            | (combined_df["date_posted"].isna())
        ]

    print(f"✅ Total unique jobs passing all filters: {len(combined_df)}")
    return combined_df
