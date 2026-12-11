"""
GALAXY CARGO  (file name kept as silk_road.py for Moodle)
COMP 1071 Fundamentals of Programming 1 - Final Project

A text game: the player is a space trader who flies between planets, buying
goods where they are cheap and selling them where they are expensive.
The player has 30 days. At the end, the most money wins.

Team challenge (required): 5. Bigger cart -> pay to upgrade the cargo hold
                        from 20 to 35 items (menu option 6).
Extra bonuses: ASCII map (show_map) and achievements (check_achievements).
"""

import random

# ----------------------------------------------------------------------
# GAME DATA
# ----------------------------------------------------------------------
# Planets in order along the route
PLANETS = ["Mercury", "Venus", "Earth", "Mars", "Jupiter"]

# Base price of every good on every planet (prices change a little on arrival).
# Every good is cheap on some planets and expensive on others, so profit is possible.
BASE_PRICES = {
    "Mercury": {"fuel": 40, "crystals": 15, "oxygen": 60, "robots": 35},
    "Venus":   {"fuel": 55, "crystals": 20, "oxygen": 70, "robots": 25},
    "Earth":   {"fuel": 65, "crystals": 25, "oxygen": 80, "robots": 15},
    "Mars":    {"fuel": 75, "crystals": 30, "oxygen": 65, "robots": 30},
    "Jupiter": {"fuel": 90, "crystals": 35, "oxygen": 50, "robots": 45},
}

START_PLANET = "Earth"
START_COINS = 500
MAX_DAYS = 30
CARGO_LIMIT = 20          # starting size of the cargo hold
BIG_CARGO_LIMIT = 35      # size after the upgrade (challenge 5)
UPGRADE_COST = 200        # price of the upgrade in coins
SCORE_FILE = "high_scores.txt"


def new_player(name):
    """Create the dictionary that stores everything about the player."""
    cargo = {}
    for item in BASE_PRICES[START_PLANET]:
        cargo[item] = 0
    return {
        "name": name,
        "coins": START_COINS,
        "day": 1,
        "town": START_PLANET,
        "cargo": cargo,
        "cargo_limit": CARGO_LIMIT,       # grows to 35 after the upgrade
        "visited": [START_PLANET],          # for achievements
        "achievements": [],
    }


def cargo_used(player):
    """How many items the player is carrying."""
    return sum(player["cargo"].values())


def show_status(player):
    """Print the day, planet, coins and cargo of the player."""
    print(f"\n--- Day {player['day']} of {MAX_DAYS} | {player['town']} ---")
    print(f"Coins: {player['coins']}")
    print(f"Cargo ({cargo_used(player)}/{player['cargo_limit']}):", end=" ")
    for item, amount in player["cargo"].items():
        print(f"{item}={amount}", end=" ")
    print()


def show_map(player):
    """ASCII map: draw the route and mark the player's planet with [ ]."""
    parts = []
    for planet in PLANETS:
        if planet == player["town"]:
            parts.append(f"[{planet}]")
        else:
            parts.append(planet)
    print("Map: " + " --- ".join(parts))


# ----------------------------------------------------------------------
# MARKET
# ----------------------------------------------------------------------
def make_prices(town):
    """Make new prices for a planet: up to 20% above or below the base."""
    prices = {}
    for item, base in BASE_PRICES[town].items():
        change = random.uniform(0.8, 1.2)
        prices[item] = round(base * change)
    return prices


def show_market(town, prices):
    """Print the prices of the planet in neat columns."""
    print(f"\nMarket on {town}:")
    for item, price in prices.items():
        print(f"  {item:<9} {price:>4} coins")


# ----------------------------------------------------------------------
# BUYING, SELLING, UPGRADE
# ----------------------------------------------------------------------
def ask_number(message):
    """Keep asking until the user types a whole number that is 0 or more."""
    while True:
        try:
            number = int(input(message))
            if number < 0:
                print("Please enter 0 or more.")
            else:
                return number
        except ValueError:
            print("That is not a number. Try again.")


def buy(player, prices):
    """Buy goods (checks coins and free space in the cargo hold)."""
    item = input("What do you want to buy? ").strip().lower()
    if item not in prices:
        print("This market does not sell that.")
        return
    amount = ask_number(f"How many {item}? ")
    if amount == 0:
        print("You buy nothing.")
        return
    cost = amount * prices[item]
    space_left = player["cargo_limit"] - cargo_used(player)
    if cost > player["coins"]:
        print("You do not have enough coins.")
    elif amount > space_left:
        print(f"Your ship can only carry {space_left} more.")
    else:
        player["coins"] -= cost
        player["cargo"][item] += amount
        print(f"You bought {amount} {item} for {cost} coins.")


def sell(player, prices):
    """Sell goods (cannot sell more than the player has)."""
    item = input("What do you want to sell? ").strip().lower()
    if item not in prices:
        print("This market does not buy that.")
        return
    have = player["cargo"][item]
    if have == 0:
        print(f"You have no {item} to sell.")
        return
    amount = ask_number(f"How many {item}? (you have {have}) ")
    if amount == 0:
        print("You sell nothing.")
        return
    if amount > have:
        print(f"You only have {have} {item}.")
        return
    earned = amount * prices[item]
    player["coins"] += earned
    player["cargo"][item] -= amount
    print(f"You sold {amount} {item} for {earned} coins.")


def upgrade_cargo(player):
    """CHALLENGE 5 - Bigger cart: pay coins to raise the cargo limit 20 -> 35."""
    if player["cargo_limit"] >= BIG_CARGO_LIMIT:
        print(f"Your cargo hold is already at the maximum ({BIG_CARGO_LIMIT}).")
        return
    print(f"\nShipyard: a bigger hold ({player['cargo_limit']} -> {BIG_CARGO_LIMIT} items)"
    f" costs {UPGRADE_COST} coins.")
    if player["coins"] < UPGRADE_COST:
        print("You do not have enough coins.")
        return
    answer = input("Buy the upgrade? (y/n) ").strip().lower()
    if answer == "y":
        player["coins"] -= UPGRADE_COST
        player["cargo_limit"] = BIG_CARGO_LIMIT
        print(f"Done! Your ship can now carry {BIG_CARGO_LIMIT} items.")
    else:
        print("Maybe next time.")


# ----------------------------------------------------------------------
# TRAVEL AND SPACE EVENTS
# ----------------------------------------------------------------------
def travel(player):
    """Ask for a destination, move the player, add days. Return True if moved."""
    print("\nPlanets on the route:")
    for number, planet in enumerate(PLANETS, start=1):
        marker = ""
        if planet == player["town"]:
            marker = "  <- you are here"
        print(f"  {number}. {planet}{marker}")

    choice = ask_number("Fly to which planet (number)? ")
    if choice < 1 or choice > len(PLANETS):
        print("There is no such planet.")
        return False

    destination = PLANETS[choice - 1]
    if destination == player["town"]:
        print("You are already on that planet.")
        return False

    # one day for each step along the route
    days = abs(PLANETS.index(destination) - PLANETS.index(player["town"]))
    player["day"] += days
    player["town"] = destination
    if destination not in player["visited"]:
        player["visited"].append(destination)
    word = "day" if days == 1 else "days"
    print(f"You fly for {days} {word} and land on {destination}.")

    road_event(player)
    return True


def road_event(player):
    """Something may happen in space: danger, bad luck or good luck."""
    chance = random.random()
    cargo = player["cargo"]
    items_carried = []          # goods the player really has
    for item, amount in cargo.items():
        if amount > 0:
            items_carried.append(item)
    space_left = player["cargo_limit"] - cargo_used(player)

    if chance < 0.15:
        # Space pirates steal a fifth of the coins
        lost = player["coins"] // 5
        player["coins"] -= lost
        print(f"Space pirates! They take {lost} coins.")
    elif chance < 0.25:
        # Asteroid field forces a detour: one extra day
        player["day"] += 1
        print("An asteroid field! You must fly around it and lose one extra day.")
    elif chance < 0.32:
        # Good luck: a stranded astronaut pays you
        gift = random.randint(20, 60)
        player["coins"] += gift
        print(f"You rescue a stranded astronaut. She gives you {gift} coins.")
    elif chance < 0.40 and items_carried:
        # OWN EVENT 1: a meteor shower damages some cargo
        item = random.choice(items_carried)
        broken = random.randint(1, min(3, cargo[item]))
        cargo[item] -= broken
        print(f"A meteor shower hits your ship! {broken} {item} are destroyed.")
    elif chance < 0.48 and space_left > 0:
        # OWN EVENT 2: a friendly freighter shares some goods
        item = random.choice(list(cargo.keys()))
        gift = random.randint(1, min(3, space_left))
        cargo[item] += gift
        print(f"A friendly freighter waves hello and gives you {gift} {item}.")
    # otherwise: a quiet flight, nothing happens


# ----------------------------------------------------------------------
# SCORES
# ----------------------------------------------------------------------
def final_score(player, prices):
    """Coins plus the value of the cargo at the current prices."""
    cargo_value = 0
    for item, amount in player["cargo"].items():
        cargo_value += amount * prices[item]
    return player["coins"] + cargo_value


def save_score(name, score):
    """Add the result to the high score file."""
    with open(SCORE_FILE, "a") as file:
        file.write(f"{name},{score}\n")


def show_high_scores():
    """Read the file and print the five best traders."""
    scores = []
    try:
        with open(SCORE_FILE) as file:
            for line in file:
                try:
                    name, score = line.strip().split(",")
                    scores.append((int(score), name))
                except ValueError:
                    continue  # skip a damaged line instead of crashing
    except FileNotFoundError:
        print("No high scores yet.")
        return
    scores.sort(reverse=True)
    print("\n=== Top 5 Space Traders ===")
    for rank, (score, name) in enumerate(scores[:5], start=1):
        print(f"{rank}. {name:<12} {score} coins")


# ----------------------------------------------------------------------
# ACHIEVEMENTS (extra bonus)
# ----------------------------------------------------------------------
def check_achievements(player):
    """Give the player new achievements and announce each one once."""
    earned = {
        "First profit (more than 500 coins)": player["coins"] > START_COINS,
        "Visited every planet": len(player["visited"]) == len(PLANETS),
        "Bigger cart bought": player["cargo_limit"] == BIG_CARGO_LIMIT,
        "Hold full": cargo_used(player) == player["cargo_limit"],
        "Rich trader (1000 coins)": player["coins"] >= 1000,
    }
    for title, done in earned.items():
        if done and title not in player["achievements"]:
            player["achievements"].append(title)
            print(f"*** Achievement unlocked: {title} ***")


# ----------------------------------------------------------------------
# MAIN
# ----------------------------------------------------------------------
def ask_name():
    """Ask for the name (commas removed: they would break the score file)."""
    name = input("What is your name, captain? ").replace(",", " ").strip()
    if name == "":
        name = "Captain"
    return name


def main():
    """Run one full game."""
    print("=" * 40)
    print("   *  GALAXY CARGO  *   .   +   ")
    print("   .     TRADE ACROSS THE PLANETS")
    print("=" * 40)
    name = ask_name()
    player = new_player(name)
    print(f"Welcome, {name}! You start on {START_PLANET} with {player['coins']} coins.")
    print(f"You have {MAX_DAYS} days. Buy cheap, sell high!")

    prices = make_prices(player["town"])

    while player["day"] <= MAX_DAYS:
        show_status(player)
        show_map(player)
        print("1. Market 2. Buy 3. Sell 4. Travel 5. Quit 6. Upgrade ship")
        choice = input("> ").strip()

        if choice == "1":
            show_market(player["town"], prices)
        elif choice == "2":
            buy(player, prices)
        elif choice == "3":
            sell(player, prices)
        elif choice == "4":
            if travel(player):
                prices = make_prices(player["town"])
        elif choice == "5":
            break
        elif choice == "6":
            upgrade_cargo(player)
        else:
            print("Please choose 1 to 6.")

        check_achievements(player)

    score = final_score(player, prices)
    print(f"\nThe journey is over! Your fortune: {score} coins.")
    if player["achievements"]:
        print("Achievements: " + "; ".join(player["achievements"]))
    save_score(name, score)
    show_high_scores()


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nGame stopped. Goodbye!")
