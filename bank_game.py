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


def get_totals(players, trials, num_players):
    totals = {}
    for i in range(trials):
        player_scores = play_round(players, num_players)
        for player, items in player_scores.items():
            if player not in totals:
                totals[player] = 0
            totals[player] += items[2]
    return totals


def find_averages(players, trials, num_players):
    averages = {}
    totals = get_totals(players, trials, num_players)
    for player, scores in totals.items():
        if player not in averages:
            averages[player] = 0
        averages[player] = scores / trials
    return averages


def run_sim(trials, players, num_players):
    results = []
    averages = find_averages(players, trials, num_players)
    results.append(averages)
    return results


def print_results(results):
    for result in results:
        print()
        print(result)


def get_player_strats(num_players):
    player_strats = {}
    for player in range(num_players):
        target = input("Give a target strategy: ")
        if player not in player_strats:
            player_strats[f"Player {player+1}"] = []
        player_strats[f"Player {player+1}"].extend([int(target), 1, 0])
    return player_strats


def main():
    num_players = int(input("How many players? "))
    trials = int(input("Give a number of trials to simulate: "))
    players = get_player_strats(num_players)
    results = run_sim(trials, players, num_players)
    print_results(results)
    # players = play_round(players)
    # print(players)


if __name__ == "__main__":
    main()