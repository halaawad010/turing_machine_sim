#!/usr/bin/env python3
"""
CSC 405 – Project 3: Turing Machine Simulator
"""
from __future__ import annotations
from collections import defaultdict
from dataclasses import dataclass
import sys
from typing import Dict, Tuple, Set

Action = str
TransitionKey = Tuple[str, str]
TransitionVal = Tuple[str, Action]

@dataclass
class TMSpec:
    states: Set[str]
    alphabet: Set[str]
    start: str
    halting: Set[str]
    delta: Dict[TransitionKey, TransitionVal]

class TMParseError(ValueError):
    pass

def _strip_comment(line: str) -> str:
    return line.split('#', 1)[0].strip()

def parse_spec(path: str) -> TMSpec:
    with open(path, 'r', encoding='utf-8') as f:
        raw_lines = f.readlines()

    lines = [_strip_comment(l) for l in raw_lines]
    lines = [l for l in lines if l]

    states: Set[str] = set()
    alphabet: Set[str] = set()
    start: str | None = None
    halting: Set[str] = set()
    delta: Dict[TransitionKey, TransitionVal] = {}

    i = 0
    n = len(lines)

    def expect_prefix(prefix: str) -> str:
        nonlocal i
        if i >= n or not lines[i].lower().startswith(prefix.lower()):
            raise TMParseError(f"Expected line starting with '{prefix}' but got: '{lines[i] if i < n else '<EOF>'}'")
        content = lines[i][len(prefix):].strip()
        i += 1
        return content

    # States
    states_line = expect_prefix('States:')
    states = set(states_line.replace(',', ' ').split())

    # Alphabet
    alphabet_line = expect_prefix('Alphabet:')
    alphabet = set(alphabet_line.replace(',', ' ').split())

    # Start
    start_line = expect_prefix('Start:')
    start = start_line.split()[0]
    if start not in states:
        raise TMParseError(f"Start state '{start}' not in States.")

    # Halting
    halting_line = expect_prefix('Halting:')
    halting = set(halting_line.replace(',', ' ').split())
    if not halting.issubset(states):
        raise TMParseError('Halting set must be subset of States.')

    # Transitions header
    i += 1  # skip 'Transitions:'

    while i < n:
        parts = lines[i].split()
        i += 1
        if len(parts) != 4:
            raise TMParseError(f"Bad transition line: '{' '.join(parts)}'")
        curr, read, nxt, action = parts
        delta[(curr, read)] = (nxt, action)

    return TMSpec(states=states, alphabet=alphabet, start=start, halting=halting, delta=delta)

class TMSimulator:
    def __init__(self, spec: TMSpec, debug: bool = False):
        self.spec = spec
        self.debug = debug
        self.reset()

    def reset(self):
        self.tape = defaultdict(lambda: '_')
        self.head = 1
        self.state = self.spec.start
        self.leftmost = 0
        self.rightmost = 0

    def load_input(self, s: str):
        self.reset()
        for ch in s:
            if ch not in self.spec.alphabet:
                raise ValueError(f"Invalid input symbol '{ch}'.")
        self.tape[0] = '*'
        for i, ch in enumerate(s, start=1):
            self.tape[i] = ch
        self.tape[len(s) + 1] = '_'
        self.leftmost = 0
        self.rightmost = len(s) + 1
        self.head = 1

    def step(self) -> bool:
        if self.state in self.spec.halting:
            return True
        sym = self.tape[self.head]
        key = (self.state, sym)
        if key not in self.spec.delta:
            raise RuntimeError(f"No transition for (state={self.state}, read='{sym}').")
        nxt, action = self.spec.delta[key]
        if action == '>':
            self.head += 1
        elif action == '<':
            self.head -= 1
        else:
            self.tape[self.head] = action
        self.state = nxt
        return self.state in self.spec.halting

    def run(self, max_steps: int = 100000) -> int:
        steps = 0
        while steps < max_steps:
            halted = self.step()
            steps += 1
            if halted:
                break
        return steps

    def tape_as_string(self) -> str:
        L = min(self.tape.keys())
        R = max(self.tape.keys())
        return ''.join(self.tape[i] for i in range(L, R + 1))

def main():
    print("=== Turing Machine Simulator ===")
    spec_path = input("Enter the TM specification file name (e.g., proj3_sample.txt): ").strip()

    try:
        spec = parse_spec(spec_path)
        sim = TMSimulator(spec)
    except Exception as e:
        print(f"Error loading spec file: {e}")
        return

    while True:
        in_str = input("\nEnter an input string (or type 'exit' to quit): ").strip()
        if in_str.lower() == 'exit':
            print("Exiting simulator. Goodbye!")
            break

        try:
            sim.load_input(in_str)
            steps = sim.run()
            print(f"\nHalted in {steps} step(s) at state '{sim.state}'.")
            print("Final tape:", sim.tape_as_string())
        except Exception as e:
            print(f"Error: {e}")

if __name__ == '__main__':
    main()
