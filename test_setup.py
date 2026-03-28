"""
Test script to verify Nova Act SDK is installed and working.
This will open a browser, navigate to a page, and extract the page title.
"""

import os
from dotenv import load_dotenv
from nova_act import NovaAct


# Load API key from .env file
load_dotenv()
api_key = os.getenv("NOVA_ACT_API_KEY")

if not api_key:
    print("ERROR: NOVA_ACT_API_KEY not found. Check your .env file.")
    exit(1)

print("API key loaded successfully!")
print("Starting Nova Act browser session...")

with NovaAct(
    starting_page="https://news.ycombinator.com",
    nova_act_api_key=api_key,
) as nova:
    result = nova.act_get("What is the title of this web page? Return just the title text.")
    print(f"\nPage title: {result.response}")
    print("\nNova Act is working! You're all set.")
