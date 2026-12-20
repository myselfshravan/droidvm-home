# Launch post draft

## X / Twitter

My old Android phone is now a 24/7 home server with its own REST API.

DroidVM Tools runs in Termux and exposes the entire device — CPU, RAM, battery, Wi-Fi, Tailscale, tmux — as a FastAPI service + a slick Rich CLI. Built-in UPS (the battery), ARM, zero cost.

It even ships a sandboxed remote terminal I can safely put on my portfolio.

Open source, MIT: https://github.com/myselfshravan/droidvm-home

## LinkedIn

**I turned a phone from my drawer into a production home server.**

Every retired Android phone is an ARM computer with Wi-Fi, a battery backup and years of life left. So I gave mine a job.

DroidVM Tools runs inside Termux on an Android 14 phone and turns it into a fully observable server:

- One `GET /status` call returns CPU, memory, disk, battery health, Wi-Fi signal, Tailscale state and running tmux sessions
- Android-native signals via Termux:API, not just generic Linux metrics
- A remote terminal endpoint with a strict allow-list and no shell, safe enough to wire into a public portfolio
- A Rich-powered CLI for when I SSH in
- Reachable from anywhere over Tailscale or a Cloudflare Tunnel

Stack: Python 3.12, FastAPI, psutil, Typer, Rich, uv, Termux.

E-waste is just compute nobody has put to work yet. Code is MIT: https://github.com/myselfshravan/droidvm-home
