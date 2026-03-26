# sai_bot

A Python-based AI bot developed for a grid-based chain reaction strategy game competition.

## Overview

`sai_bot` selects legal moves using heuristic evaluation, move ordering, safe move filtering, and depth-limited minimax with alpha-beta pruning. It is designed to perform well under strict time constraints.

## Features

- Valid move generation
- Heuristic board evaluation
- Positional scoring
- Risk-aware move selection
- Safe move filtering
- Move ordering
- Minimax with alpha-beta pruning
- Adaptive search depth
- Time-aware decision making
- Memoization for repeated states

## Files

- `sai_bot.py` — main bot implementation
- `sai_bot_strategy.txt` — strategy explanation
- `README.md` — project overview

## Strategy Summary

The bot evaluates board states based on:

- cell control
- orb count
- positional strength
- near-critical cells
- chain reaction potential
- stability and danger
- opponent counterplay

It prioritizes moves that maximize board advantage while minimizing immediate tactical risk.

## Tech Stack

- Python

## Author

Sai Venkata Krishna