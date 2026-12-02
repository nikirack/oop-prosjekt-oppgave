from casino.games.shared.base import CasinoGame
from casino.games.shared.results import GameResult
from casino.player import Player, PlayerDict
from casino.storage import PlayerStorage
from casino.ui import (
    Color,
    Menu,
    ask_int,
    blank,
    clear,
    fmt_credits,
    info,
    print_result,
    require_enter,
    show_stats,
    titlecard,
)


# En funktion for å hente spillerene fra en fil definert i "storage" variabelen, lager en meny der man kan velge hvilke spiller du vil velge, og den returner spilleren
def _load_players(storage: PlayerStorage) -> Player:

    clear()

    players: dict[str, PlayerDict] = storage.data
    players_numbered: dict[int, Player] = {}

    alternatives: dict[int, str] = {}


    for i, [uuid, player_dict] in enumerate(players.items(), 1):
        player: Player = Player.from_dict(uuid, player_dict)

        players_numbered[i] = player
        alternatives[i] = f"{player.name} [{Color.MUTED.value}]{fmt_credits(player.balance)}[/]"

    menu = Menu(
        title="Select a player to use",
        options=alternatives
    )
     
    choice: int = menu.ask()

    return players_numbered[choice]

# En start funktion der man velger spiller (enten ny, eller eksisterende (hvis det eksisterer)), bruker funktionen _load_players for å velge eksisterende spiller
def select_player(storage: PlayerStorage) -> Player:
    clear()

    alternatives: dict[int, str] = {1:"New player"}

    if bool(storage.load()):
        alternatives[2] = "Load player"

    menu = Menu(
        title="Select player",
        options=alternatives,
    )

    choice: int = menu.ask()

    match choice:
        case 1:
            return Player(name = input("Name: "))
        case 2:
            return _load_players(storage)
        case _:
            raise ValueError(f"Unexpected choice: {choice}") 

# Selve klassen for hele casinoen, har storagen (for å lagre), spilleren og en liste av spillene som finnes
class Casino:
    def __init__(self, storage: PlayerStorage, player: Player, games: list[CasinoGame]) -> None:
        self.storage: PlayerStorage = storage
        self.player: Player = player
        self.games: list[CasinoGame] = games

        self._games_numbered: dict[int, CasinoGame] = {}
        for i, game in enumerate(self.games, 1):
            self._games_numbered[i] = game


    # Kjører spillets .play() funktion, dette gjør den etter den har fått bet og akseptert det, til slutt får den resultatet fra spillet og endrer spillerens "ballance" basert på det
    def _play_game(self, game: CasinoGame) -> None:
        clear()

        self.player.show_balance()
        info(f"Min bet is {game.min_bet}, write 0 to exit")

        bet: int = ask_int("Bet")

        while bet != 0:
            if bet < game.min_bet:
                info(f"Minimum bet is {game.min_bet}.")
                bet = ask_int("Bet")
            elif not self.player.has_amount(bet):
                info("You don't have enough credits.")
                bet = ask_int("Bet")
            else:
                break


        if bet == 0:
            return
        
        self.player.change_balance(-bet)

        clear()

        result: GameResult = game.play(bet)
        self.player.change_balance(result.payout)
        self.player.update_stats(result.outcome)

        print_result(result)
        info(f"{self.player.name} now has {fmt_credits(self.player.balance)}.")

        self.storage.update_and_save(self.player.to_dict())
        require_enter()

    # Her velger man et spill og bruker casinoen sin play_game() funksjon (den over)
    def _select_game(self) -> None:
        clear()

        titlecard("GAMES")
        blank()

        alternatives: dict[int, str] = {}

        for num, game in self._games_numbered.items():
            alternatives[num] = game.name
            

        menu = Menu(
            title = "Select a game",
            options=alternatives
        )

        
        choice: int = menu.ask()

        if choice == 0:
            return

        game: CasinoGame = self._games_numbered[choice]

        self._play_game(game)

    def _statistics_page(self) -> None:
        clear()
        
        titlecard("STATS")

        show_stats(self.player)

        require_enter()

    # Hovedmetoden til klassen, denne starter loopen som er selve casinoen
    # Returnerer True hvis programmet skal avsluttes, False hvis spilleren logget ut
    def run(self) -> bool:
        while True:
            clear()

            titlecard("CASINO")

            self.player.show_balance()
            blank()

            menu = Menu(
                title="Select an option",
                options={
                    1: "Play",
                    2: "Stats",
                    3: "Log out",
                },
                footer="Exit"
            )

            choice: int = menu.ask()

            match choice:
                case 0:
                    clear()
                    self.storage.update_and_save(self.player.to_dict())
                    return True
                case 1:
                    self._select_game()
                case 2:
                    self._statistics_page()
                case 3:
                    clear()
                    self.storage.update_and_save(self.player.to_dict())
                    return False
                case _:
                    pass
