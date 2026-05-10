# =========================================================
# KARMA ADDA AUTO JOB POSTER - FINAL VERSION
# =========================================================

import requests
from bs4 import BeautifulSoup
import json
import os
import pickle
import time

# BLOGGER IMPORTS
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow

# =========================================================
# CONFIGURATION
# =========================================================

SOURCE_URL = "https://frontlinesmedia.in/category/job-notifications/"

# =========================================================
# ADD YOUR BLOG IDS HERE
# Example:
# BLOG_IDS = ["1234567890123456789"]
# =========================================================

BLOG_IDS = ["1234567890123456789"]

SCOPES = ['https://www.googleapis.com/auth/blogger']

POSTED_FILE = "posted_jobs.json"

# =========================================================
# LOAD POSTED LINKS
# =========================================================

if os.path.exists(POSTED_FILE):

    with open(POSTED_FILE, "r") as f:
        posted_links = json.load(f)

else:
    posted_links = []

# =========================================================
# FETCH WEBSITE
# =========================================================

headers = {
    "User-Agent": "Mozilla/5.0"
}

print("Connecting to website...")

response = requests.get(
    SOURCE_URL,
    headers=headers
)

if response.status_code != 200:

    print("Failed to connect website")
    exit()

print("Website Connected Successfully")

# =========================================================
# PARSE HTML
# =========================================================

soup = BeautifulSoup(
    response.text,
    "html.parser"
)

posts = soup.find_all("article")

jobs = []

# =========================================================
# EXTRACT JOB POSTS
# =========================================================

for post in posts:

    try:

        title_tag = post.find("h2")

        if not title_tag:
            continue

        title = title_tag.get_text(strip=True)

        link = post.find("a")["href"]

        summary_tag = post.find("p")

        summary = (
            summary_tag.get_text(strip=True)
            if summary_tag else "No Summary Available"
        )

        # SKIP DUPLICATE POSTS
        if link in posted_links:

            print(f"Already Posted: {title}")
            continue

        jobs.append({
            "title": title,
            "link": link,
            "summary": summary
        })

    except Exception as e:

        print("Extraction Error:", e)

# =========================================================
# SEO TITLE GENERATOR
# =========================================================

def generate_seo_title(title):

    return f"{title} | Apply Now | Latest Jobs 2026"

# =========================================================
# AUTO LABEL GENERATOR
# =========================================================

def generate_labels(title):

    labels = [
        "Latest Jobs",
        "Freshers Jobs",
        "IT Jobs"
    ]

    companies = [
        "TCS",
        "Infosys",
        "Wipro",
        "Accenture",
        "Cognizant",
        "HCL",
        "IBM",
        "Capgemini",
        "Tech Mahindra"
    ]

    for company in companies:

        if company.lower() in title.lower():

            labels.append(f"{company} Jobs")

    return labels

# =========================================================
# BLOGGER AUTHENTICATION
# =========================================================

creds = None

# LOAD EXISTING TOKEN
if os.path.exists("token.pkl"):

    with open("token.pkl", "rb") as token:

        creds = pickle.load(token)

# GENERATE NEW TOKEN
if not creds:

    print("\nStarting Google Authentication...\n")

    flow = InstalledAppFlow.from_client_secrets_file(
        "client_secret.json",
        SCOPES
    )

    creds = flow.run_local_server(
        host='localhost',
        port=8080,
        authorization_prompt_message='Please visit this URL: {url}',
        success_message='Authentication Successful! You can close this tab.',
        open_browser=True
    )

    # SAVE TOKEN
    with open("token.pkl", "wb") as token:

        pickle.dump(creds, token)

    print("\nToken Generated Successfully")

# =========================================================
# CREATE BLOGGER SERVICE
# =========================================================

service = build(
    "blogger",
    "v3",
    credentials=creds
)

print("\nBlogger Connected Successfully")

# =========================================================
# POST TO BLOGSPOT
# =========================================================

for job in jobs:

    try:

        seo_title = generate_seo_title(
            job["title"]
        )

        labels = generate_labels(
            seo_title
        )

        content = f"""
        <h2>{seo_title}</h2>

        <p>{job['summary']}</p>

        <br>

        <a href="{job['link']}" target="_blank">
        Apply Here
        </a>

        <br><br>

        <b>Source:</b> Frontlines Media

        <br><br>

        <b>Posted By:</b> Karma Adda
        """

        post_body = {
            "title": seo_title,
            "content": content,
            "labels": labels
        }

        # POST TO MULTIPLE BLOGS
        for blog_id in BLOG_IDS:

            result = service.posts().insert(
                blogId=blog_id,
                body=post_body,
                isDraft=False
            ).execute()

            print(
                f"Published Successfully → {seo_title}"
            )

        # SAVE POSTED LINK
        posted_links.append(
            job["link"]
        )

        time.sleep(2)

    except Exception as e:

        print("Posting Error:", e)

# =========================================================
# SAVE DUPLICATE LINKS
# =========================================================

with open(POSTED_FILE, "w") as f:

    json.dump(
        posted_links,
        f,
        indent=4
    )

# =========================================================
# COMPLETED
# =========================================================

print("\n====================================")
print("ALL POSTS PUBLISHED SUCCESSFULLY")
print("====================================")