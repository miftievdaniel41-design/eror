# Tavern Defense (Terminal)

Defend the tavern in a turn-based, terminal tower-defense game.

## How to run

```bash
python3 main.py
```

## How to play

- The road is the middle row marked with `=`.
- Place towers off the road using coordinates `x y` (0-indexed).
- Each turn spawns enemies and towers attack automatically.
- Earn gold by defeating enemies and upgrade towers to survive all waves.

### Actions

- `P` — place a tower
- `U` — upgrade all towers
- `S` — show status
- `N` — advance to the next turn
- `Q` — quit

## Tower types

| Key | Name   | Cost | Range | Damage | Special |
| --- | ------ | ---- | ----- | ------ | ------- |
| S   | Sniper | 15   | 4     | 3      | -       |
| C   | Cannon | 10   | 2     | 2      | -       |
| F   | Frost  | 12   | 3     | 1      | Slow    |
