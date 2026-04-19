import math
from datetime import datetime, timezone

import praw

from config_loader import AppConfig
from db import Post, ScanLog


def run_scan(config: AppConfig, db, trigger: str = "scheduled") -> int:
    """
    Scan Reddit for all configured keywords, save new posts (up to daily_post_limit total).
    Returns count of new posts saved.
    """
    reddit = praw.Reddit(
        client_id=config.reddit.client_id,
        client_secret=config.reddit.client_secret,
        user_agent=config.reddit.user_agent,
    )

    limit = config.scan.daily_post_limit
    keywords = config.keywords
    per_keyword = math.ceil(limit / len(keywords))

    # Fetch posts per keyword
    keyword_results: list[tuple[str, object]] = []  # (keyword, submission)
    for keyword in keywords:
        results = reddit.subreddit("all").search(keyword, sort="new", limit=per_keyword * 2)
        for submission in results:
            keyword_results.append((keyword, submission))

    # Deduplicate by post ID (across keywords and against DB)
    seen_ids: set[str] = set()
    new_posts_saved = 0
    keyword_counts: dict[str, int] = {kw: 0 for kw in keywords}

    for keyword, submission in keyword_results:
        if new_posts_saved >= limit:
            break
        post_id = submission.id
        if post_id in seen_ids:
            continue
        seen_ids.add(post_id)

        if db.get(Post, post_id):
            continue

        post = Post(
            id=post_id,
            title=submission.title,
            body=submission.selftext or "",
            url=submission.url,
            author=submission.author.name if submission.author else "[deleted]",
            subreddit=f"r/{submission.subreddit.display_name}",
            subreddit_subscribers=submission.subreddit.subscribers,
            keyword_matched=keyword,
            created_utc=datetime.fromtimestamp(submission.created_utc, tz=timezone.utc).replace(tzinfo=None),
            status="new",
        )
        db.add(post)
        keyword_counts[keyword] += 1
        new_posts_saved += 1

    db.commit()

    # Log each keyword searched
    for keyword in keywords:
        log = ScanLog(
            keyword=keyword,
            posts_found=keyword_counts.get(keyword, 0),
            trigger=trigger,
        )
        db.add(log)
    db.commit()

    return new_posts_saved
