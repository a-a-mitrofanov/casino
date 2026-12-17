from fastapi import FastAPI, Depends, HTTPException
import random

_games: dict[str, object] = {}

def game(cls):
    _games[cls.name] = cls()
    return cls

def get(name): 
    return _games.get(name)
def all_games(): 
    return list(_games)

@game
class Dice:
    name = "dice"
    def resolve(self, p, stake):
        t = p.get("target")
        if t not in range(1, 7):
            raise HTTPException(400, "target must be 1-6")
        roll = random.randint(1, 6)
        return (stake * 6 if roll == t else 0), {"roll": roll}

@game
class CoinFlip:
    name = "coinflip"
    # Если поставить 0, то можно поставить свою душу
    # Для тех, кто не верит в душу, душа стоит меньше, чем один доллар,
    # и выгодно поставить 0. В случае проигрыша user.hasSoul меняется на False
    def resolve(self, p, stake):
        call = p.get("call")
        if call not in ("heads", "tails"):
            raise HTTPException(400, "call must be heads or tails")
        outcome = random.choice(("heads", "tails"))
        if stake==0:
            return (1 if outcome == call else 0), {"side": outcome}
        return (stake * 2 if outcome == call else 0), {"side": outcome}

@game
class Roulette:
    name = "roulette"
    def resolve(self, p, stake):
        color = p.get("color")
        if color not in ("red", "black"):
            raise ValueError("color must be red or black")
        spin = random.choice(["red"] * 18 + ["black"] * 18 + ["green"] * 2)
        return (stake * 2 if spin == color else 0), {"spin": spin}