# ==============================================================================
# [Lv. 0] 181871. 문자열이 몇 번 등장하는지 세기
# - 플랫폼: Programmers
# - 난이도: Lv. 0
# - 풀이 날짜: 2026-12-15 15:34
# - 언어: Python
# - 문제 링크: https://school.programmers.co.kr/learn/courses/30/lessons/181871
# ==============================================================================

def solution(myString, pat):
    answer = 0 
    
    for i in range(len(myString) - len(pat) + 1):
        if myString[i:i + len(pat)] == pat:
            answer += 1
            
    return answer