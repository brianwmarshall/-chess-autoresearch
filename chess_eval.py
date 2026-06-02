import chess
import chess.engine

def expected_score(a, b):
    return 1 / (1 + 10 ** ((b - a) / 400))

def update_elo(r, e, a, k=32):
    return r + k * (a - e)

def play_game(time_limit=0.1):
    import moonfish
    board = chess.Board()
    torchchess = chess.engine.SimpleEngine.popen_uci(
        ["python3", "/Users/brianmarshall/Downloads/torchchess-elo800-main/engine.py"]
    )
    move_count = 0
    while not board.is_game_over():
        if board.turn == chess.WHITE:
            move = moonfish.search_move(board)
            board.push(move)
        else:
            result = torchchess.play(board, chess.engine.Limit(time=time_limit))
            board.push(result.move)
        move_count += 1
        if move_count > 200:
            break
    torchchess.quit()
    outcome = board.outcome()
    if outcome is None:
        return 0.5
    return 1 if outcome.winner == chess.WHITE else 0 if outcome.winner == chess.BLACK else 0.5

me, te = 1500.0, 1500.0
print(f"{'Game':<6} {'Result':<12} {'Moonfish':<14} {'TorchChess'}")
print("-" * 48)
for i in range(10):
    try:
        s = play_game()
        ex = expected_score(me, te)
        me = update_elo(me, ex, s)
        te = update_elo(te, 1-ex, 1-s)
        label = "Moonfish" if s==1 else "TorchChess" if s==0 else "Draw"
        print(f"{i+1:<6} {label:<12} {me:<14.1f} {te:.1f}")
    except Exception as e:
        print(f"Game {i+1} error: {e}")
print(f"\nFinal: Moonfish {me:.1f} | TorchChess {te:.1f}")
