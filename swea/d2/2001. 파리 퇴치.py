# 26-12-15-14:32
T = int(input())
for t in range(T):
    N, M = map(int, input().split())

    fly = [list(map(int, input().split())) for _ in range(N)]
    max_killed = 0
    for r in range(N - M + 1):
        for c in range(N - M + 1):
            killed = 0
            for tr in range(M):
                for tc in range(M):
                    killed += fly[r + tr][c + tc]
            max_killed = max(killed, max_killed)
    print(f"#{t + 1} {max_killed}")
