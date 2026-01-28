import json
import os
import random
import smtplib
import sys
from email.message import EmailMessage
import re

from google import genai
from google.cloud import storage

TOPICS = [
    "Binary Search on Answer",
    "Ternary Search",
    "Meet in the Middle",
    "Monotonic Stack",
    "Monotonic Queue",
    "Next Greater / Smaller Element Patterns",
    "Two Pointers",
    "Sliding Window (Variable Length)",
    "Sliding Window (Fixed Length)",
    "Prefix Sums",
    "Difference Array",
    "Range Query Optimization",
    "Offline Queries",
    "BFS on Graphs",
    "DFS on Graphs",
    "Multi-Source BFS",
    "Topological Sort",
    "Cycle Detection in Graphs",
    "Shortest Path Algorithms",
    "Dijkstra's Algorithm",
    "Bellman-Ford Algorithm",
    "Floyd-Warshall Algorithm",
    "Minimum Spanning Tree",
    "Strongly Connected Components",
    "DFS on Trees",
    "Binary Lifting (LCA)",
    "Tree Diameter",
    "Euler Tour Technique",
    "Heavy Light Decomposition",
    "Union Find (Disjoint Set Union)",
    "Segment Tree",
    "Lazy Propagation",
    "Fenwick Tree (Binary Indexed Tree)",
    "Sparse Table",
    "Ordered Set / Order Statistics Tree",
    "Heap / Priority Queue",
    "Greedy Scheduling",
    "Interval Greedy Problems",
    "Sweep Line Algorithm",
    "Dynamic Programming on Subsequences",
    "Dynamic Programming on Strings",
    "Dynamic Programming on Trees",
    "Bitmask DP",
    "Digit DP",
    "Knapsack Variants",
    "KMP String Matching",
    "Z Algorithm",
    "Rolling Hash",
    "Trie-based String Search",
    "Bitmasking Techniques",
    "Subset Enumeration",
    "XOR-based Algorithms",
    "Kadane's Algorithm",
    "Moore's Voting Algorithm",
    "Reservoir Sampling"
]

HISTORY_FILE = os.getenv(
    "HISTORY_FILE",
    os.path.join(os.getenv("TMPDIR", "/tmp"), "topic_history.json"),
)
HISTORY_GCS_BUCKET = os.getenv("HISTORY_GCS_BUCKET")
HISTORY_GCS_BLOB = os.getenv("HISTORY_GCS_BLOB", "topic_history.json")
MAX_HISTORY = 5


def load_history(path):
    if HISTORY_GCS_BUCKET:
        try:
            client = storage.Client()
            bucket = client.bucket(HISTORY_GCS_BUCKET)
            blob = bucket.blob(HISTORY_GCS_BLOB)
            if not blob.exists():
                return []
            data = json.loads(blob.download_as_text())
            if isinstance(data, list):
                return [str(x) for x in data]
        except Exception:
            return []
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return [str(x) for x in data]
    except (json.JSONDecodeError, OSError):
        return []
    return []


def save_history(path, stack):
    if HISTORY_GCS_BUCKET:
        try:
            client = storage.Client()
            bucket = client.bucket(HISTORY_GCS_BUCKET)
            blob = bucket.blob(HISTORY_GCS_BLOB)
            blob.upload_from_string(json.dumps(stack, indent=2), content_type="application/json")
            return
        except Exception:
            return
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(stack, f, indent=2)
    except OSError:
        pass


def choose_topic(history):
    available = [t for t in TOPICS if t not in history]
    if not available:
        history.clear()
        available = TOPICS[:]
    topic = random.choice(available)
    history.append(topic)
    if len(history) > MAX_HISTORY:
        history.pop(0)
    return topic


def build_prompt(topic, output_format):
    if output_format == "html":
        return f"""
Write a one-page educational article about the DSA topic: {topic}.

Output format: clean HTML only (no Markdown, no code fences).
Use <h2>, <h3>, <p>, <ul>, <ol>, <li>, <strong>, <em>.
Do not include <html>, <head>, or <body> tags.
Keep it concise and readable (about 500-700 words).

Content requirements:
- Explain the meaning and intuition.
- Define key terms involved.
- Provide a clear example problem.
- Give a good solution with step-by-step reasoning.
- Include time and space complexity.
- No fluff, no marketing, no external links.
""".strip()

    return f"""
Write a one-page educational article about the DSA topic: {topic}.

Output format: Markdown (no code fences).
Use headings, short paragraphs, and lists for readability.
Keep it concise and readable (about 500-700 words).

Content requirements:
- Explain the meaning and intuition.
- Define key terms involved.
- Provide a clear example problem.
- Give a good solution with step-by-step reasoning.
- Include time and space complexity.
- No fluff, no marketing, no external links.
""".strip()


def get_api_key():
    return os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")


def load_dotenv(path=".env.local"):
    if not os.path.exists(path):
        return
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip().strip('"').strip("'")
                if key and key not in os.environ:
                    os.environ[key] = value
    except OSError:
        pass


def get_email_settings():
    sender = os.getenv("SMTP_SENDER")
    recipient = os.getenv("SMTP_RECIPIENT")
    password = os.getenv("SMTP_APP_PASSWORD")
    if not (sender and recipient and password):
        return None
    return {"sender": sender, "recipient": recipient, "password": password}


def strip_html(html):
    text = re.sub(r"<[^>]+>", "", html)
    text = text.replace("&nbsp;", " ").replace("&amp;", "&")
    return text.strip()


def send_email(subject, body, settings):
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = settings["sender"]
    msg["To"] = settings["recipient"]
    if body.lstrip().startswith("<"):
        msg.set_content(strip_html(body))
        msg.add_alternative(body, subtype="html")
    else:
        msg.set_content(body)

    with smtplib.SMTP("smtp.gmail.com", 587) as smtp:
        smtp.starttls()
        smtp.login(settings["sender"], settings["password"])
        smtp.send_message(msg)


def main():
    load_dotenv()
    api_key = get_api_key()
    if not api_key:
        print("Missing API key. Set GOOGLE_API_KEY (or GEMINI_API_KEY).", file=sys.stderr)
        sys.exit(1)

    history = load_history(HISTORY_FILE)
    topic = choose_topic(history)
    save_history(HISTORY_FILE, history)

    email_settings = get_email_settings()
    output_format = "html" if email_settings else "markdown"
    prompt = build_prompt(topic, output_format)
    client = genai.Client(api_key=api_key)
    model_name = "gemini-2.5-flash-lite"

    try:
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )
    except Exception as exc:
        # Try to find a compatible model dynamically if the default is unavailable.
        try:
            models = list(client.models.list())
            candidates = []
            for m in models:
                name = getattr(m, "name", None) or getattr(m, "model", None)
                methods = getattr(m, "supported_methods", None) or []
                if name and "generateContent" in methods:
                    candidates.append(name)
            if candidates:
                model_name = candidates[0]
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
            else:
                raise exc
        except Exception:
            print(f"Generation failed: {exc}", file=sys.stderr)
            sys.exit(1)

    text = response.text.strip() if response and response.text else ""
    if not text:
        print("No content returned by the model.", file=sys.stderr)
        sys.exit(1)

    if email_settings:
        subject = f"Daily DSA Article: {topic}"
        try:
            send_email(subject, text, email_settings)
            print("Email sent.")
        except Exception as exc:
            print(f"Email failed: {exc}", file=sys.stderr)
            sys.exit(1)
    else:
        print(text)


if __name__ == "__main__":
    main()
