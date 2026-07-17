#!/usr/bin/env python3
"""
wordcloud-cli -- Beautiful ASCII word clouds in your terminal.

Generate colorful, customizable word clouds from any text, right from the command line.
Perfect for presentations, social media, or just having fun with words.
"""

import argparse
import re
import os
import sys
import math
import random
from collections import Counter
from pathlib import Path

# ── Color / style helpers ──────────────────────────────────────────────────────

class Colors:
    """ANSI escape codes for terminal colors and styles."""
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    ITALIC  = "\033[3m"
    UNDER   = "\033[4m"

    # Foreground colors
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    GRAY    = "\033[90m"

    # Bright / vivid
    ORANGE  = "\033[38;5;208m"
    PINK    = "\033[38;5;213m"
    LIME    = "\033[38;5;118m"
    TEAL    = "\033[38;5;30m"
    VIOLET  = "\033[38;5;135m"
    GOLD    = "\033[38;5;220m"
    CORAL   = "\033[38;5;209m"
    SKY     = "\033[38;5;117m"
    MINT    = "\033[38;5;121m"
    LAVENDER= "\033[38;5;183m"

    BG_RED    = "\033[41m"
    BG_GREEN  = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE   = "\033[44m"
    BG_MAGENTA= "\033[45m"
    BG_CYAN   = "\033[46m"


# Predefined color palettes
PALETTES = {
    "ocean":    [Colors.CYAN, Colors.BLUE, Colors.TEAL, Colors.SKY, Colors.WHITE],
    "sunset":   [Colors.RED, Colors.ORANGE, Colors.GOLD, Colors.YELLOW, Colors.PINK],
    "forest":   [Colors.GREEN, Colors.LIME, Colors.TEAL, Colors.MINT, Colors.GOLD],
    "neon":     [Colors.PINK, Colors.MAGENTA, Colors.VIOLET, Colors.CYAN, Colors.LIME],
    "fire":     [Colors.RED, Colors.ORANGE, Colors.GOLD, Colors.YELLOW, Colors.CORAL],
    "pastel":   [Colors.PINK, Colors.LAVENDER, Colors.SKY, Colors.MINT, Colors.GOLD],
    "mono":     [Colors.WHITE],
    "rainbow":  [Colors.RED, Colors.ORANGE, Colors.YELLOW, Colors.GREEN, Colors.BLUE, Colors.VIOLET, Colors.PINK],
    "cyber":    [Colors.CYAN, Colors.MAGENTA, Colors.LIME, Colors.PINK, Colors.VIOLET],
    "autumn":   [Colors.RED, Colors.ORANGE, Colors.GOLD, Colors.YELLOW, Colors.CORAL],
    "aurora":   [Colors.VIOLET, Colors.MAGENTA, Colors.CYAN, Colors.TEAL, Colors.MINT, Colors.LAVENDER],
    "night":    [Colors.GRAY, Colors.SKY, Colors.VIOLET, Colors.LAVENDER, Colors.BLUE, Colors.WHITE],
}

# Default stop words to filter out
DEFAULT_STOP_WORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "it", "this", "that", "are", "was",
    "were", "be", "been", "being", "have", "has", "had", "do", "does", "did",
    "will", "would", "could", "should", "may", "might", "shall", "can",
    "not", "no", "nor", "so", "if", "then", "than", "too", "very", "just",
    "about", "above", "after", "again", "all", "also", "am", "any", "as",
    "because", "before", "between", "both", "each", "few", "get", "got",
    "he", "her", "here", "him", "his", "how", "i", "into", "its", "let",
    "me", "more", "most", "my", "new", "now", "only", "other", "our",
    "out", "own", "said", "same", "she", "some", "still", "such", "take",
    "their", "them", "there", "these", "they", "those", "through", "under",
    "up", "us", "use", "want", "way", "we", "well", "what", "when", "where",
    "which", "while", "who", "whom", "why", "you", "your",
}


# ── Config file support ───────────────────────────────────────────────────────

CONFIG_PATH = Path.home() / ".wordcloudrc"


def load_config() -> dict[str, str]:
    """Load default options from ~/.wordcloudrc if it exists.

    Config file format (one per line):
        style=list
        palette=ocean
        words=30
        width=100
        min-length=3
    """
    config: dict[str, str] = {}
    if not CONFIG_PATH.exists():
        return config
    try:
        for line in CONFIG_PATH.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, _, value = line.partition("=")
                config[key.strip()] = value.strip()
    except OSError:
        pass
    return config


# ── Word frequency analysis ───────────────────────────────────────────────────

def tokenize(text: str) -> list[str]:
    """Extract words from text, lowercased."""
    return re.findall(r"[a-zA-Z']+", text.lower())


def count_words(words: list[str], stop_words: set[str] | None = None,
                min_length: int = 2) -> Counter:
    """Count word frequencies, filtering stop words and short words."""
    if stop_words is None:
        stop_words = DEFAULT_STOP_WORDS
    filtered = [w for w in words if w not in stop_words and len(w) >= min_length]
    return Counter(filtered)


# ── ASCII word cloud layout engine ────────────────────────────────────────────

# Block characters for different densities
BLOCK_CHARS = " ░▒▓█"

def _get_block(density: float) -> str:
    """Map 0.0-1.0 density to a block character."""
    idx = min(int(density * (len(BLOCK_CHARS) - 1)), len(BLOCK_CHARS) - 1)
    return BLOCK_CHARS[idx]


def _render_word_block(word: str, width: int, height: int) -> list[str]:
    """
    Render a word as a block of characters (each letter replaced by a block).
    Returns a list of strings (rows).
    """
    rows = []
    for y in range(height):
        row = ""
        for ch in word:
            row += _get_block(random.uniform(0.5, 1.0)) * 2  # double width for aspect
        rows.append(row)
    return rows


def _render_word_outline(word: str, color: str) -> list[str]:
    """
    Render a word in a stylized ASCII box with color.
    Returns list of strings (rows).
    """
    w = len(word) + 4
    top = "┌" + "─" * (w - 2) + "┐"
    mid = f"│ {Colors.BOLD}{color}{word}{Colors.RESET} │"
    bot = "└" + "─" * (w - 2) + "┘"
    return [top, mid, bot]


def _render_word_big(word: str, color: str) -> list[str]:
    """
    Render a word using large ASCII art letters (5 rows tall).
    """
    # Simple 5-row ASCII font
    FONT: dict[str, list[str]] = {
        'a': [" ██ ", "█  █", "████", "█  █", "█  █"],
        'b': ["███ ", "█  █", "███ ", "█  █", "███ "],
        'c': [" ███", "█   ", "█   ", "█   ", " ███"],
        'd': ["███ ", "█  █", "█  █", "█  █", "███ "],
        'e': ["████", "█   ", "███ ", "█   ", "████"],
        'f': ["████", "█   ", "███ ", "█   ", "█   "],
        'g': [" ███", "█   ", "█ ██", "█  █", " ███"],
        'h': ["█  █", "█  █", "████", "█  █", "█  █"],
        'i': ["████", " ██ ", " ██ ", " ██ ", "████"],
        'j': ["   █", "   █", "   █", "█  █", " ██ "],
        'k': ["█  █", "█ █ ", "██  ", "█ █ ", "█  █"],
        'l': ["█   ", "█   ", "█   ", "█   ", "████"],
        'm': ["█   █", "██ ██", "█ █ █", "█   █", "█   █"],
        'n': ["█  █", "██ █", "█ ██", "█  █", "█  █"],
        'o': [" ██ ", "█  █", "█  █", "█  █", " ██ "],
        'p': ["███ ", "█  █", "███ ", "█   ", "█   "],
        'q': [" ██ ", "█  █", "█  █", "█ ██", " ███"],
        'r': ["███ ", "█  █", "███ ", "█ █ ", "█  █"],
        's': [" ███", "█   ", " ██ ", "   █", "███ "],
        't': ["████", " ██ ", " ██ ", " ██ ", " ██ "],
        'u': ["█  █", "█  █", "█  █", "█  █", " ██ "],
        'v': ["█  █", "█  █", "█  █", " ██ ", " ██ "],
        'w': ["█   █", "█   █", "█ █ █", "██ ██", "█   █"],
        'x': ["█  █", " ██ ", " ██ ", " ██ ", "█  █"],
        'y': ["█  █", "█  █", " ██ ", " ██ ", " ██ "],
        'z': ["████", "  █ ", " █  ", "█   ", "████"],
        ' ': ["    ", "    ", "    ", "    ", "    "],
    }

    result = [""] * 5
    for ch in word.lower():
        glyph = FONT.get(ch, ["????", "????", "????", "????", "????"])
        for i in range(5):
            result[i] += glyph[i] + " "
    # Apply color
    colored = [f"{color}{line}{Colors.RESET}" for line in result]
    return colored


# ── Main cloud renderer ────────────────────────────────────────────────────────

def render_cloud(
    word_counts: Counter,
    max_words: int = 20,
    palette_name: str = "rainbow",
    style: str = "scatter",
    width: int = 80,
    min_length: int = 2,
) -> str:
    """
    Render a word cloud as a string.

    Styles:
      - "scatter": Words placed at random positions in a grid, sized by frequency
      - "list":    Words in a ranked list with bar chart
      - "spiral":  Words arranged in a spiral pattern
      - "wave":    Words flowing in a sine-wave pattern
      - "big":     Large ASCII art letters
    """
    palette = PALETTES.get(palette_name, PALETTES["rainbow"])
    top_words = word_counts.most_common(max_words)

    if not top_words:
        return f"{Colors.YELLOW}No words to display. Try providing more text.{Colors.RESET}"

    max_count = top_words[0][1] if top_words else 1

    if style == "list":
        return _render_list(top_words, max_count, palette, width)
    elif style == "big":
        return _render_big(top_words, max_count, palette)
    elif style == "spiral":
        return _render_spiral(top_words, max_count, palette, width)
    elif style == "wave":
        return _render_wave(top_words, max_count, palette, width)
    elif style == "circle":
        return _render_circle(top_words, max_count, palette, width)
    else:
        return _render_scatter(top_words, max_count, palette, width)


def _render_list(top_words: list[tuple[str, int]], max_count: int,
                 palette: list[str], width: int) -> str:
    """Render words as a ranked list with colored bar charts."""
    lines: list[str] = []
    lines.append("")
    lines.append(f"  {Colors.BOLD}{'WORD CLOUD':^{width}}{Colors.RESET}")
    lines.append(f"  {Colors.DIM}{'─' * width}{Colors.RESET}")
    lines.append("")

    max_word_len = max(len(w) for w, _ in top_words)
    bar_max = max(1, width - max_word_len - 20)  # leave room for count

    for i, (word, count) in enumerate(top_words):
        color = palette[i % len(palette)]
        bar_len = max(1, int((count / max_count) * bar_max))
        bar = "█" * bar_len
        pct = count / max_count * 100
        rank = f"{i+1:>2}."
        lines.append(
            f"  {Colors.DIM}{rank}{Colors.RESET} "
            f"{color}{word:<{max_word_len}}{Colors.RESET} "
            f"{color}{bar}{Colors.RESET} "
            f"{Colors.DIM}({count}){Colors.RESET}"
        )

    lines.append("")
    lines.append(f"  {Colors.DIM}{'─' * width}{Colors.RESET}")
    total = sum(c for _, c in top_words)
    lines.append(f"  {Colors.DIM}{len(top_words)} words shown · {total} total occurrences{Colors.RESET}")
    lines.append("")
    return "\n".join(lines)


def _render_scatter(top_words: list[tuple[str, int]], max_count: int,
                    palette: list[str], width: int) -> str:
    """Render words scattered in a 2D grid, sized by frequency."""
    height = min(max(12, len(top_words) + 4), 30)
    grid: list[list[str]] = [[" " for _ in range(width)] for _ in range(height)]
    grid_colors: list[list[str]] = [["" for _ in range(width)] for _ in range(height)]

    random.seed(42)  # reproducible

    for i, (word, count) in enumerate(top_words):
        color = palette[i % len(palette)]
        # Scale font size: bigger words get more visual weight
        # We simulate size by duplicating characters
        scale = max(1, min(3, int(1 + (count / max_count) * 2)))
        display = word.upper() if scale >= 2 else word

        word_len = len(display)
        if word_len > width - 4:
            display = display[:width - 4]
            word_len = len(display)

        # Try to place the word
        placed = False
        for _ in range(200):
            row = random.randint(1, max(1, height - 3))
            col = random.randint(1, max(1, width - word_len - 1))

            # Check if space is free
            overlap = False
            for c in range(max(0, col - 1), min(width, col + word_len + 1)):
                if grid[row][c] != " ":
                    overlap = True
                    break

            if not overlap:
                for j, ch in enumerate(display):
                    grid[row][col + j] = ch
                    grid_colors[row][col + j] = color
                placed = True
                break

        if not placed:
            # Fallback: just put it at the bottom
            row = min(height - 1, i + 1)
            col = 2
            for j, ch in enumerate(display):
                if col + j < width:
                    grid[row][col + j] = ch
                    grid_colors[row][col + j] = color

    # Render grid
    lines: list[str] = []
    lines.append("")
    lines.append(f"  {Colors.BOLD}{'WORD CLOUD':^{width}}{Colors.RESET}")
    lines.append("")

    for r in range(height):
        row_str = "  "
        current_color = ""
        for c in range(width):
            ch = grid[r][c]
            cc = grid_colors[r][c]
            if cc and cc != current_color:
                if current_color:
                    row_str += Colors.RESET
                row_str += cc
                current_color = cc
            row_str += ch
        row_str += Colors.RESET
        lines.append(row_str)

    lines.append("")
    return "\n".join(lines)


def _render_spiral(top_words: list[tuple[str, int]], max_count: int,
                   palette: list[str], width: int) -> str:
    """Render words arranged in an approximate spiral."""
    height = min(max(14, len(top_words) + 6), 30)
    grid: list[list[str]] = [[" " for _ in range(width)] for _ in range(height)]
    grid_colors: list[list[str]] = [["" for _ in range(width)] for _ in range(height)]

    cx, cy = width // 2, height // 2

    for i, (word, count) in enumerate(top_words):
        color = palette[i % len(palette)]
        scale = max(1, min(3, int(1 + (count / max_count) * 2)))
        display = word.upper() if scale >= 2 else word

        word_len = len(display)
        if word_len > width - 4:
            display = display[:width - 4]
            word_len = len(display)

        # Spiral placement
        angle = i * 0.8
        radius = 1.5 * i * 0.6
        placed = False

        for attempt in range(100):
            row = int(cy + radius * math.sin(angle + attempt * 0.1))
            col = int(cx + radius * math.cos(angle + attempt * 0.1) - word_len // 2)

            row = max(1, min(height - 2, row))
            col = max(1, min(width - word_len - 1, col))

            overlap = False
            for c in range(max(0, col - 1), min(width, col + word_len + 1)):
                if grid[row][c] != " ":
                    overlap = True
                    break

            if not overlap:
                for j, ch in enumerate(display):
                    grid[row][col + j] = ch
                    grid_colors[row][col + j] = color
                placed = True
                break

        if not placed:
            row = min(height - 1, 2 + i)
            col = max(1, cx - word_len // 2)
            for j, ch in enumerate(display):
                if col + j < width:
                    grid[row][col + j] = ch
                    grid_colors[row][col + j] = color

    lines: list[str] = []
    lines.append("")
    lines.append(f"  {Colors.BOLD}{'WORD CLOUD':^{width}}{Colors.RESET}")
    lines.append("")

    for r in range(height):
        row_str = "  "
        current_color = ""
        for c in range(width):
            ch = grid[r][c]
            cc = grid_colors[r][c]
            if cc and cc != current_color:
                if current_color:
                    row_str += Colors.RESET
                row_str += cc
                current_color = cc
            row_str += ch
        row_str += Colors.RESET
        lines.append(row_str)

    lines.append("")
    return "\n".join(lines)


def _render_wave(top_words: list[tuple[str, int]], max_count: int,
                 palette: list[str], width: int) -> str:
    """Render words flowing in a sine-wave pattern.

    Words are placed along a sine curve, with font size (upper/lower case)
    reflecting frequency. The result looks like a flowing ribbon of words.
    """
    height = min(max(14, len(top_words) * 2 + 4), 30)
    grid: list[list[str]] = [[" " for _ in range(width)] for _ in range(height)]
    grid_colors: list[list[str]] = [["" for _ in range(width)] for _ in range(height)]

    # Amplitude: how tall the wave is (in rows)
    amplitude = max(3, (height - 4) // 2)
    mid_y = height // 2

    for i, (word, count) in enumerate(top_words):
        color = palette[i % len(palette)]
        scale = max(1, min(3, int(1 + (count / max_count) * 2)))
        display = word.upper() if scale >= 2 else word

        word_len = len(display)
        if word_len > width - 4:
            display = display[:width - 4]
            word_len = len(display)

        # X position: spread words evenly across width
        if len(top_words) > 1:
            spacing = (width - 4) / (len(top_words) - 1)
        else:
            spacing = 0
        x = int(2 + i * spacing)

        if x + word_len >= width:
            x = max(1, width - word_len - 1)

        # Y position: sine wave
        phase = (i / max(1, len(top_words) - 1)) * 2 * math.pi
        y = int(mid_y + amplitude * math.sin(phase))
        y = max(1, min(height - 2, y))

        # Place the word
        for j, ch in enumerate(display):
            if x + j < width:
                grid[y][x + j] = ch
                grid_colors[y][x + j] = color

    # Render grid
    lines: list[str] = []
    lines.append("")
    lines.append(f"  {Colors.BOLD}{'WORD CLOUD':^{width}}{Colors.RESET}")
    lines.append("")

    for r in range(height):
        row_str = "  "
        current_color = ""
        for c in range(width):
            ch = grid[r][c]
            cc = grid_colors[r][c]
            if cc and cc != current_color:
                if current_color:
                    row_str += Colors.RESET
                row_str += cc
                current_color = cc
            row_str += ch
        row_str += Colors.RESET
        lines.append(row_str)

    lines.append("")
    return "\n".join(lines)


def _render_big(top_words: list[tuple[str, int]], max_count: int,
                palette: list[str]) -> str:
    """Render top words in large ASCII art letters."""
    lines: list[str] = []
    lines.append("")
    lines.append(f"  {Colors.BOLD}WORD CLOUD{Colors.RESET}")
    lines.append("")

    for i, (word, count) in enumerate(top_words[:8]):  # max 8 for big mode
        color = palette[i % len(palette)]
        glyph = _render_word_big(word, color)
        for row in glyph:
            lines.append(f"  {row}")
        lines.append(f"  {Colors.DIM}({count} occurrences){Colors.RESET}")
        lines.append("")

    return "\n".join(lines)


def _render_circle(top_words: list[tuple[str, int]], max_count: int,
                   palette: list[str], width: int) -> str:
    """Render words arranged in concentric rings, biggest word in the center.

    The most frequent word sits at the very center, then subsequent words
    are placed on expanding circular rings (frequency descending). The
    result reads like a radial / sunburst word cloud.
    """
    height = min(max(15, len(top_words) // 2 + 8), 40)
    grid: list[list[str]] = [[" " for _ in range(width)] for _ in range(height)]
    grid_colors: list[list[str]] = [["" for _ in range(width)] for _ in range(height)]

    cx, cy = width // 2, height // 2
    max_radius = min(width, height) // 2 - 2

    # Distribute words across rings based on a square-root scale so the
    # denser inner rings get the highest-frequency words.
    n = len(top_words)
    for i, (word, count) in enumerate(top_words):
        color = palette[i % len(palette)]
        scale = max(1, min(3, int(1 + (count / max_count) * 2)))
        display = word.upper() if scale >= 2 else word

        word_len = len(display)
        if word_len > width - 4:
            display = display[:width - 4]
            word_len = len(display)

        radius = int(max_radius * math.sqrt((i + 1) / max(1, n)))
        radius = max(0, min(max_radius, radius))

        # Place the word along the ring at an angle offset by index so the
        # words do not all stack on the same spoke.
        angle = (i * 2.399963)  # golden-angle spacing for even angular spread
        placed = False
        for attempt in range(120):
            a = angle + attempt * 0.18
            col = int(cx + radius * math.cos(a) - word_len / 2)
            row = int(cy - radius * math.sin(a))
            col = max(1, min(width - word_len - 1, col))
            row = max(1, min(height - 2, row))

            overlap = False
            for c in range(max(0, col - 1), min(width, col + word_len + 1)):
                if grid[row][c] != " ":
                    overlap = True
                    break

            if not overlap:
                for j, ch in enumerate(display):
                    grid[row][col + j] = ch
                    grid_colors[row][col + j] = color
                placed = True
                break

        if not placed:
            # Final fallback: scan the target ring at many angles for a free slot.
            for scan in range(360):
                a = angle + scan * (math.pi / 180)
                col = int(cx + radius * math.cos(a) - word_len / 2)
                row = int(cy - radius * math.sin(a))
                col = max(1, min(width - word_len - 1, col))
                row = max(1, min(height - 2, row))
                occ = any(grid[row][c] != " " for c in range(max(0, col - 1), min(width, col + word_len + 1)))
                if not occ:
                    for j, ch in enumerate(display):
                        grid[row][col + j] = ch
                        grid_colors[row][col + j] = color
                    placed = True
                    break

        if not placed:
            # Last resort: drop the word to avoid ugly overlaps.
            pass

    lines: list[str] = []
    lines.append("")
    lines.append(f"  {Colors.BOLD}{'WORD CLOUD':^{width}}{Colors.RESET}")
    lines.append("")

    for r in range(height):
        row_str = "  "
        current_color = ""
        for c in range(width):
            ch = grid[r][c]
            cc = grid_colors[r][c]
            if cc and cc != current_color:
                if current_color:
                    row_str += Colors.RESET
                row_str += cc
                current_color = cc
            row_str += ch
        row_str += Colors.RESET
        lines.append(row_str)

    lines.append("")
    return "\n".join(lines)


# ── CLI entry point ────────────────────────────────────────────────────────────

def build_parser(config: dict[str, str]) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wordcloud-cli",
        description="Generate beautiful ASCII word clouds in your terminal",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  %(prog)s --text "hello world hello python world code"
  %(prog)s --file essay.txt --style list --palette ocean
  %(prog)s --file speech.txt --style big --words 5
  echo "to be or not to be" | %(prog)s --style scatter
  %(prog)s --file essay.txt --style wave --palette aurora

Styles: scatter, list, spiral, wave, big, circle
Palettes: ocean, sunset, forest, neon, fire, pastel, mono, rainbow, cyber, autumn, aurora, night

Config: defaults can be set in ~/.wordcloudrc
""",
    )

    input_group = parser.add_mutually_exclusive_group()
    input_group.add_argument(
        "--text", "-t",
        help="Input text directly",
    )
    input_group.add_argument(
        "--file", "-f",
        help="Read text from a file",
    )

    parser.add_argument(
        "--style", "-s",
        choices=["scatter", "list", "spiral", "wave", "big", "circle"],
        default=config.get("style", "list"),
        help="Visual style (default: list)",
    )
    parser.add_argument(
        "--palette", "-p",
        choices=list(PALETTES.keys()),
        default=config.get("palette", "rainbow"),
        help="Color palette (default: rainbow)",
    )
    parser.add_argument(
        "--words", "-w",
        type=int,
        default=int(config.get("words", "20")),
        help="Maximum number of words to display (default: 20)",
    )
    parser.add_argument(
        "--min-length", "-m",
        type=int,
        default=int(config.get("min-length", "2")),
        help="Minimum word length (default: 2)",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=int(config.get("width", "80")),
        help="Output width in characters (default: 80)",
    )
    parser.add_argument(
        "--no-stop-words",
        action="store_true",
        help="Disable stop word filtering",
    )
    parser.add_argument(
        "--extra-stop-words",
        help="Comma-separated list of additional stop words",
    )
    parser.add_argument(
        "--export",
        help="Export plain text output to a file (no ANSI colors)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output word frequencies as JSON instead of ASCII art",
    )
    parser.add_argument(
        "--version", "-V",
        action="version",
        version="%(prog)s 1.2.0",
    )

    return parser


def main() -> None:
    config = load_config()
    parser = build_parser(config)
    args = parser.parse_args()

    # ── Gather input ──────────────────────────────────────────────────────
    if args.text:
        text = args.text
    elif args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as fh:
                text = fh.read()
        except FileNotFoundError:
            print(f"{Colors.RED}Error: File not found: {args.file}{Colors.RESET}", file=sys.stderr)
            sys.exit(1)
        except IOError as e:
            print(f"{Colors.RED}Error reading file: {e}{Colors.RESET}", file=sys.stderr)
            sys.exit(1)
    elif not sys.stdin.isatty():
        text = sys.stdin.read()
    else:
        # Interactive: prompt for text
        print(f"{Colors.CYAN}Enter text (Ctrl+D to finish):{Colors.RESET}")
        text = sys.stdin.read()

    if not text.strip():
        print(f"{Colors.YELLOW}No text provided. Use --text, --file, or pipe text via stdin.{Colors.RESET}")
        sys.exit(0)

    # ── Process ───────────────────────────────────────────────────────────
    stop_words = set() if args.no_stop_words else DEFAULT_STOP_WORDS.copy()
    if args.extra_stop_words:
        stop_words.update(w.strip().lower() for w in args.extra_stop_words.split(","))

    words = tokenize(text)
    counts = count_words(words, stop_words, args.min_length)

    output = render_cloud(
        counts,
        max_words=args.words,
        palette_name=args.palette,
        style=args.style,
        width=args.width,
    )

    if args.json:
        import json
        data = [
            {"rank": i + 1, "word": w, "count": c}
            for i, (w, c) in enumerate(counts.most_common(args.words))
        ]
        json.dump(data, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        print(output)

    # ── Optional export ───────────────────────────────────────────────────
    if args.export:
        import re as _re
        plain = _re.sub(r"\033\[[0-9;]*m", "", output)
        with open(args.export, "w", encoding="utf-8") as fh:
            fh.write(plain)
        print(f"  {Colors.GREEN}Exported to {args.export}{Colors.RESET}")


if __name__ == "__main__":
    main()
