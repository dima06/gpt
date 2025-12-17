"""Console action mini-game inspired by open-world superhero adventures.

The player controls a friendly neighborhood spider hero and chooses actions
against a rogue symbiote. Turns are resolved with light RPG mechanics and
randomized outcomes to keep each session a little different.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Callable, Dict, List


def clamp(value: int, minimum: int, maximum: int) -> int:
    """Keep *value* between *minimum* and *maximum* inclusive."""
    return max(minimum, min(value, maximum))


@dataclass
class Fighter:
    name: str
    health: int
    stamina: int
    focus: int = 0
    max_health: int = 100
    max_stamina: int = 100
    buffs: List[str] = field(default_factory=list)

    def is_defeated(self) -> bool:
        return self.health <= 0

    def recover(self, health: int = 0, stamina: int = 0) -> None:
        self.health = clamp(self.health + health, 0, self.max_health)
        self.stamina = clamp(self.stamina + stamina, 0, self.max_stamina)

    def take_damage(self, amount: int) -> None:
        self.health = clamp(self.health - amount, 0, self.max_health)

    def spend_stamina(self, amount: int) -> bool:
        if self.stamina < amount:
            return False
        self.stamina -= amount
        return True

    def add_buff(self, buff: str) -> None:
        if buff not in self.buffs:
            self.buffs.append(buff)

    def remove_buff(self, buff: str) -> None:
        if buff in self.buffs:
            self.buffs.remove(buff)


class CombatActions:
    def __init__(self, hero: Fighter, villain: Fighter):
        self.hero = hero
        self.villain = villain

    def swing_kick(self) -> str:
        if not self.hero.spend_stamina(12):
            return "Stamina too low! Use Focus to recover."
        crit = random.random() < 0.15
        damage = random.randint(10, 18)
        if crit:
            damage += 12
        self.villain.take_damage(damage)
        note = "Critical!" if crit else ""
        return f"Swing Kick hits for {damage} damage. {note}"

    def web_shot(self) -> str:
        if not self.hero.spend_stamina(10):
            return "You need more stamina to shoot webs."
        snare = random.random() < 0.4
        damage = random.randint(6, 12)
        self.villain.take_damage(damage)
        if snare:
            self.villain.add_buff("snared")
            return (
                f"Web Shot deals {damage} damage and snares the villain! "
                "(Villain loses next action.)"
            )
        return f"Web Shot deals {damage} damage."

    def aerial_dodge(self) -> str:
        self.hero.recover(stamina=14)
        self.hero.add_buff("dodging")
        return "Aerial dodge restores stamina and prepares a counter!"

    def focus_heal(self) -> str:
        if self.hero.focus <= 0:
            return "Build Focus by landing hits before spending it."
        spend = min(2, self.hero.focus)
        self.hero.focus -= spend
        self.hero.recover(health=15 * spend)
        return f"Focus heal restores {15 * spend} health."

    def taunt(self) -> str:
        self.hero.recover(stamina=8)
        self.hero.add_buff("taunted")
        return "Taunt restores stamina and provokes reckless attacks!"

    def venom_blast(self) -> str:
        if self.hero.focus < 3:
            return "Need at least 3 Focus for Venom Blast."
        self.hero.focus -= 3
        damage = random.randint(20, 32)
        self.villain.take_damage(damage)
        return f"Venom Blast shocks the villain for {damage} damage!"


class VillainAI:
    def __init__(self, hero: Fighter, villain: Fighter):
        self.hero = hero
        self.villain = villain

    def choose_action(self) -> str:
        if "snared" in self.villain.buffs:
            self.villain.remove_buff("snared")
            return "The villain is stuck in webs and misses a turn!"

        attack = random.choice([
            self.symbiote_slash,
            self.venom_strike,
            self.web_rip,
        ])
        return attack()

    def symbiote_slash(self) -> str:
        damage = random.randint(8, 16)
        self.hero.take_damage(damage)
        return f"Symbiote Slash claws you for {damage} damage."

    def venom_strike(self) -> str:
        damage = random.randint(12, 22)
        if "dodging" in self.hero.buffs and random.random() < 0.6:
            self.hero.remove_buff("dodging")
            self.hero.recover(stamina=10)
            return "You dodge the Venom Strike and regain stamina!"
        self.hero.take_damage(damage)
        return f"Venom Strike lands for {damage} damage."

    def web_rip(self) -> str:
        if "taunted" in self.hero.buffs:
            self.hero.remove_buff("taunted")
            bonus = 6
        else:
            bonus = 0
        damage = random.randint(6, 12) + bonus
        self.hero.take_damage(damage)
        return f"Web Rip shreds your guard for {damage} damage."


def prompt_choice(actions: Dict[str, Callable[[], str]]) -> str:
    print("\nChoose your next move:")
    for key, action in actions.items():
        print(f"  {key}) {action.__name__.replace('_', ' ').title()}")
    choice = input("> ").strip().lower()
    return choice


def main() -> None:
    print("\n=== Friendly Neighborhood Showdown ===")
    hero = Fighter("Spider Hero", health=100, stamina=80)
    villain = Fighter("Rogue Symbiote", health=120, stamina=60)

    actions = CombatActions(hero, villain)
    ai = VillainAI(hero, villain)

    command_map: Dict[str, Callable[[], str]] = {
        "1": actions.swing_kick,
        "2": actions.web_shot,
        "3": actions.aerial_dodge,
        "4": actions.focus_heal,
        "5": actions.taunt,
        "6": actions.venom_blast,
    }

    while not hero.is_defeated() and not villain.is_defeated():
        print(f"\n{hero.name}: {hero.health} HP | {hero.stamina} STA | Focus {hero.focus}")
        print(f"{villain.name}: {villain.health} HP")

        choice = prompt_choice(command_map)
        action = command_map.get(choice)
        if action is None:
            print("Unknown move. Choose a listed option.")
            continue

        print(action())
        if villain.is_defeated():
            break

        if hero.stamina < 25 and random.random() < 0.4:
            hero.focus += 1
            print("Momentum builds. +1 Focus!")

        print(ai.choose_action())
        if hero.is_defeated():
            break

    if villain.is_defeated():
        print("\nVictory! The city is safe, for now.")
    else:
        print("\nDefeat... take a breather and try again.")


if __name__ == "__main__":
    main()
