from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from db import Post, get_db

router = APIRouter(prefix="/api/posts", tags=["posts"])


@router.get("")
def list_posts(status: str = None, keyword: str = None, db: Session = Depends(get_db)):
    """Return all posts, newest first. Optionally filter by status and/or keyword."""
    query = db.query(Post).order_by(Post.created_utc.desc())
    if status:
        query = query.filter(Post.status == status)
    if keyword:
        query = query.filter(Post.keyword_matched == keyword)
    return [_post_to_dict(p) for p in query.all()]


@router.post("/{post_id}/skip")
def skip_post(post_id: str, db: Session = Depends(get_db)):
    post = db.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    post.status = "skipped"
    db.commit()
    return _post_to_dict(post)


def _post_to_dict(post: Post) -> dict:
    return {
        "id": post.id,
        "title": post.title,
        "body": post.body,
        "url": post.url,
        "author": post.author,
        "subreddit": post.subreddit,
        "subreddit_subscribers": post.subreddit_subscribers,
        "keyword_matched": post.keyword_matched,
        "created_utc": post.created_utc.isoformat() if post.created_utc else None,
        "scanned_at": post.scanned_at.isoformat() if post.scanned_at else None,
        "status": post.status,
    }
