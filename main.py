#!/usr/bin/env python3
"""Terminal-based tower defense mini-game."""

from __future__ import annotations

import random
import sys
from dataclasses import dataclass, field
from typing import List, Tuple

GRID_WIDTH = 12
GRID_HEIGHT = 7
PATH_ROW = GRID_HEIGHT // 2
BASE_HP = 20
START_GOLD = 40
WAVES = 12

TOWER_TYPES = {
    "S": {"name": "Sniper", "cost": 15, "range": 4, "damage": 3},
    "C": {"name": "Cannon", "cost": 10, "range": 2, "damage": 2},
    "F": {"name": "Frost", "cost": 12, "range": 3, "damage": 1, "slow": 1},
}


@dataclass
class Tower:
    kind: str
    x: int
    y: int

    @property
    def stats(self) -> dict:
        return TOWER_TYPES[self.kind]


@dataclass
class Enemy:
    hp: int
    x: int
    y: int
    speed: int = 1
    slow_timer: int = 0


@dataclass
class GameState:
    towers: List[Tower] = field(default_factory=list)
    enemies: List[Enemy] = field(default_factory=list)
    gold: int = START_GOLD
    base_hp: int = BASE_HP
    wave: int = 1
    spawned_this_wave: int = 0
    defeated_this_wave: int = 0


PATH_COORDS = [(x, PATH_ROW) for x in range(GRID_WIDTH)]


def draw_board(state: GameState) -> None:
    grid = [["." for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
    for x, y in PATH_COORDS:
        grid[y][x] = "="
    for tower in state.towers:
        grid[tower.y][tower.x] = tower.kind
    for enemy in state.enemies:
        grid[enemy.y][enemy.x] = "E"

    print("\n" + "=" * (GRID_WIDTH * 2))
    for row in grid:
        print(" ".join(row))
    print("=" * (GRID_WIDTH * 2))
    print(
        f"Wave {state.wave}/{WAVES} | Base HP: {state.base_hp} | "
        f"Gold: {state.gold} | Enemies: {len(state.enemies)}"
    )


def in_range(tower: Tower, enemy: Enemy) -> bool:
    return abs(tower.x - enemy.x) + abs(tower.y - enemy.y) <= tower.stats["range"]


def spawn_enemy(state: GameState) -> None:
    base_hp = 4 + state.wave
    state.enemies.append(Enemy(hp=base_hp, x=0, y=PATH_ROW))
    state.spawned_this_wave += 1


def move_enemies(state: GameState) -> None:
    escaped = []
    for enemy in state.enemies:
        steps = enemy.speed
        if enemy.slow_timer > 0:
            steps = max(1, steps - 1)
            enemy.slow_timer -= 1
        enemy.x += steps
        if enemy.x >= GRID_WIDTH:
            escaped.append(enemy)
    for enemy in escaped:
        state.enemies.remove(enemy)
        state.base_hp -= 1


def towers_attack(state: GameState) -> None:
    for tower in state.towers:
        targets = [enemy for enemy in state.enemies if in_range(tower, enemy)]
        if not targets:
            continue
        target = min(targets, key=lambda e: e.x)
        damage = tower.stats["damage"]
        target.hp -= damage
        if "slow" in tower.stats:
            target.slow_timer = max(target.slow_timer, tower.stats["slow"])

    defeated = [enemy for enemy in state.enemies if enemy.hp <= 0]
    for enemy in defeated:
        state.enemies.remove(enemy)
        state.gold += 3
        state.defeated_this_wave += 1


def valid_tower_spot(state: GameState, x: int, y: int) -> bool:
    if not (0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT):
        return False
    if (x, y) in PATH_COORDS:
        return False
    for tower in state.towers:
        if tower.x == x and tower.y == y:
            return False
    return True


def place_tower(state: GameState) -> None:
    print("Available towers:")
    for key, stats in TOWER_TYPES.items():
        extra = " (slow)" if "slow" in stats else ""
        print(
            f" {key}: {stats['name']} cost={stats['cost']} range={stats['range']} "
            f"damage={stats['damage']}{extra}"
        )
    selection = input("Choose tower type or press Enter to cancel: ").strip().upper()
    if not selection:
        return
    if selection not in TOWER_TYPES:
        print("Unknown tower.")
        return
    tower_stats = TOWER_TYPES[selection]
    if state.gold < tower_stats["cost"]:
        print("Not enough gold.")
        return
    coords = input("Enter coordinates as x y: ").strip().split()
    if len(coords) != 2 or not all(c.isdigit() for c in coords):
        print("Invalid coordinates.")
        return
    x, y = map(int, coords)
    if not valid_tower_spot(state, x, y):
        print("Cannot place tower there.")
        return
    state.towers.append(Tower(kind=selection, x=x, y=y))
    state.gold -= tower_stats["cost"]
    print("Tower placed.")


def show_status(state: GameState) -> None:
    print("\nTowers:")
    if not state.towers:
        print("  (none)")
    for tower in state.towers:
        stats = tower.stats
        print(
            f"  {tower.kind} at ({tower.x},{tower.y}) range {stats['range']} damage {stats['damage']}"
        )
    print("Upcoming wave:")
    print(f"  Enemies: {wave_enemy_count(state.wave)}")


def wave_enemy_count(wave: int) -> int:
    return 4 + wave


def wave_turn(state: GameState) -> None:
    if state.spawned_this_wave < wave_enemy_count(state.wave):
        spawn_enemy(state)

    towers_attack(state)
    move_enemies(state)


def buy_upgrade(state: GameState) -> None:
    cost = 20
    if state.gold < cost:
        print("Not enough gold for upgrade.")
        return
    state.gold -= cost
    for tower in state.towers:
        TOWER_TYPES[tower.kind]["damage"] += 1
    print("All towers upgraded (+1 damage).")


def cleanup_wave(state: GameState) -> None:
    if state.defeated_this_wave >= wave_enemy_count(state.wave):
        state.wave += 1
        state.spawned_this_wave = 0
        state.defeated_this_wave = 0
        if state.wave <= WAVES:
            bonus = 5 + state.wave
            state.gold += bonus
            print(f"Wave cleared! Bonus gold: {bonus}")


def game_over(state: GameState) -> bool:
    if state.base_hp <= 0:
        print("The tavern is overrun. Game over!")
        return True
    if state.wave > WAVES and not state.enemies:
        print("You defended the tavern! Victory!")
        return True
    return False


def prompt_action(state: GameState) -> None:
    print("\nActions: [P]lace tower, [U]pgrade, [S]tatus, [N]ext turn, [Q]uit")
    choice = input("Choose action: ").strip().upper()
    if choice == "P":
        place_tower(state)
    elif choice == "U":
        buy_upgrade(state)
    elif choice == "S":
        show_status(state)
    elif choice == "Q":
        print("Retreating...")
        sys.exit(0)


def intro() -> None:
    print("Tavern Defense - Terminal Edition")
    print("Defend the tavern by placing towers along the road.")
    print("Enemies follow the road (" + "=" * 5 + ") in the center.")
    print("Earn gold for each defeated enemy and survive all waves.\n")


def main() -> None:
    random.seed()
    state = GameState()
    intro()
    while True:
        draw_board(state)
        if game_over(state):
            break
        prompt_action(state)
        wave_turn(state)
        cleanup_wave(state)


if __name__ == "__main__":
    main()
