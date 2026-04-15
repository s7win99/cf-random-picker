import random
import time
from collections import defaultdict

import requests


BASE_URL = "https://codeforces.com/api"


def cf_get(method, params=None, retry=3):
    url = f"{BASE_URL}/{method}"

    for i in range(retry):
        try:
            resp = requests.get(url, params=params, timeout=15)
            data = resp.json()

            if data["status"] == "OK":
                return data["result"]

            raise RuntimeError(data.get("comment", "Codeforces API error"))

        except Exception as e:
            if i == retry - 1:
                raise e
            time.sleep(1)

    raise RuntimeError("Codeforces API request failed")


def load_handles_from_txt(path):
    handles = []

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            handle = line.strip()
            if handle:
                handles.append(handle)

    return handles


def problem_key(problem):
    return problem.get("contestId"), problem.get("index")


def get_user_solved(handle):
    solved = set()
    start = 1
    count = 1000

    while True:
        submissions = cf_get("user.status", {
            "handle": handle,
            "from": start,
            "count": count
        })

        if not submissions:
            break

        for sub in submissions:
            if sub.get("verdict") == "OK":
                problem = sub.get("problem", {})
                key = problem_key(problem)

                if key[0] is not None and key[1] is not None:
                    solved.add(key)

        if len(submissions) < count:
            break

        start += count
        time.sleep(0.3)

    return solved


def get_all_problems():
    result = cf_get("problemset.problems")
    problems = result["problems"]

    valid = []

    for p in problems:
        if (
            p.get("type") == "PROGRAMMING"
            and "rating" in p
            and p.get("contestId") is not None
            and p.get("index") is not None
        ):
            valid.append(p)

    return valid


def match_problem(
    problem,
    rating_min=None,
    rating_max=None,
    tags=None,
    tag_mode="all"
):
    rating = problem.get("rating")

    if rating is None:
        return False

    if rating_min is not None and rating < rating_min:
        return False

    if rating_max is not None and rating > rating_max:
        return False

    if tags:
        problem_tags = set(problem.get("tags", []))
        required_tags = set(tags)

        if tag_mode == "all":
            return required_tags.issubset(problem_tags)

        if tag_mode == "any":
            return not problem_tags.isdisjoint(required_tags)

        raise ValueError("tag_mode 只能是 'all' 或 'any'")

    return True


def pick_unsolved_problems(handles, plan, seed=None):
    if seed is not None:
        random.seed(seed)

    all_solved = set()

    for handle in handles:
        print(f"正在查询 {handle} 的 AC 题...")
        user_solved = get_user_solved(handle)
        print(f"{handle}: AC {len(user_solved)} 道")
        all_solved |= user_solved

    print(f"\n所有用户合计 AC 过 {len(all_solved)} 道不同题")

    all_problems = get_all_problems()
    selected = []

    used = set()

    for item in plan:
        rating_min = item.get("rating_min")
        rating_max = item.get("rating_max")
        tags = item.get("tags")
        tag_mode = item.get("tag_mode", "all")
        count = item["count"]

        candidates = []

        for problem in all_problems:
            key = problem_key(problem)

            if key in all_solved:
                continue

            if key in used:
                continue

            if match_problem(problem, rating_min, rating_max, tags, tag_mode):
                candidates.append(problem)

        if len(candidates) < count:
            raise ValueError(
                f"题目数量不足：rating={rating_min}-{rating_max}, "
                f"tags={tags}, tag_mode={tag_mode}, "
                f"需要 {count} 道，实际只有 {len(candidates)} 道"
            )

        picked = random.sample(candidates, count)

        for p in picked:
            used.add(problem_key(p))

        selected.extend(picked)

    return selected


def problem_url(problem):
    return (
        f"https://codeforces.com/problemset/problem/"
        f"{problem['contestId']}/{problem['index']}"
    )


def print_selected_problems(problems):
    print("\n抽题结果：")

    for i, p in enumerate(problems, 1):
        print(
            f"{i}. "
            f"{p['rating']} | "
            f"{p['contestId']}{p['index']} | "
            f"{p['name']} | "
            f"tags={p.get('tags', [])} | "
            f"{problem_url(p)}"
        )


if __name__ == "__main__":
    handles = load_handles_from_txt("handles.txt")

    plan = [
        {
            "rating_min": 800,
            "rating_max": 900,
            "tags": ["binary search"],
            "tag_mode": "all",
            "count": 2
        },
        {
            "rating_min": 800,
            "rating_max": 900,
            "tags": ["binary search", "dp"],
            "tag_mode": "any",
            "count": 1
        },
        {
            "rating_min": 1200,
            "rating_max": 1200,
            "tags": None,
            "tag_mode": "all",
            "count": 1
        },
        {
            "rating_min": 1400,
            "rating_max": 1400,
            "tags": ["greedy", "math"],
            "tag_mode": "any",
            "count": 1
        }
    ]

    problems = pick_unsolved_problems(handles, plan)

    print_selected_problems(problems)