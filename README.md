# sai_bot

This project contains a Python-based AI bot developed for a grid-based strategy game competition.

## Overview

The bot selects moves using heuristic evaluation and search techniques under strict time constraints.

## Features

- Valid move generation
- Heuristic board evaluation
- Move ordering
- Safe move filtering
- Time-aware decision making

## Files

- `sai_bot.py` — main bot logic
- `sai_bot_strategy.txt` — explanation of approach

## Approach

The bot evaluates board states based on:

- Cell ownership
- Orb count
- Positional advantage
- Chain reaction potential
- Risk vs safe moves

It prioritizes moves that maximize advantage while minimizing opponent counterplay.

## Tech Stack

- Python

## Author

Sai Venkata Krishna