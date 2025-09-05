#!/usr/bin/env python3
"""
Random Draw Picker CLI

Reads a CSV of customers with a multiplier column and selects weighted winners.

Interactive usage only:
  python3 draw.py

CSV requirements:
  - Header row required
  - One column to identify the participant (e.g., name, id, email)
  - One column with a non-negative number multiplier/weight
"""

from __future__ import annotations

import csv
import random
import sys
from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class Participant:
    identifier: str
    weight: float


@dataclass
class Config:
    csv: str
    id_column: str
    multiplier_column: str
    count: int
    with_replacement: bool
    seed: int | None


def _default_examples_csv() -> str:
    return "examples/customers.csv"


def read_participants(csv_path: str, id_column: str, multiplier_column: str) -> List[Participant]:
    participants: List[Participant] = []
    with open(csv_path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        # Validate columns
        if reader.fieldnames is None:
            raise ValueError("CSV is missing a header row.")
        missing = [c for c in [id_column, multiplier_column] if c not in reader.fieldnames]
        if missing:
            raise ValueError(
                f"CSV missing required columns: {', '.join(missing)}. "
                f"Found columns: {', '.join(reader.fieldnames)}"
            )

        for row in reader:
            identifier = str(row[id_column]).strip()
            raw_weight = row[multiplier_column]
            if identifier == "":
                continue
            try:
                weight = float(raw_weight)
            except (TypeError, ValueError):
                raise ValueError(
                    f"Invalid multiplier '{raw_weight}' for participant '{identifier}'. Must be a number."
                )
            if weight < 0:
                raise ValueError(
                    f"Negative multiplier '{weight}' for participant '{identifier}'. Must be non-negative."
                )
            if weight == 0:
                # Zero-weight entries can be ignored; they can never be selected
                continue
            participants.append(Participant(identifier=identifier, weight=weight))

    if not participants:
        raise ValueError("No participants with positive multipliers found in CSV.")
    return participants


def weighted_choice(participants: List[Participant]) -> Tuple[Participant, int]:
    """Select a single participant weighted by their weight.

    Returns the chosen Participant and its index in the list.
    """
    weights = [p.weight for p in participants]
    total_weight = sum(weights)
    if total_weight <= 0:
        raise ValueError("Total weight is zero; cannot perform weighted choice.")

    # Draw a threshold in [0, total_weight)
    threshold = random.random() * total_weight
    cumulative = 0.0
    for idx, w in enumerate(weights):
        cumulative += w
        if threshold < cumulative:
            return participants[idx], idx
    # Fallback (should not happen due to floating point, but keep safe)
    return participants[-1], len(participants) - 1


def draw_winners(participants: List[Participant], count: int, with_replacement: bool) -> List[str]:
    if count <= 0:
        return []

    if with_replacement:
        winners: List[str] = []
        for _ in range(count):
            winner, _ = weighted_choice(participants)
            winners.append(winner.identifier)
        return winners

    # Without replacement: iteratively select and remove
    if count > len(participants):
        raise ValueError(
            f"Requested {count} winners without replacement, but only {len(participants)} eligible participants."
        )
    pool = list(participants)
    winners_no_replacement: List[str] = []
    for _ in range(count):
        winner, idx = weighted_choice(pool)
        winners_no_replacement.append(winner.identifier)
        # Remove selected participant from pool
        del pool[idx]
    return winners_no_replacement


def prompt_for_inputs() -> Config:
    """Prompt the user for all inputs."""
    def ask(prompt_text: str, default: str | None = None) -> str:
        suffix = f" [{default}]" if default is not None and default != "" else ""
        while True:
            try:
                value = input(f"{prompt_text}{suffix}: ").strip()
            except EOFError:
                value = ""
            if value == "" and default is not None:
                return str(default)
            if value != "":
                return value
            if default is None:
                # require a value
                print("Please enter a value.")

    csv_path = ask("Path to CSV file", _default_examples_csv())
    id_col = ask("ID column name", "name")
    mult_col = ask("Multiplier column name", "multiplier")

    # count (int)
    while True:
        count_str = ask("Number of winners", "1")
        try:
            count_val = int(count_str)
            if count_val >= 0:
                break
            print("Count must be non-negative.")
        except ValueError:
            print("Enter a valid integer.")

    # Determine replacement and seed behavior
    def parse_yes_no(value: str, default_bool: bool) -> bool:
        v = value.strip().lower()
        if v in ("y", "yes", "true", "1"): return True
        if v in ("n", "no", "false", "0"): return False
        return default_bool

    if count_val > 1:
        default_wr = False
        wr_input = ask("Can a person win more than once? (y/N)", "n")
        with_replacement = parse_yes_no(wr_input, default_wr)
        seed_val = None
    else:
        # For a single winner: no replacement prompt; always random
        with_replacement = False
        seed_val = None

    return Config(
        csv=csv_path,
        id_column=id_col,
        multiplier_column=mult_col,
        count=count_val,
        with_replacement=with_replacement,
        seed=seed_val,
    )


def main(argv: List[str]) -> int:
    # Always prompt interactively
    try:
        cfg = prompt_for_inputs()
    except KeyboardInterrupt:
        print("\nAborted.")
        return 130

    if cfg.seed is not None:
        random.seed(cfg.seed)

    try:
        participants = read_participants(
            csv_path=cfg.csv,
            id_column=cfg.id_column,
            multiplier_column=cfg.multiplier_column,
        )
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    try:
        winners = draw_winners(
            participants=participants,
            count=cfg.count,
            with_replacement=bool(cfg.with_replacement),
        )
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    # Output winners, one per line
    for w in winners:
        print(w)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))


def prompt_for_inputs() -> Config:
    """Prompt the user for all inputs."""
    def ask(prompt_text: str, default: str | None = None) -> str:
        suffix = f" [{default}]" if default is not None and default != "" else ""
        while True:
            try:
                value = input(f"{prompt_text}{suffix}: ").strip()
            except EOFError:
                value = ""
            if value == "" and default is not None:
                return str(default)
            if value != "":
                return value
            if default is None:
                # require a value
                print("Please enter a value.")

    csv_path = ask("Path to CSV file", _default_examples_csv())
    id_col = ask("ID column name", "name")
    mult_col = ask("Multiplier column name", "multiplier")

    # count (int)
    while True:
        count_str = ask("Number of winners", "1")
        try:
            count_val = int(count_str)
            if count_val >= 0:
                break
            print("Count must be non-negative.")
        except ValueError:
            print("Enter a valid integer.")

    # with replacement (y/n)
    def parse_yes_no(value: str, default_bool: bool) -> bool:
        v = value.strip().lower()
        if v in ("y", "yes", "true", "1"): return True
        if v in ("n", "no", "false", "0"): return False
        return default_bool

    default_wr = False
    wr_input = ask("Draw with replacement? (y/N)", "n")
    with_replacement = parse_yes_no(wr_input, default_wr)

    # seed (optional int)
    seed_raw = ask("Random seed (blank for random)", "")
    seed_val = None
    if seed_raw != "":
        try:
            seed_val = int(seed_raw)
        except ValueError:
            print("Ignoring invalid seed; using random seed.")
            seed_val = None

    return Config(
        csv=csv_path,
        id_column=id_col,
        multiplier_column=mult_col,
        count=count_val,
        with_replacement=with_replacement,
        seed=seed_val,
    )


