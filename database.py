import os
import json
import requests
import time
import random
from urllib.parse import quote
from register import CLASS_REGISTRY, object_from_dict


DB_PATH = "db"

def find_all_lines(substring, text):
    return [
        i
        for i, line in enumerate(text.splitlines())
        if substring in line
    ]

def find_line(substring,text):
    text = text.splitlines()
    index = 0
    for item in text:
        if substring in item:
            return index
        index += 1

def load_meta():
    with open(os.path.join(DB_PATH, "meta.json")) as f:
        return json.load(f)


def save_meta(meta):
    with open(os.path.join(DB_PATH, "meta.json"), "w") as f:
        json.dump(meta, f, indent=4)



def generate_id(prefix,id = None, transformation = None):
    if id is None:
        if prefix != "U":
            meta = load_meta()
            pre = meta["next_ids"][prefix]
            new_id = f"{prefix}-{pre + 1:06d}"
            meta["next_ids"][prefix] += 1
            save_meta(meta)
            return new_id
        else:
            meta = load_meta()
            pre = meta["next_ids"][prefix]
            new_id = f"{prefix}-{((pre + 1) * 10):06d}"
            meta["next_ids"][prefix] += 1
            save_meta(meta)
            return new_id
    else:
        if prefix == "U" and id is not None:
            meta = load_meta()
            header,id = id.split("-")
            if int(id) < 600000:
                id = int(id) + 600000 + transformation
            new_id = f"{prefix}-{id:06d}"
            return new_id


        return None



def revert_id(prefix):
    meta = load_meta()
    pre = meta["next_ids"][prefix]
    meta["next_ids"][prefix] -= 1
    save_meta(meta)


def safe_load_json(path):
    try:
        with open(path, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)



def get_or_create_super_entry(payload):
    path = os.path.join(DB_PATH, "super_attacks.json")
    db = safe_load_json(path)

    for key,value in db.items():
        if value == payload:
            return key

    candidate_id = generate_id("SA")
    db[candidate_id] = payload
    save_json(path, db)
    return candidate_id

def get_or_create_domain_entry(payload):
    path = os.path.join(DB_PATH, "domains.json")
    db = safe_load_json(path)

    for key,value in db.items():
        if value["name"].title() == payload["name"].title():
            db[key] = payload
            save_json(path, db)
            return key



    candidate_id = generate_id("DM")
    db[candidate_id] = payload
    save_json(path, db)
    return candidate_id


def get_domain_id(name):
    path = os.path.join(DB_PATH, "domains.json")
    db = safe_load_json(path)

    for key,value in db.items():
        if value["name"].title() == name.title():
            return key

    raise Exception("Domain not found")

def get_domain(domain_id):
    domains = retrieve_dict("domains.json")
    try:
        entry = domains[domain_id]
    except KeyError:
        raise NameError("Doesn't correspond to the name or ID of a domain")
    return entry

def get_or_create_unit_entry(payload):
    path = os.path.join(DB_PATH, "units.json")
    db = safe_load_json(path)

    name = payload.get("name")
    title = payload.get("title")

    for key, value in db.items():
        if value.get("name") == name and value.get("title") == title:
            db[key] = payload
            save_json(path, db)
            return key

    candidate_id = generate_id("U")
    db[candidate_id] = payload
    save_json(path, db)
    return candidate_id


def get_or_create_transformation_entry(uid,transformation,payload):
    path = os.path.join(DB_PATH, "units.json")
    db = safe_load_json(path)
    candidate_id = generate_id("U", uid, transformation)
    db[candidate_id] = payload
    save_json(path, db)
    return candidate_id

def get_or_create_passive_entry(unit_id, payload):
    path = os.path.join(DB_PATH, "passives.json")
    db = safe_load_json(path)

    # Enforce 1-to-1 constraint via uid
    for pid, passive in db.items():
        if passive.get("uid") == unit_id:
            db[pid] = payload
            save_json(path, db)
            return pid

    # Create new passive
    pid = generate_id("PA")
    payload["uid"] = unit_id
    db[pid] = payload
    save_json(path, db)
    return pid


def add_unit_to_db(unit):
    uid = get_or_create_unit_entry(unit.get_identification())
    sid = get_or_create_super_entry(unit.get_super_attack())
    pid = get_or_create_passive_entry(uid, unit.get_passive())
    get_or_create_unit_entry(unit.get_payload())
    return uid, sid, pid


def add_transformation_to_db(uid,transformation:int,unit):
    uid = get_or_create_transformation_entry(uid,transformation,unit.get_payload())
    sid = get_or_create_super_entry(unit.get_super_attack())
    pid = get_or_create_passive_entry(uid, unit.get_passive())
    return uid, sid, pid



def add_to_db(prefix, dictionary_entry, filename, overwrite = False, transform = False):

    prefix_map = {
        "units.json": "U",
        "super_attacks.json": "SA",
        "passives.json": "PA",
        "link_skills.json": "LS",
        "categories.json": "CT"
    }

    if filename not in prefix_map:
        raise ValueError(f"Unknown database file: {filename}")


    path = os.path.join(DB_PATH, filename)
    db = safe_load_json(path)

    # Build the ID *before* checking duplicates
    new_id = generate_id(prefix)

    for item in list(db.keys()):
        name = db[item]["name"]
        title = db[item]["title"]
        if dictionary_entry["name"] == name and dictionary_entry["title"] == title:
            revert_id(prefix)
            if not overwrite:
                raise ValueError(f"Item already exists in {filename} (duplicate).")
            else:
                db[item] = dictionary_entry
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(db, f, indent=4, ensure_ascii=False)
                    break

                return new_id

    # ---- SAFE ADD ----
    db[new_id] = dictionary_entry
    with open(path, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=4, ensure_ascii=False)

    return new_id





def retrieve_from_db(ID, filename):
    prefix_map = {
        "units.json": "U",
        "super_attacks.json": "SA",
        "passives.json": "PA",
        "link_skills.json": "LS",
        "categories.json": "CT"
    }

    if filename not in prefix_map:
        raise ValueError(f"Unknown database file: {filename}")

    prefix = prefix_map[filename]
    ID_str = f"{prefix}-{ID:06d}"

    path = os.path.join(DB_PATH, filename)
    db = safe_load_json(path)

    if ID_str not in db:
        raise ValueError(f"ID {ID_str} not found in {filename}")

    return db[ID_str]

def id_exists(ID, filename):
    prefix_map = {
        "units.json": "U",
        "super_attacks.json": "SA",
        "passives.json": "PA",
        "link_skills.json": "LS",
        "categories.json": "CT"
    }

    if filename not in prefix_map:
        raise ValueError(f"Unknown database file: {filename}")


    path = os.path.join(DB_PATH, filename)
    db = safe_load_json(path)

    if ID not in db:
        return False

    return True



def retrieve_dict(filename):
    path = os.path.join(DB_PATH, filename)
    db = safe_load_json(path)
    return db


def get_unit_id(payload):
    dictionary = retrieve_dict("units.json")
    for key,value in dictionary.items():
        if value["name"] == payload["name"] and value["title"] == payload["title"]:
            return key
    return None



def get_unit(id):
    dictionary = retrieve_dict("units.json")
    try:
        entry = dictionary[id]

    except KeyError:
        raise NameError("Doesn't correspond to the name or ID of a unit")
    return entry

def get_passive(pid):
    dictionary = retrieve_dict("passives.json")
    try:
        entry = dictionary[pid]
    except KeyError:
        raise NameError("Doesn't correspond to the name or ID of a passive")
    return entry

def get_super_attack(sid):
    dictionary = retrieve_dict("super_attacks.json")
    try:
        entry = dictionary[sid]
    except KeyError:
        raise NameError("Doesn't correspond to the name or ID of a super attack")
    return entry



def get_link_skill_id(name):
    dictionary = retrieve_dict("link_skills.json")
    reverse_dict = {}

    for item in list(dictionary.keys()):
        reverse_dict[dictionary[item]["name"]] = item
    return reverse_dict[name]


def get_link_skill(id):
    if id[0:2] != "LS":
        return get_link_skill(get_link_skill_id(id))
    dictionary = retrieve_dict("link_skills.json")
    try:
        entry = dictionary[id]
    except KeyError:
        raise NameError("Doesn't correspond to the name or ID of a link_skill")
    return {entry["name"]: object_from_dict(entry["effect"])}




def get_all_link_skills():
    dictionary = retrieve_dict("link_skills.json")
    result = {}
    for item in list(dictionary.values()):
        result[item["name"]] = item["effect"]

    return result


def get_category_id(name):
    dictionary = retrieve_dict("categories.json")
    reverse_dict = {}
    for item in list(dictionary.keys()):
        reverse_dict[dictionary[item]["name"]] = item
    return reverse_dict[name]

def get_category(id):
    dictionary = retrieve_dict("categories.json")
    return dictionary[id]


def get_all_categories():
    dictionary = retrieve_dict("categories.json")
    reverse_dict = {}

    for item in list(dictionary.keys()):
        reverse_dict[dictionary[item]["name"]] = item

    return list(reverse_dict.keys())


def find_all(sub, string):
    output = []
    start = 0
    while True:
        index = string.find(sub, start)
        if index == -1:
            break
        output.append(index)
        start = index + 1  # move past this occurrence
    return output


def search_char_info(name, title, transformation=0):
    global html
    output_file = "output.txt"
    base_url = "https://dbz-dokkanbattle.fandom.com/wiki/"
    # Format the title + name for a URL
    extra = quote(f"{title} {name}")  # Converts spaces & special chars to URL-safe format
    url = base_url + extra

    if os.path.exists(output_file):
        choice = os.getenv("AUTO_GRAB") or input(f"Detected {output_file}. Load it instead of fetching? (y/n): ").strip().lower()

        if choice == "y":
            print("Loading HTML from file…")
            with open(output_file, "r", encoding="utf-8") as f:
                html = f.read()
        elif choice == "n":
            print(f"Fetching: {url}")
            response = requests.get(url, headers={"User-Agent": "MyScraperBot/1.0 (+email@example.com)"})
            time.sleep(random.uniform(2, 5))

            if response.status_code == 200:
                html = response.text
                with open(output_file, "w", encoding="utf-8") as f:
                    f.write(html)
                    print(f"Saved HTML to {output_file}")
            else:
                print(f"Failed to fetch page. Status: {response.status_code}")
                html = None

    else:
        # ----------------------------------------------------
        # FILE DOES NOT EXIST → FETCH FRESH HTML
        # ----------------------------------------------------
        print(f"Fetching: {url}")
        response = requests.get(url, headers={"User-Agent": "MyScraperBot/1.0 (+email@example.com)"})
        time.sleep(random.uniform(2, 5))

        if response.status_code == 200:
            html = response.text
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(html)
                print(f"Saved HTML to {output_file}")
        else:
            print(f"Failed to fetch page. Status: {response.status_code}")
            html = None

    string = html.splitlines()
    candidates = []
    hp = []
    attack = []
    defense = []
    typing = ""
    hero = ""
    rarity = ""

    substrings = [
        "<td style=\"border-style: outset; border-color: #ffffff; background:#3C9022; height: 20px; width: 20%;\">",
        "<td style=\"border-style: outset; border-color: #ffffff; background:#E55019; height: 20px; width: 20%;\">",
        "<td style=\"border-style: outset; border-color: #ffffff; background:#3D67CC; height: 20px; width: 20%;\">",
    ]

    for i in range(0, len(string)):
        if any(sub in string[i] for sub in substrings):
            candidates.append(string[i + 1])
            candidates.append(string[i + 2])
            candidates.append(string[i + 3])
            candidates.append(string[i + 4])

        if "<nav class=\"article-categories CategorySelect articlePage\" id=\"articleCategories\">" in string[i]:
            for item in string[i:i + 100]:
                for rar in ["LR","UR"]:
                    if rar in item:
                        rarity = rar


                for type in ["PHY", "AGL", "TEQ", "STR", "INT"]:
                    if type in item:
                        typing = type
                for ali in ["Super", "Extreme"]:
                    if ali in item:
                        hero = ali
                if typing != "" and hero != "" and rar != "":
                    break


    candidates = list(map(lambda x: x[12:-14], candidates))
    hp.extend(candidates[0:4])
    attack.extend(candidates[4:8])
    defense.extend(candidates[8:12])

    final = []
    i1 = find_all_lines("<span class=\"advanced-tooltip\"><a href=\"/wiki/", html)[transformation]
    i2 = find_all_lines("<td colspan=\"2\"><center><a href=\"/wiki/", html)[transformation]
    final.append(string[i1])
    final.append(string[i2])

    final.append([hp,attack,defense])
    final.append(hero)
    final.append(typing)
    final.append(rarity)
    return  final


def get_char_information(name, title,transformation):
    # Assume these are lists from your database
    categories = get_all_categories()  # e.g., ["Super Saiyan", "Hybrid Saiyans", ...]
    link_skills = get_all_link_skills()  # e.g., ["Prepared for Battle", "Super Saiyan Roar", ...]
    temp = link_skills
    link_skills = list(link_skills.keys())

    # Get the character codes (HTML/text) from your function
    lin_code, cat_code, stats, hero, typing, rarity = search_char_info(name, title,transformation)

    # Lists to hold the categories and link skills the character actually has
    char_categories = []
    char_link_skills = []

    # Loop through categories
    for cat in categories:
        if cat_code.find(cat) > -1:
            char_categories.append(cat)

    # Loop through link skills
    for link in link_skills:
        if lin_code.find(link) > -1:
            char_link_skills.append(link)


    return char_link_skills, char_categories,stats, hero, typing, rarity




def delete_char(char_id):
    filename = "units.json"
    path = os.path.join(DB_PATH, filename)
    db = safe_load_json(path)

    if char_id not in db:
        return False

    # delete entry
    del db[char_id]

    # persist changes
    with open(path, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=4)

    return True


