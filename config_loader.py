from dataclasses import dataclass
from typing import List
import yaml


@dataclass
class RedditConfig:
    client_id: str
    client_secret: str
    user_agent: str = "SingingVoiceMonitor/1.0"


@dataclass
class ScanConfig:
    daily_post_limit: int = 20
    scan_time: str = "00:00"


@dataclass
class AppConfig:
    reddit: RedditConfig
    keywords: List[str]
    scan: ScanConfig


def load_config(path: str = "config.yaml") -> AppConfig:
    with open(path, "r") as f:
        data = yaml.safe_load(f)

    reddit = RedditConfig(
        client_id=data["reddit"]["client_id"],
        client_secret=data["reddit"]["client_secret"],
        user_agent=data["reddit"].get("user_agent", "SingingVoiceMonitor/1.0"),
    )
    scan = ScanConfig(
        daily_post_limit=data["scan"].get("daily_post_limit", 20),
        scan_time=data["scan"].get("scan_time", "00:00"),
    )

    return AppConfig(
        reddit=reddit,
        keywords=data["keywords"],
        scan=scan,
    )
