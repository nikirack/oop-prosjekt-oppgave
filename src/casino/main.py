import time
from pathlib import Path

from casino.app import Casino, select_player
from casino.games import RPS, Roulette
from casino.player import Player
from casino.storage import PlayerStorage
from casino.ui import clear, info

"""
Selve filen som kjøres
Hånterer valg av spiller, og casino
"""

def main() -> None:
    datadir = Path.home() / ".casinogame"

    storage = PlayerStorage(datadir / "player.json")

    player: Player | None = None

    try:
        while True:
            player = select_player(storage)

            storage.update_and_save(player.to_dict())

            casino = Casino(
                storage=storage,
                player=player,
                games=[
                    RPS(),
                    Roulette(),
                ]
            )

            if casino.run():
                break
    except KeyboardInterrupt:
        info("\nBye")
    finally:
        if player is not None:
            storage.update_and_save(player.to_dict())
        time.sleep(1.5)
        clear()



if __name__ == "__main__":
    main()
