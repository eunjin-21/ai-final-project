# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py                  ← config.py 의 사용할_도메인 으로 전체 분석
    python3 main.py 운동기록          ← 도메인을 골라서 전체 분석
    python3 main.py 운동기록 수영     ← ③ 찾기: 수영만 골라 요약

⑥ 화면: 어떻게 실행하든 결과가 화면에 찍힌 뒤 작은 창이 바로 뜬다.
         창을 닫으면 프로그램이 끝난다.
"""
import csv
import sys

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려줌"""
    행들 = []

    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)

    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            텍스트 = 원값.replace(",", "").strip()
            if 텍스트.endswith("시간"):
                값 = round(float(텍스트[:-2]) * 60)
            elif 텍스트.endswith("분"):
                값 = int(텍스트[:-1])
            else:
                값 = int(텍스트)
        except (ValueError, OverflowError):
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류별로 [합계, 건수, 최댓값] 을 한 번에 구한다."""
    합계 = {}
    건수 = {}
    최대 = {}

    for 날짜, 분류, 값 in 남김:
        if 분류 not in 합계:
            합계[분류] = 0
        합계[분류] = 합계[분류] + 값

        if 분류 not in 건수:
            건수[분류] = 0
        건수[분류] = 건수[분류] + 1

        if 분류 not in 최대:
            최대[분류] = 값
        if 값 > 최대[분류]:
            최대[분류] = 값

    return {"합계": 합계, "건수": 건수, "최댓값": 최대}


def 표_찍기(제목, 표, 단위):
    """분류별 숫자 하나를 큰 값부터 줄 세워 찍는다."""
    print()
    print("[%s]" % 제목)

    if 제목 == "분류별 합계":
        인덱스 = 0
        출력단위 = 단위
    elif 제목 == "분류별 건수":
        인덱스 = 1
        출력단위 = "건"
    else:
        인덱스 = 2
        출력단위 = 단위

    for 분류 in sorted(표, key=lambda k: -표[k][인덱스]):
        print("  %-12s %10s %s" % (
            분류,
            format(표[분류][인덱스], ","),
            출력단위,
        ))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]

    결과 = 묶기(남김)
    합계 = 결과["합계"]
    건수 = 결과["건수"]
    최대 = 결과["최댓값"]

    분류별_결과 = {}
    for 분류 in 합계:
        분류별_결과[분류] = [합계[분류], 건수[분류], 최대[분류]]

    표_찍기("분류별 합계", 분류별_결과, 단위)
    표_찍기("분류별 건수", 분류별_결과, 단위)
    표_찍기("분류별 최댓값", 분류별_결과, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def 찾기(남김, 찾을_분류):
    """③ 찾을 분류의 행만 골라 합계 · 건수 · 최댓값 · 평균을 돌려준다.

    그 분류가 하나도 없으면 None 을 돌려준다.
    """
    찾을_분류 = 찾을_분류.strip()

    고른_행 = []
    for 날짜, 분류, 값 in 남김:
        if 분류 == 찾을_분류:
            고른_행.append((날짜, 분류, 값))

    if len(고른_행) == 0:
        return None

    결과 = 묶기(고른_행)
    합계 = 결과["합계"][찾을_분류]
    건수 = 결과["건수"][찾을_분류]
    return {
        "합계": 합계,
        "건수": 건수,
        "최댓값": 결과["최댓값"][찾을_분류],
        "평균": 합계 / 건수,
    }


def 요약_줄들(요약, 단위):
    """찾기() 가 돌려준 요약을 화면과 창에 쓸 글줄 목록으로 바꾼다."""
    return [
        "건수    %s 건" % format(요약["건수"], ","),
        "합계    %s %s" % (format(요약["합계"], ","), 단위),
        "최댓값  %s %s" % (format(요약["최댓값"], ","), 단위),
        "평균    %.1f %s" % (요약["평균"], 단위),
    ]


def 전체_줄들(남김, 단위):
    """분류별 합계 · 건수를 큰 합계부터 글줄 목록으로 만든다 (창에 띄울 내용)."""
    결과 = 묶기(남김)
    합계 = 결과["합계"]
    건수 = 결과["건수"]

    줄들 = []
    for 분류 in sorted(합계, key=lambda k: -합계[k]):
        줄들.append("%s   %s %s (%d건)" % (분류, format(합계[분류], ","), 단위, 건수[분류]))

    if len(남김) > 0:
        줄들.append("전체 평균   %.1f %s" % (sum(합계.values()) / len(남김), 단위))
    return 줄들


def 창(제목, 줄들):
    """⑥ 작은 창에 제목과 글줄들을 띄운다.

    창을 닫아야 프로그램이 끝나므로 맨 마지막에 부른다.
    tkinter 는 창을 띄울 때만 필요해서 여기서 불러온다.
    창을 못 띄우는 환경이면 이유를 알려 주고 넘어간다 (결과는 이미 찍혀 있다).
    """
    try:
        import tkinter as tk
    except ImportError:
        print("(tkinter 가 없어 창은 띄우지 않았습니다. 결과는 위에 있습니다.)")
        return

    try:
        루트 = tk.Tk()
    except tk.TclError:
        print("(화면이 없는 환경이라 창은 띄우지 않았습니다. 결과는 위에 있습니다.)")
        return

    루트.title(제목)
    tk.Label(루트, text=제목, font=("맑은 고딕", 16, "bold")).pack(
        anchor="w", padx=20, pady=(16, 8))
    for 줄 in 줄들:
        tk.Label(루트, text=줄, font=("맑은 고딕", 14)).pack(
            anchor="w", padx=20, pady=4)

    루트.attributes("-topmost", True)
    루트.after(1000, lambda: 루트.attributes("-topmost", False))
    루트.focus_force()

    루트.mainloop()


def main():
    인자 = sys.argv[1:]

    if len(인자) >= 1:
        이름 = 인자[0]
    else:
        이름 = config.사용할_도메인

    if len(인자) >= 2:
        찾을_분류 = 인자[1]
    else:
        찾을_분류 = None

    if 이름 not in config.DOMAINS:
        print("모르는 도메인입니다: %s" % 이름)
        print("쓸 수 있는 것: %s" % ", ".join(config.DOMAINS))
        sys.exit(1)

    설정 = config.DOMAINS[이름]
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    단위 = 설정["단위"]

    if 찾을_분류 is None:
        분석하고_출력하기(남김, 설정)
        제목 = "%s — 분류별 합계" % 설정["이름"]
        줄들 = 전체_줄들(남김, 단위)
    else:
        요약 = 찾기(남김, 찾을_분류)
        if 요약 is None:
            있는_분류 = sorted(set(분류 for 날짜, 분류, 값 in 남김))
            print()
            print("「%s」 는 없는 분류입니다." % 찾을_분류)
            print("있는 분류: %s" % ", ".join(있는_분류))
            sys.exit(1)

        제목 = "%s — %s 요약" % (설정["이름"], 찾을_분류.strip())
        줄들 = 요약_줄들(요약, 단위)
        print()
        print("[%s]" % 제목)
        for 줄 in 줄들:
            print("  " + 줄)

    창(제목, 줄들)


if __name__ == "__main__":
    main()
