"""Phase 6. Publishing, gated entirely by Mom's sign-off (see notification.py +
the Master Plan doc's Sign-Off Workflow). Nothing here should ever be called
without an explicit "Approved" status recorded for that video.

TODO:
  - post_to_youtube(video_path: str, title: str, description: str) -> str
  - post_to_tiktok(video_path: str, caption: str) -> str
  - post_to_instagram(video_path: str, caption: str) -> str
"""


def post_to_youtube(video_path: str, title: str, description: str) -> str:
    raise NotImplementedError


def post_to_tiktok(video_path: str, caption: str) -> str:
    raise NotImplementedError


def post_to_instagram(video_path: str, caption: str) -> str:
    raise NotImplementedError
