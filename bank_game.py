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


def play_round(target):
    round_total = 0
    roll_num = 1
    while True:
        if roll_num <= 3:
            round_total = first_three(round_total)
        else:
            bank = should_bank(round_total, target)
            if bank:
                return round_total
            doubles, roll_total = roll_dice()
            if roll_total == 7:
                break
            round_total = after_three(round_total, doubles, roll_total)
        roll_num += 1
    return 0


def should_bank(round_total, target):
    if round_total >= target:
        return True
    else:
        return False


def average_for_target(target, trials):
    total = 0
    for i in range(trials):
        round_bank = play_round(target)
        total += round_bank
    return total / trials


def run_sim(trials):
    results = []
    while True:
        target = input("Give a target strategy: ")
        if target == "":
            break
        average = average_for_target(int(target), trials)
        results.append([target, average])
    return results




def print_results(results):
    for result in results:
        print()
        print(result)


def get_player_strats(num_players):
    player_strats = {}
    for player in range(num_players):
        target = input("Give a target strategy: ")
        player = player
        if player not in player_strats:
            player_strats[player] = []
        player_strats[player].extend([int(target), 1, 0])
    return player_strats


def main():
    num_players = int(input("How many players? "))
    trials = int(input("Give a number of trials to simulate: "))
    strats = get_player_strats(num_players)
    # results = run_sim(trials, strats)
    # print_results(results)
    play_round(strats)


if __name__ == "__main__":
    main()