# DroidVM Tools

**Turn a drawer-dead Android phone into a 24/7 home server you can monitor, script and drive from anywhere — over a clean REST API and a gorgeous CLI.**

DroidVM Tools runs inside [Termux](https://termux.dev) on a retired Android 14 phone (a vivo V2158 in my case) and exposes the whole machine — CPU, memory, disk, battery, Wi-Fi, Tailscale, tmux sessions, processes — as a FastAPI service with live OpenAPI docs, plus a Rich-powered terminal UI. Put it behind Tailscale or a Cloudflare Tunnel and your phone becomes a pocket-sized cloud box with a public status page and a token-protected remote terminal.

## Why it's cool

- **Zero-cost hardware.** The phone you stopped using is an ARM server with a built-in UPS (its battery), Wi-Fi and a 4G failover. This makes it useful.
- **One API for the whole device.** `GET /status` returns system, CPU, memory, battery, network, Wi-Fi, device model and tmux sessions in a single JSON blob — perfect for dashboards and portfolio widgets.
- **Android-native signals.** Battery health, Wi-Fi SSID/RSSI and device model come straight from Termux:API, not just generic `psutil`.
- **A remote terminal with a lock on it.** `POST /terminal` runs real commands in `termux` mode behind a bearer token and a strict allow-list — no shell, no chaining, no substitution — or serves a canned, playful `typescript` mode for public portfolio demos.
- **Graceful on locked-down Android.** Restricted `/proc` reads degrade to `N/A` instead of crashing.

## How it works

```mermaid
flowchart LR
    subgraph Phone["Android phone (Termux)"]
        T["Termux:API<br/>battery · wifi · device"] --> S
        P["psutil + /proc"] --> S
        X["tmux · tailscale CLIs"] --> S
        S["droidvm_tools.tools<br/>system · network · terminal"]
        S --> API["FastAPI server<br/>:8000 /docs"]
        S --> CLI["droidvm-tools CLI<br/>(Typer + Rich)"]
    end
    API -->|Tailscale VPN| Me["Your laptop"]
    API -->|Cloudflare Tunnel| Web["Public status page /<br/>portfolio terminal"]
```

Collectors in `src/droidvm_tools/tools/` gather data from `psutil`, Termux:API and local CLIs; `server.py` wraps each in a JSON endpoint with uniform `{success, data}` envelopes, and `cli.py` renders the same data as Rich tables.

## Quickstart

Works on any Linux/macOS box for development, and on Termux for the real thing. Requires Python 3.12+ and [uv](https://github.com/astral-sh/uv).

```bash
git clone https://github.com/myselfshravan/droidvm-home.git
cd droidvm-home
uv sync

uv run droidvm-tools status        # full status as Rich tables (add --json for JSON)
uv run start-server                # API on http://localhost:8000, docs at /docs
curl -s localhost:8000/status | jq
uv run pytest                      # test suite
```

On the phone, `./setup.sh` bootstraps Termux (packages, SSH, uv), and `./cloudflare_startup.sh` brings up the API and a Cloudflare Tunnel in tmux sessions. See [QUICKSTART.md](QUICKSTART.md), [TERMUX_NOTES.md](TERMUX_NOTES.md) and [cloudflared_tunnel.md](cloudflared_tunnel.md).

### Configuration

Copy `.env.example` to `.env`:

| Variable | Default | Meaning |
| --- | --- | --- |
| `DROIDVM_HOST` | `0.0.0.0` | Bind address (`127.0.0.1` for local only) |
| `DROIDVM_PORT` | `8000` | Port |
| `DROIDVM_RELOAD` | `false` | Auto-reload for development |
| `DROIDVM_API_TOKEN` | _(empty)_ | Bearer token for `termux` mode; empty keeps it disabled |

## API

| Endpoint | What you get |
| --- | --- |
| `GET /status` | Everything below in one call |
| `GET /health`, `GET /` | Liveness and version |
| `GET /system/info` · `/cpu` · `/memory` · `/disk` · `/battery` · `/processes` · `/tmux` | System metrics |
| `GET /network/info` · `/stats` · `/connections` · `/tailscale` · `/ip` · `/wifi` | Network, Tailscale and Wi-Fi |
| `GET /device/info` | Android model, manufacturer, Android version (Termux:API) |
| `POST /terminal` | `{"command": "uptime", "mode": "termux" \| "typescript"}` |

`termux` mode needs an `Authorization: Bearer <DROIDVM_API_TOKEN>` header (401 without it, 503 if the server has no token). It only runs allow-listed binaries (`ls`, `uptime`, `df`, `ps`, `tmux`, `cat`, `ping`, `curl`, …), executes them without a shell, and rejects `;`, `&`, `|`, `$(`, backticks, redirects and newlines. Anyone holding the token can read and write files (`cat`, `curl -o`), so treat it like an SSH key. The other endpoints are read-only and have no login.

## CLI

`droidvm-tools info | cpu | memory | disk | battery | network | netstat | tailscale | tmux | status [--json] | version`

## Tech stack

Python 3.12 · FastAPI · Uvicorn · Pydantic · psutil · Typer · Rich · httpx · uv · pytest · Termux + Termux:API · Tailscale · Cloudflare Tunnel · tmux

## License

[MIT](LICENSE)
