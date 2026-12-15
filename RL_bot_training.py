import random
import json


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


def play_round(players, num_players, i, rounds, q_table, epsilon, player_totals, bot_total):
    round_total = 0
    roll_num = 1
    banked_players = 0
    bot = [f"Player {num_players}", 1, 0]
    bot_decisions = []
    for player, info in players.items():
        info[1] = 1
        info[2] = 0
    while True:
        if roll_num <= 3:
            round_total = first_three(round_total)
        else:
            for player, info in players.items():
                bank = others_should_bank(info[0], round_total)
                if bank == "Bank":
                    if info[1] == 1:
                        info[2] = round_total
                        info[1] = 0
                        banked_players += 1
            if bot[1] == 1:
                game_state, bot_bank = bot_should_bank(
                    round_total, players, num_players, f"Player {num_players}",
                    banked_players, i, rounds, q_table, epsilon, player_totals, bot_total)
                if bot_bank == "Bank":
                        bot[2] = round_total
                        bot[1] = 0
                        banked_players += 1
                bot_decisions.append((game_state, bot_bank))
            if banked_players == num_players:
                break
            doubles, roll_total = roll_dice()
            if roll_total == 7:
                break
            round_total = after_three(round_total, doubles, roll_total)
        roll_num += 1
    return players, bot, bot_decisions


def get_pot_size(pot):
    if pot < 500:
        pot_size = "under 500"
    elif 500 <= pot < 1000:
        pot_size = "500-1000"
    elif 1000 <= pot < 1500:
        pot_size = "1000-1500"
    elif 1500 <= pot < 2000:
        pot_size = "1500-2000"
    elif 2000 <= pot < 2500:
        pot_size = "2000-2500"
    elif 2500 <= pot < 3000:
        pot_size = "2500-3000"
    else:
        pot_size = "above 3000"
    return pot_size


def get_max_score(players, bot_player):
    max_score = 0
    for player, score in players.items():
        if player != bot_player:
            if score > max_score:
                max_score = score
    return max_score


def get_score_gap(player_totals, bot_total, bot_player):
    bot_score = bot_total[bot_player]
    max_score = get_max_score(player_totals, bot_player)
    score_diff = bot_score - max_score
    if score_diff > 0:
        score_gap = "Ahead"
    elif score_diff == 0:
        score_gap = "Tied"
    elif 0 > score_diff >= -500:
        score_gap = "Close Behind"
    elif -500 > score_diff >= -1000:
        score_gap = "Behind"
    else:
        score_gap = "Way Behind"
    return score_gap


def others_should_bank(target, pot):
    if pot >= target:
        return "Bank"
    return "Roll"


def bot_should_bank(pot, players, num_players,
                    bot_player, banked_players, i, rounds, q_table, epsilon,
                    player_totals, bot_total):
    game_state = get_game_state(pot, players, num_players, bot_player, banked_players, i, rounds,
                                player_totals, bot_total)
    actions = ["Bank", "Roll"]
    if random.random() < epsilon:
        return game_state, random.choice(actions)
    bank_value = q_table.get(game_state, {}).get("Bank", 0)
    roll_value = q_table.get(game_state, {}).get("Roll", 0)
    if bank_value > roll_value:
        return game_state, "Bank"
    if roll_value > bank_value:
        return game_state, "Roll"
    return game_state, random.choice(actions)


def get_game_state(pot, players, num_players,
                   bot_player, banked_players, i, rounds, player_totals, bot_total):
    pot_size = get_pot_size(pot)
    if i > 0:
        score_gap = get_score_gap(player_totals, bot_total, bot_player)
    else:
        score_gap = "First Game"
    rounds_remaining = rounds - i
    return pot_size, score_gap, rounds_remaining, banked_players, num_players


def get_player_strats_for_search(num_players):
    player_strats = {}
    for player in range(num_players-1):
        target = input(f"Give a target strategy for Player {player+1}: ")
        if player not in player_strats:
            player_strats[f"Player {player+1}"] = []
        player_strats[f"Player {player+1}"].extend([int(target), 1, 0])
    return player_strats


def play_full_game(players, num_players, rounds, q_table, epsilon):
    player_totals = {}
    bot_total = {}
    bot_decisions_game = []
    for i in range(rounds):
        player_scores, bot, bot_decisions_round = play_round(players, num_players, i, rounds, q_table, epsilon, player_totals, bot_total)
        for player, score in player_scores.items():
            if player not in player_totals:
                player_totals[player] = 0
            player_totals[player] += score[2]
        if bot[0] not in bot_total:
            bot_total[bot[0]] = 0
        bot_total[bot[0]] += bot[2]
        bot_decisions_game.extend(bot_decisions_round)
    return player_totals, bot_total, bot_decisions_game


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


def update_q_table(q_table, reward, bot_decisions):
    for decision in bot_decisions:
        if decision[0] not in q_table:
            q_table[decision[0]] = {"Bank": 0, "Roll": 0}
        q_values = q_table[decision[0]]
        for action, old_q_value in q_values.items():
            if action == decision[1]:
                q_values[decision[1]] = old_q_value + 0.1 * (reward - old_q_value)
    return q_table

def find_wins(players, rounds, trials, num_players):
    points = {}
    wins = {}
    q_table = {}
    epsilon = 0.1
    for i in range(trials):
        reward = 0
        player_totals, bot_total, bot_decisions = play_full_game(players, num_players, rounds, q_table, epsilon)
        for player, scores in player_totals.items():
            if player not in points:
                points[player] = 0
            points[player] = scores
        for bot_name, score in bot_total.items():
            points[bot_name] = score
        for player, score in points.items():
            if player not in wins:
                wins[player] = 0
        did_tie, point_getter = find_who_won(points)
        if not did_tie:
            for player, win_num in wins.items():
                if player == point_getter:
                    wins[player] += 1
            if point_getter == f"Player {num_players}":
                reward = 1
        else:
            for player, win_num in wins.items():
                for tied in point_getter:
                    if player == tied:
                        wins[player] += 1 / len(point_getter)
            if f"Player {num_players}" in point_getter:
                reward = 1 / len(point_getter)
        q_table = update_q_table(q_table, reward, bot_decisions)
    return wins, q_table


def find_win_percent(players, rounds, trials, num_players):
    wins, q_table = find_wins(players, rounds, trials, num_players)
    averages = {}
    for player, info in players.items():
        if player not in averages:
            averages[player] = []
        averages[player].append(info[0])
    for player, win_num in wins.items():
        if player not in averages:
            averages[player] = []
        averages[player].append(win_num / trials)
    return averages, q_table


def run_sim(players, rounds, trials, num_players):
    win_percent, q_table = find_win_percent(players, rounds, trials, num_players)
    return win_percent, q_table


def save_q_table(q_table, filename):
    rows = [[list(state), values] for state, values in q_table.items()]
    with open(filename, "w") as file:
        json.dump(rows, file, indent=2)


def main():
    num_players = int(input("How many players? "))
    trials = int(input("How many games do you want to simulate? "))
    rounds = int(input("How many rounds per game? "))
    print()
    players = get_player_strats_for_search(num_players)
    results, q_table = run_sim(players, rounds, trials, num_players)
    save_q_table(q_table, "q_table.json")


if __name__ == "__main__":
    main()