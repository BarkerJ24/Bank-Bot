import random


def roll_dice():
    roll1 = random.randint(1, 6)
    roll2 = random.randint(1, 6)
    roll_total = roll1 + roll2
    if roll1 == roll2:
        return True, roll_total
    return False, roll_total

def first_three(round_total):
    doubles, roll_total = roll_dice()
    if roll_total == 7:
        round_total += 70
    else:
        round_total += roll_total
    return round_total

def after_three(round_total, doubles, roll_total):
    if doubles:
        round_total = round_total * 2
    else:
        round_total += roll_total
    return round_total


def play_round(players, num_players):
    round_total = 0
    roll_num = 1
    banked_players = 0
    for player, info in players.items():
        info[1] = 1
        info[2] = 0
    while True:
        if roll_num <= 3:
            round_total = first_three(round_total)
        else:
            for player, info in players.items():
                bank = should_bank(round_total, info)
                if bank:
                    if info[1] == 1:
                        info[2] = round_total
                        info[1] = 0
                        banked_players += 1
            if banked_players == num_players:
                break
            doubles, roll_total = roll_dice()
            if roll_total == 7:
                break
            round_total = after_three(round_total, doubles, roll_total)
        roll_num += 1
    return players


def should_bank(round_total, info):
    if round_total >= info[0]:
        return True
    return False


def get_totals(players, rounds, num_players):
    totals = {}
    for i in range(rounds):
        player_scores = play_round(players, num_players)
        for player, items in player_scores.items():
            if player not in totals:
                totals[player] = 0
            totals[player] += items[2]
    return totals


def find_who_won(points):
    highest_score = 0
    winning_player = ""
    ties = []
    for player, score in points.items():
        if score > highest_score:
            winning_player = player
            highest_score = score
    for player, score in points.items():
        if score == highest_score:
            ties.append(player)
    if len(ties) > 1:
        return True, ties
    return False, winning_player


def find_wins(players, rounds, trials, num_players):
    points = {}
    wins = {}
    for i in range(trials):
        totals = get_totals(players, rounds, num_players)
        for player, scores in totals.items():
            if player not in points:
                points[player] = 0
            points[player] = scores
        for player, score in points.items():
            if player not in wins:
                wins[player] = 0
        did_tie, point_getter = find_who_won(points)
        if not did_tie:
            for player, win_num in wins.items():
                if player == point_getter:
                    wins[player] += 1
        else:
            for player, win_num in wins.items():
                for tied in point_getter:
                    if player == tied:
                        wins[player] += 1 / len(point_getter)
    return wins


def find_win_percent(players, rounds, trials, num_players):
    wins = find_wins(players, rounds, trials, num_players)
    averages = {}
    for player, info in players.items():
        if player not in averages:
            averages[player] = []
        averages[player].append(info[0])
    for player, win_num in wins.items():
        if player not in averages:
            averages[player] = []
        averages[player].append(win_num / trials)
    return averages


def run_sim(players, rounds, trials, num_players):
    win_percent = find_win_percent(players, rounds, trials, num_players)
    return win_percent


def get_player_strats(num_players):
    player_strats = {}
    for player in range(num_players):
        target = input(f"Give a target strategy for Player {player+1}: ")
        if player not in player_strats:
            player_strats[f"Player {player+1}"] = []
        player_strats[f"Player {player+1}"].extend([int(target), 1, 0])
    return player_strats


def get_player_strats_for_search(num_players):
    player_strats = {}
    for player in range(num_players-1):
        target = input(f"Give a target strategy for Player {player+1}: ")
        if player not in player_strats:
            player_strats[f"Player {player+1}"] = []
        player_strats[f"Player {player+1}"].extend([int(target), 1, 0])
    return player_strats


def print_highest(results):
    for strat, score in results.items():
        print(f"Using {strat} strategy, win percentage = {score[1]}")


def search_strategies(rounds, trials, num_players):
    all_results = {}
    players = get_player_strats_for_search(num_players)
    print()
    test_min = int(input("Enter a minimum test strategy: "))
    test_max = int(input("Enter a maximum test strategy: "))
    test_step = int(input("Enter a number to step every test by: "))
    for strategy in range(test_min, test_max, test_step):
        players[f"Player {num_players}"] = [strategy, 1, 0]
        one_sim_results = run_sim(players, rounds, trials, num_players)
        if strategy not in all_results:
            all_results[strategy] = []
        all_results[strategy].extend(one_sim_results[f"Player {num_players}"])
    print_highest(all_results)


def main():
    num_players = int(input("How many players? "))
    trials = int(input("How many games do you want to simulate? "))
    rounds = int(input("How many rounds per game? "))
    print()
    search_strategies(rounds, trials, num_players)


if __name__ == "__main__":
    main()