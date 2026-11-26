"""Phase 6. Sends Mom a preview link when a video finishes generating, and
reads back her decision (Approved / Edit Request / Rejected) from the tracker
sheet (see Master Plan doc's Sign-Off Workflow).

notify_ready_for_review() is implemented (Telegram). poll_signoff_status() is
still a stub — it reads from the Google Sheets tracker, which needs
GOOGLE_SHEETS_CREDENTIALS (a service-account JSON) that isn't set up yet.
"""

import asyncio
import os

from telegram import Bot


def _bot_token() -> str:
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN is not set. Add it to your .env file before "
            "calling notify_ready_for_review()."
        )
    return token


def _chat_id() -> str:
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    if not chat_id:
        raise RuntimeError(
            "TELEGRAM_CHAT_ID is not set. Add it to your .env file before "
            "calling notify_ready_for_review()."
        )
    return chat_id


async def _send(text: str) -> None:
    async with Bot(token=_bot_token()) as bot:
        await bot.send_message(chat_id=_chat_id(), text=text)


def notify_ready_for_review(video_path: str, preview_url: str) -> None:
    text = (
        "A new video is ready for review.\n\n"
        f"Preview: {preview_url}\n"
        f"Local file: {video_path}\n\n"
        "Reply Approved / Edit Request / Rejected in the tracker sheet."
    )
    asyncio.run(_send(text))


_VALID_STATUSES = {"approved", "edit_request", "rejected", "pending"}


def _tracker_worksheet():
    import gspread

    creds_path = os.environ.get("GOOGLE_SHEETS_CREDENTIALS")
    spreadsheet_id = os.environ.get("GOOGLE_SHEETS_SPREADSHEET_ID")
    if not creds_path:
        raise RuntimeError(
            "GOOGLE_SHEETS_CREDENTIALS is not set. Add the path to your service "
            "account JSON to .env before calling poll_signoff_status()."
        )
    if not spreadsheet_id:
        raise RuntimeError(
            "GOOGLE_SHEETS_SPREADSHEET_ID is not set. Add the tracker sheet's ID "
            "to .env before calling poll_signoff_status()."
        )

    client = gspread.service_account(filename=creds_path)
    return client.open_by_key(spreadsheet_id).sheet1


def poll_signoff_status(topic_id: str) -> str:
    """Looks up `topic_id` in the tracker sheet's "topic_id" column and returns
    its "status" column value, normalized to one of _VALID_STATUSES. The sheet
    is expected to have a header row including at least "topic_id" and "status".
    """
    worksheet = _tracker_worksheet()
    rows = worksheet.get_all_records()

    for row in rows:
        if str(row.get("topic_id")) == str(topic_id):
            status = str(row.get("status", "pending")).strip().lower().replace(" ", "_")
            if status not in _VALID_STATUSES:
                raise ValueError(
                    f"Tracker sheet has an unrecognized status {status!r} for "
                    f"topic_id {topic_id!r} — expected one of {_VALID_STATUSES}"
                )
            return status

    raise KeyError(f"No row found for topic_id {topic_id!r} in the tracker sheet")
