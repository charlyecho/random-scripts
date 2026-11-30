#!/usr/bin/env python3
"""Affiche la piste en cours (MPRIS) pour xfce4-genmon-plugin.

Usage : xfce4-now-playing.py            -> sortie genmon
        xfce4-now-playing.py click      -> clic simple : lecture/pause,
                                           double clic : piste suivante
"""
import os
import sys
import time
from html import escape

from gi.repository import Gio, GLib

MAX_LEN = 60
MPRIS_PREFIX = "org.mpris.MediaPlayer2."
PLAYER_PATH = "/org/mpris/MediaPlayer2"
PLAYER_IFACE = "org.mpris.MediaPlayer2.Player"
DOUBLE_CLICK_DELAY = 0.4  # secondes
CLICK_FILE = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"),
                          "xfce4-now-playing.click")


def call(bus, dest, path, iface, method, args=None, reply=None):
    return bus.call_sync(dest, path, iface, method, args,
                         GLib.VariantType(reply) if reply else None,
                         Gio.DBusCallFlags.NONE, 1000, None)


def players(bus):
    names = call(bus, "org.freedesktop.DBus", "/org/freedesktop/DBus",
                 "org.freedesktop.DBus", "ListNames", reply="(as)").unpack()[0]
    for name in names:
        if not name.startswith(MPRIS_PREFIX):
            continue
        try:
            props = call(bus, name, PLAYER_PATH, "org.freedesktop.DBus.Properties",
                         "GetAll", GLib.Variant("(s)", (PLAYER_IFACE,)),
                         reply="(a{sv})").unpack()[0]
        except GLib.Error:
            continue
        yield name, props


def active_player(bus):
    """Lecteur en lecture en priorité, sinon un lecteur en pause."""
    best = None
    for name, props in players(bus):
        status = props.get("PlaybackStatus")
        if status == "Playing":
            return name, props
        if status == "Paused" and best is None:
            best = (name, props)
    return best


def shorten(text):
    return text if len(text) <= MAX_LEN else text[:MAX_LEN - 1] + "…"


def handle_click(bus):
    """genmon ne distingue pas le double clic : on le détecte nous-mêmes.

    Le premier clic dépose un jeton et attend DOUBLE_CLICK_DELAY ; si un
    second clic arrive entre-temps, il consomme le jeton et passe à la piste
    suivante, sinon le premier clic fait lecture/pause.
    """
    now = time.monotonic()
    try:
        with open(CLICK_FILE) as f:
            previous = float(f.read())
    except (OSError, ValueError):
        previous = None

    if previous is not None and now - previous < DOUBLE_CLICK_DELAY:
        os.remove(CLICK_FILE)
        action = "Next"
    else:
        token = repr(now)
        with open(CLICK_FILE, "w") as f:
            f.write(token)
        time.sleep(DOUBLE_CLICK_DELAY)
        try:
            with open(CLICK_FILE) as f:
                if f.read() != token:
                    return  # un autre clic a pris le relais
            os.remove(CLICK_FILE)
        except OSError:
            return  # consommé par un double clic
        action = "PlayPause"

    found = active_player(bus)
    if found:
        call(bus, found[0], PLAYER_PATH, PLAYER_IFACE, action)


def main():
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)

    if len(sys.argv) > 1 and sys.argv[1] == "click":
        handle_click(bus)
        return

    found = active_player(bus)

    if not found:
        print("<txt></txt>")
        return

    name, props = found
    meta = props.get("Metadata", {})
    artist = ", ".join(meta.get("xesam:artist") or []) or "Artiste inconnu"
    title = meta.get("xesam:title") or "Titre inconnu"
    album = meta.get("xesam:album") or ""
    icon = "▶" if props.get("PlaybackStatus") == "Playing" else "⏸"

    label = shorten(f"{artist} – {title}")
    tooltip = f"{title}\n{artist}" + (f"\n{album}" if album else "")
    tooltip += f"\n\n({name[len(MPRIS_PREFIX):]} — clic : lecture/pause, double clic : suivante)"

    print(f"<txt> {icon} {escape(label)} </txt>")
    print(f"<tool>{escape(tooltip)}</tool>")
    print(f"<txtclick>{sys.executable} {os.path.abspath(__file__)} click</txtclick>")


if __name__ == "__main__":
    main()
