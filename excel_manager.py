import os
from datetime import datetime
import openpyxl
from openpyxl.styles import Font

EXCEL_FILE = "job_tracker.xlsx"
HEADERS = [
    "Title",
    "Company",
    "URL",
    "Location",
    "Source",
    "Search Role",
    "Date Found",
    "Status",
]


def append_jobs_to_excel(jobs_df):
    if jobs_df.empty:
        print("⚠️ No jobs to add to Excel.")
        return 0

    if os.path.exists(EXCEL_FILE):
        wb = openpyxl.load_workbook(EXCEL_FILE)
        ws = wb.active

        header_row = [cell.value for cell in ws[1]]
        if "Status" not in header_row:
            ws.cell(row=1, column=len(header_row) + 1, value="Status")
            header_row.append("Status")
            wb.save(EXCEL_FILE)

        try:
            url_col_idx = header_row.index("URL")
        except ValueError:
            url_col_idx = 2

        existing_urls = set()
        for row in ws.iter_rows(min_row=2):
            if len(row) > url_col_idx and row[url_col_idx].value:
                existing_urls.add(row[url_col_idx].value)
    else:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(HEADERS)
        # Make header bold
        for cell in ws[1]:
            cell.font = Font(bold=True)
        existing_urls = set()

    new_count = 0
    today_date = datetime.now().strftime("%Y-%m-%d")

    for _, job in jobs_df.iterrows():
        # 1. Get the URL and strip any spaces
        url = str(job.get("job_url", "")).strip()

        # 2. Ensure it has https:// so the browser treats it as an external site
        if url and not url.startswith("http://") and not url.startswith("https://"):
            url = "https://" + url

        if url and url not in existing_urls:
            ws.append(
                [
                    job.get("title", "N/A"),
                    job.get("company", "N/A"),
                    url,
                    job.get("location", "N/A"),
                    job.get("site", "N/A"),
                    job.get("search_query", "N/A"),
                    today_date,
                    "New",
                ]
            )
            new_count += 1
            existing_urls.add(url)

            # Make the URL clickable in Excel
            cell = ws.cell(row=ws.max_row, column=3)
            cell.hyperlink = url
            cell.font = Font(color="0000FF", underline="single")

    if new_count > 0:
        wb.save(EXCEL_FILE)
        print(f"📊 Added {new_count} NEW jobs to {EXCEL_FILE}.")
    else:
        print("📊 No new jobs found (all were duplicates).")

    return new_count
