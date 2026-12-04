"""Source C: the banners Notification Center is showing, read from its accessibility tree.

local-fork: this module does not exist upstream. Standard library only (``ctypes``,
through :mod:`dock_ax`'s accessibility layer), Accessibility permission only.

On macOS 27 the Notification Center database no longer yields content, but each
visible banner is a group with subrole ``AXNotificationCenterAlert`` whose direct
children are ``AXStaticText`` values in this order: title (the sender), subtitle
(optional; for a web app it is the site, e.g. ``chat.google.com``) and body.
Observed structure, never content: 3 texts per banner; a banner without subtitle is
read as 2 texts. [SUPUESTO] The app label of a banner without a known site comes from
the group's ``AXDescription`` when it has one.

Limits: Do Not Disturb and a locked screen show no banner, so nothing is read then;
a banner is visible for a few seconds, so the poll is 1 s by default.

Privacy: nothing here logs. Memory: every ``Copy`` value is released; array items are
borrowed.
"""

from __future__ import annotations

import hashlib
import subprocess
from dataclasses import dataclass
from typing import Any, Callable

from . import dock_ax

_ALERT_SUBROLE = "AXNotificationCenterAlert"
_MAX_DEPTH = 12
MAX_TITLE = 120
MAX_BODY = 300

# Web apps (PWAs) are attributed to their browser; the site shown as the subtitle
# names the real app. Extend this table, never guess from the title.
PWA_BY_DOMAIN = {
    "chat.google.com": "Google Chat",
    "mail.google.com": "Gmail",
    "web.whatsapp.com": "WhatsApp",
    "teams.microsoft.com": "Microsoft Teams",
    "teams.live.com": "Microsoft Teams",
    "outlook.office.com": "Outlook",
    "outlook.live.com": "Outlook",
    "app.slack.com": "Slack",
    "web.telegram.org": "Telegram",
    "discord.com": "Discord",
}


@dataclass(frozen=True)
class Banner:
    """One visible banner: the app it is attributed to, the sender and the text."""

    app: str
    title: str
    body: str


def _trim(text: str, limit: int) -> str:
    return "".join(ch for ch in text if ch.isprintable() or ch == "\n").strip()[:limit]


def map_app(subtitle: str, label: str) -> str:
    """The app for a banner: the PWA the subtitle's domain names, else the app label."""
    domain = subtitle.strip().lower()
    return PWA_BY_DOMAIN.get(domain) or dock_ax.clean_name(label)


def banner_from_texts(texts: list[str], label: str) -> Banner | None:
    """A banner from its static texts: ``[title, body]`` or ``[title, subtitle, body]``."""
    if len(texts) < 2:
        return None
    title, body = texts[0], texts[-1]
    subtitle = texts[1] if len(texts) >= 3 else ""
    app = map_app(subtitle, label)
    if not app or not (title.strip() or body.strip()):
        return None
    return Banner(app, _trim(title, MAX_TITLE), _trim(body, MAX_BODY))


def banner_key(banner: Banner, minute: int) -> str:
    """A digest of ``(app, title, body, minute)``: dedupe without keeping the text."""
    raw = "\x1f".join((banner.app, banner.title, banner.body, str(minute)))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def read_banners(ax: dock_ax.Ax, pid: int) -> list[Banner]:
    """Walk the Notification Center windows and return the visible banners."""
    root = ax.create_app(pid)
    out: list[Banner] = []
    try:
        windows = ax.copy_attr(root, "AXWindows")
        if windows is None:
            return out
        try:
            for window in ax.array_items(windows):
                _collect(ax, window, 0, out)
        finally:
            ax.release(windows)
    finally:
        ax.release(root)
    return out


def _collect(ax: dock_ax.Ax, element: Any, depth: int, out: list[Banner]) -> None:
    if dock_ax._text(ax, element, "AXSubrole") == _ALERT_SUBROLE:
        banner = _banner_of(ax, element)
        if banner is not None:
            out.append(banner)
        return
    if depth >= _MAX_DEPTH:
        return
    children = ax.copy_attr(element, "AXChildren")
    if children is None:
        return
    try:
        for child in ax.array_items(children):
            _collect(ax, child, depth + 1, out)
    finally:
        ax.release(children)


def _banner_of(ax: dock_ax.Ax, alert: Any) -> Banner | None:
    children = ax.copy_attr(alert, "AXChildren")
    if children is None:
        return None
    texts: list[str] = []
    try:
        for child in ax.array_items(children):
            if dock_ax._text(ax, child, "AXRole") == "AXStaticText":
                texts.append(dock_ax._text(ax, child, "AXValue") or "")
    finally:
        ax.release(children)
    return banner_from_texts(texts, dock_ax._text(ax, alert, "AXDescription") or "")


_cached_pid: int | None = None


def nc_pid(run: Any = subprocess.run) -> int | None:
    """The Notification Center pid from ``pgrep -x NotificationCenter`` (fixed argv)."""
    try:
        done = run(
            [dock_ax._PGREP, "-x", "NotificationCenter"],
            shell=False,
            capture_output=True,
            text=True,
            timeout=2,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    for line in (done.stdout or "").splitlines():
        if line.strip().isdigit():
            return int(line.strip())
    return None


def read_visible_banners(
    ax_factory: Callable[[], dock_ax.Ax] = dock_ax.CtypesAx,
) -> list[Banner]:
    """The banners on screen now.

    Raises :class:`dock_ax.AxUnavailable` off macOS and :class:`dock_ax.AxDenied`
    without the Accessibility permission. A restarted Notification Center gets its
    pid looked up again once.
    """
    global _cached_pid
    if not dock_ax.accessibility_trusted():
        raise dock_ax.AxDenied("accessibility not granted")
    ax = ax_factory()
    for attempt in (0, 1):
        if _cached_pid is None or attempt == 1:
            _cached_pid = nc_pid()
        if _cached_pid is None:
            return []
        root = ax.create_app(_cached_pid)
        alive = ax.copy_attr(root, "AXWindows")
        ax.release(root)
        if alive is not None:
            ax.release(alive)
            return read_banners(ax, _cached_pid)
    return []
