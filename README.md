# wordcloud-cli

> Beautiful ASCII word clouds, right in your terminal.

`wordcloud-cli` generates colorful, customizable word cloud visualizations from any text -- no browser, no GUI, no dependencies. Just pipe in text and get a gorgeous word cloud in seconds.

![Demo](https://img.shields.io/badge/python-3.10+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-linux%20%7C%20macOS%20%7C%20WSL-lightgrey.svg)

## Features

- **Six visual styles** -- `list`, `scatter`, `spiral`, `wave`, `big` (ASCII art letters), and `circle` (radial rings)
- **Twelve color palettes** -- ocean, sunset, forest, neon, fire, pastel, mono, rainbow, cyber, autumn, aurora, night
- **Multiple input methods** -- direct text (`--text`), file (`--file`), or stdin pipes
- **JSON output** -- emit ranked word frequencies as JSON with `--json` for scripting and pipelines
- **Customizable** -- control word count, minimum length, extra stop words, output width
- **Config file** -- set defaults in `~/.wordcloudrc`
- **Export** -- save plain-text output with `--export`
- **Zero dependencies** -- pure Python 3.10+, no pip installs needed
- **Beautiful ANSI colors** -- works in any modern terminal

## Quick Start

```bash
# Clone and run
git clone https://github.com/IndraTensei/wordcloud-cli.git
cd wordcloud-cli
python3 wordcloud_cli.py --text "hello world hello python world code"
```

### Install globally

```bash
chmod +x wordcloud_cli.py
sudo cp wordcloud_cli.py /usr/local/bin/wordcloud-cli
wordcloud-cli --text "now available everywhere"
```

## Usage

```bash
wordcloud-cli [OPTIONS]
```

### Input Methods

```bash
# Direct text
wordcloud-cli --text "to be or not to be that is the question"

# From a file
wordcloud-cli --file speech.txt

# From stdin (pipe)
echo "the quick brown fox jumps over the lazy dog" | wordcloud-cli
curl -s https://www.gutenberg.org/files/1342/1342-0.txt | wordcloud-cli --style list | head -30
```

### Styles

```bash
# List with bar charts (default)
wordcloud-cli --file essay.txt --style list

# Scattered word cloud
wordcloud-cli --file essay.txt --style scatter

# Spiral arrangement
wordcloud-cli --file essay.txt --style spiral

# Sine-wave flow
wordcloud-cli --file essay.txt --style wave

# Giant ASCII art letters (top 8 words)
wordcloud-cli --file essay.txt --style big

# Radial rings (most frequent word at center)
wordcloud-cli --file essay.txt --style circle
```

### Palettes

```bash
wordcloud-cli --file essay.txt --palette ocean
wordcloud-cli --file essay.txt --palette sunset
wordcloud-cli --file essay.txt --palette neon
wordcloud-cli --file essay.txt --palette forest
wordcloud-cli --file essay.txt --palette fire
wordcloud-cli --file essay.txt --palette pastel
wordcloud-cli --file essay.txt --palette mono
wordcloud-cli --file essay.txt --palette rainbow     # default
wordcloud-cli --file essay.txt --palette cyber
wordcloud-cli --file essay.txt --palette autumn
wordcloud-cli --file essay.txt --palette aurora
wordcloud-cli --file essay.txt --palette night
```

### Options

| Flag | Description | Default |
|------|-------------|---------|
| `-t, --text TEXT` | Input text directly | -- |
| `-f, --file FILE` | Read from file | -- |
| `-s, --style STYLE` | Visual style | `list` |
| `-p, --palette PAL` | Color palette | `rainbow` |
| `-w, --words N` | Max words to show | `20` |
| `-m, --min-length N` | Minimum word length | `2` |
| `--width N` | Output width (chars) | `80` |
| `--no-stop-words` | Disable stop word filter | off |
| `--extra-stop-words` | Additional stop words (csv) | -- |
| `--export FILE` | Export plain text to file | -- |
| `--json` | Output word frequencies as JSON | off |
| `-V, --version` | Show version | -- |

### Config File

Create `~/.wordcloudrc` to set default options:

```ini
# ~/.wordcloudrc
style=list
palette=aurora
words=30
width=100
min-length=3
```

Command-line arguments override config file values.

### Export

Save the visualization without ANSI color codes:

```bash
wordcloud-cli --file essay.txt --export cloud.txt
```

### JSON output

Emit ranked word frequencies as JSON instead of ASCII art. Handy for
piping into `jq`, dashboards, or other scripts.

```bash
wordcloud-cli --file essay.txt --json
# → [{"rank": 1, "word": "python", "count": 42}, ...]

wordcloud-cli --text "ship it ship it deploy" --json | jq '.[0]'
```

### Filtering

```bash
# Include all words (disable built-in stop words)
wordcloud-cli --text "the the the a a a" --no-stop-words

# Add custom stop words
wordcloud-cli --file essay.txt --extra-stop-words "said,like,just"
```

## Examples

### List style with bar charts
```
  WORD CLOUD
  ──────────────────────────────────────────────────────────

   1. python     ████████████████████████████████ (42)
   2. code       ██████████████████████████ (33)
   3. data       ████████████████████ (25)
   4. program    ████████████████ (20)
   5. function   ████████████ (15)

  20 words shown · 312 total occurrences
```

### Scattered word cloud
```
  WORD CLOUD

        PYTHON                        CODE
                        DATA
              FUNCTION        PROGRAM
     LOOP          CLASS         OBJECT
          VARIABLE      IMPORT
     STRING     LIST        DICTIONARY
        RETURN          MODULE
```
### Wave style

```
  WORD CLOUD

                          CODE
            PYTHON
     FUNCTION        LOOP
                 DATA
       CLASS               PROGRAM
  VARIABLE     LIST
          STRING       IMPORT
                    RETURN
```

### Circle style (radial rings)

```
  WORD CLOUD

            deep

          PREDICT
          MODEL

       LEARN DATA
          network
         TRAIN
```

## Requirements

- Python 3.10+
- A terminal with ANSI color support (any modern terminal)

## Contributing

Contributions are welcome! Here's how to get started:

1. **Fork** the repository
2. **Create a branch**: `git checkout -b feature/amazing-feature`
3. **Make your change** and add a test or example
4. **Commit**: `git commit -m "Add amazing feature"`
5. **Push**: `git push origin feature/amazing-feature`
6. **Open a Pull Request**

### Ideas for contributions

- New visual styles (horizontal flow, circle packing, etc.)
- New color palettes
- Unicode block character rendering for higher "resolution"
- Word cloud as SVG/PNG export
- Interactive mode (live preview while typing)

## License

[MIT](https://opensource.org/licenses/MIT) -- use it, modify it, share it. Have fun!

---

Made with care by [IndraTensei](https://github.com/IndraTensei)
