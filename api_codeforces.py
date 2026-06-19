import requests

def check_handle_exists(handle: str) -> bool:
    url = f"https://codeforces.com/api/user.info?handles={handle}"
    
    try:
        response = requests.get(url)
        data = response.json()

        if data["status"] == "OK":
            return True
        else:
            return False

    except Exception as e:
        print("API error:", e)
        return False
    
def get_full_user_info(handle):
    url = f"https://codeforces.com/api/user.info?handles={handle}"

    try:
        response = requests.get(url)
        data = response.json()

        if data["status"] == "OK":
            user = data["result"][0]

            return {
                "handle": user.get("handle"),
                "rank": user.get("rank", "Unrated"),
                "rating": user.get("rating", 0),

                "max_rating": user.get("maxRating", 0),

        
                "maxRating": user.get("maxRating", 0),
                "maxRank": user.get("maxRank", user.get("rank", "Unrated")),

                "contribution": user.get("contribution", 0),
                "avatar": user.get("avatar", ""),
                "last_online": user.get("lastOnlineTimeSeconds")
            }
    except:
        pass

    return None

def get_user_contests(handle):
    import requests

    url = f"https://codeforces.com/api/user.rating?handle={handle}"

    try:
        response = requests.get(url)
        data = response.json()

        if data["status"] == "OK":
            return data["result"]

    except Exception as e:
        print("Contest API error:", e)

    return []

def get_upcoming_contests():
    import requests

    url = "https://codeforces.com/api/contest.list"

    try:
        response = requests.get(url)
        data = response.json()

        if data["status"] == "OK":
            contests = data["result"]

            upcoming = [c for c in contests if c["phase"] == "BEFORE"]

            return upcoming[:20]

    except Exception as e:
        print("Contest API error:", e)

    return []

def get_solved_problems(handle):
    import requests

    url = f"https://codeforces.com/api/user.status?handle={handle}"

    try:
        response = requests.get(url)
        data = response.json()

        if data["status"] == "OK":
            submissions = data["result"]

            solved = {}
            
            for sub in submissions:
                if sub["verdict"] == "OK":
                    problem = sub["problem"]
                    key = f'{problem["contestId"]}-{problem["index"]}'

                    if key not in solved:
                        solved[key] = {
                            "name": problem["name"],
                            "contestId": problem.get("contestId", ""),
                            "index": problem.get("index", ""),
                            "rating": problem.get("rating", "—"),
                            "tags": ", ".join(problem.get("tags", [])),
                            "time": sub["creationTimeSeconds"]
                        }

            return list(solved.values())[:50]

    except Exception as e:
        print("Solved API error:", e)

    return []

def get_rating_history(handle):
    import requests

    url = f"https://codeforces.com/api/user.rating?handle={handle}"
    response = requests.get(url).json()

    if response["status"] != "OK":
        return []

    return response["result"]