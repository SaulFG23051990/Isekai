import json
import os
import random

# --- LOAD GAME DATA ---
with open("moves.json", "r", encoding="utf-8") as file:
    data = json.load(file)
classes = data["classes"]
with open("items.json", "r", encoding="utf-8") as file:
    item_data = json.load(file)
weapons = item_data.get("weapons", {})
armor = item_data.get("armor", {})
accessories = item_data.get("accessories", {})
materials = item_data.get("materials", {})
consumables= item_data.get("consumables", {})
with open("enemies.json", "r", encoding="utf-8") as file:
    enemy_data = json.load(file)
enemies = enemy_data["enemies"]
# --- 1. SAVE THE GAME ---
def save_game(player_data):
    save_name = input("Enter a name for your save file: ").strip()
    filename = save_name + "_save.json"

    with open(filename, "w") as file:
        json.dump(player_data, file, indent=4)

    print("Game saved as '" + save_name + "'!")
# --- 2. LOAD THE GAME ---
def load_game():
    all_files = os.listdir()
    print("\n--- Save Files ---")

    found_saves = False
    for filename in all_files:
        if filename.endswith("_save.json"):
            clean_name = filename.replace("_save.json", "")
            print("- " + clean_name)
            found_saves = True

    if not found_saves:
        print("No save files found.")
        return None

    choice = input("\nType the name of the save to load: ").strip()
    filename = choice + "_save.json"

    if os.path.exists(filename):
        with open(filename, "r") as file:
            loaded_data = json.load(file)
        print("Loaded '" + choice + "'!")
        return loaded_data
    else:
        print("Save file not found.")
        return None
# --- 3. STAT & LEVEL-UP HELPERS ---
def get_weapon_bonus(player_data):
    weapon_name = player_data.get("equipped_weapon")
    if weapon_name and weapon_name in weapons:
        return weapons[weapon_name]["damage_bonus"]
    return 0
def get_total_defense(player_data):
    total = player_data["defense"]
    armor_name = player_data.get("equipped_armor")

    if armor_name and armor_name in armor:
        total += armor[armor_name]["defense_bonus"]

    return total
def gain_exp(player_data, amount):
    player_data["exp"] += amount
    print("Gained " + str(amount) + " EXP!")
    player_class= player_data["class"]
    levels_gained = 0
    while player_data["exp"] >= player_data["level"] * 30:
        player_data["exp"] -= player_data["level"] * 30
        player_data["level"] += 1
        levels_gained +=1
    if levels_gained>0:
        if player_class == "Mage":
            player_data["max_hp"] += 16 * levels_gained
            player_data["max_mp"] += 20 * levels_gained
            player_data["strength"] += 1 * levels_gained
            player_data["intelligence"] += 5 * levels_gained
            player_data["defense"] += 1 * levels_gained
            player_data["speed"] += 2 * levels_gained
        elif player_class == "Hero":
            player_data["max_hp"] += 22 * levels_gained
            player_data["max_mp"] += 14 * levels_gained
            player_data["strength"] += 3 * levels_gained
            player_data["intelligence"] += 3 * levels_gained
            player_data["defense"] += 3 * levels_gained
            player_data["speed"] += 2 * levels_gained
        elif player_class == "Assassin":
            player_data["max_hp"] += 18 * levels_gained
            player_data["max_mp"] += 12 * levels_gained
            player_data["strength"] += 4 * levels_gained
            player_data["intelligence"] += 2 * levels_gained
            player_data["defense"] += 1 * levels_gained
            player_data["speed"] += 5 * levels_gained
        elif player_class == "Cleric":
            player_data["max_hp"] += 20 * levels_gained
            player_data["max_mp"] += 18 * levels_gained
            player_data["strength"] += 1 * levels_gained
            player_data["intelligence"] += 4 * levels_gained
            player_data["defense"] += 3 * levels_gained
            player_data["speed"] += 2 * levels_gained
        elif player_class == "Tamer":
            player_data["max_hp"] += 24 * levels_gained
            player_data["max_mp"] += 14 * levels_gained
            player_data["strength"] += 3 * levels_gained
            player_data["intelligence"] += 3 * levels_gained
            player_data["defense"] += 2 * levels_gained
            player_data["speed"] += 2 * levels_gained         
        player_data["hp"] = player_data["max_hp"]
        player_data["mp"] = player_data["max_mp"]

        print("\n*** LEVEL UP! You are now Level " +
              str(player_data["level"]) + "! ***")
        print("HP and MP fully restored, and your stats increased!")
# --- 4. SHOP SYSTEM ---
def open_shop(player_data):
    while True:
        print("\n--- Welcome to the Adventurer's Shop ---")
        print("Your Gold: " + str(player_data["gold"]))
        print("[1] Weapons  [2] Armor  [3] Accessories  [4] Potions  [5] Sell Materials  [6] Leave")
        choice = input("Choose an option: ")
        
        if choice in ["1", "2", "3"]:
            if choice == "1":
                category = weapons
                slot = "equipped_weapon"
            elif choice == "2":
                category = armor
                slot = "equipped_armor"
            else:
                category = accessories
                slot = "equipped_accessory"
                
            shop_items = []
            for name, item in category.items():
                if item["obtainable_from"]["shop"]:
                    if item.get("class_req", "Any") in [player_data["class"], "Any"]:
                        shop_items.append((name, item))
                        
            print("\n--- Available Gear ---")
            for idx, (name, item) in enumerate(shop_items, start=1):
                print("[" + str(idx) + "] " + name + " (Lv." + str(item["level_req"]) + ") - " + str(item["price"]) + " gold")
            print("[0] Back")
            
            buy = input("Pick a number to buy & equip: ")
            if buy.isdigit() and 1 <= int(buy) <= len(shop_items):
                name, item = shop_items[int(buy) - 1]
                if player_data["level"] < item["level_req"]:
                    print("You need to be Level " + str(item["level_req"]) + "!")
                elif player_data["gold"] < item["price"]:
                    print("Not enough gold!")
                else:
                    print("================================")
                    print("   DESCRIPTION   ")
                    print("================================")
                    print(item["description"])
                    print("================================")
                    print("   STATS   ")
                    print("================================")

                    for stat, value in item.items():
                        if stat.endswith("_bonus") and value > 0:
                            print(f"{stat.replace('_bonus', '').replace('_', ' ').capitalize()}: +{value}")

                    print("================================")

                    while True:
                        final_decision = input("Would you like to buy it? (y/n): ").strip().lower()

                        if final_decision == "y":
                            player_data["gold"] -= item["price"]
                            player_data[slot] = name
                            player_data["max_hp"] += item.get("health_bonus", 0)
                            player_data["hp"] += item.get("health_bonus", 0)
                            player_data["max_mp"] += item.get("mana_bonus", 0)
                            player_data["mp"] += item.get("mana_bonus", 0)
                            player_data["speed"] += item.get("speed_bonus", 0)

                            print("Bought and equipped " + name + "!")
                            break

                        elif final_decision == "n":
                            print("Purchase canceled.")
                            break

                        else:
                            print("Invalid response.")

        elif choice == "4":
            potion_list = []
            for name, item in consumables.items():
                if item["obtainable_from"]["shop"]:
                    potion_list.append((name, item))
                    
            print("\n--- Available Potions ---")
            for idx, (name, item) in enumerate(potion_list, start=1):
                print("[" + str(idx) + "] " + name + " (+" + str(item["heal_hp"]) + " HP / +" + str(item["heal_mp"]) + " MP) - " + str(item["price"]) + " gold")
            print("[0] Back")
            
            buy = input("Pick a potion number to buy: ")
            if buy.isdigit() and 1 <= int(buy) <= len(potion_list):
                name, item = potion_list[int(buy) - 1]
                if player_data["gold"] < item["price"]:
                    print("Not enough gold!")
                else:
                    player_data["gold"] -= item["price"]
                    player_data["inventory"].append(name)
                    print("Bought " + name + " and placed it in your bag!")
                    
        elif choice == "5":
            sellable = [i for i in player_data["inventory"] if i in materials]
            if not sellable:
                print("No monster materials in your bag to sell!")
            else:
                earned = 0
                for mat in sellable:
                    earned += materials[mat]["sell_price"]
                    player_data["inventory"].remove(mat)
                player_data["gold"] += earned
                print("Sold materials for " + str(earned) + " gold!")
                
        elif choice == "6":
            break
        else:
            print("Invalid choice.")
# --- 5. MOVE & COMBAT HELPERS ---
def get_available_moves(player_data):
    player_class = player_data["class"]
    player_level = player_data["level"]
    raw_moveset = classes[player_class]["moveset"]
    unlocked_moves = []

    if player_class == "Mage":
        for element, move_list in raw_moveset.items():
            for move in move_list:
                if player_level >= move["level_req"]:
                    move_copy = move.copy()
                    move_copy["element"] = element
                    unlocked_moves.append(move_copy)
    else:
        for move in raw_moveset:
            if player_level >= move["level_req"]:
                unlocked_moves.append(move)

    return unlocked_moves
def use_potion(player_data):
    # Find all potions currently in the player's inventory
    potions_in_bag = [item for item in player_data["inventory"] if item in consumables]
    
    if not potions_in_bag:
        print("You don't have any potions in your bag!")
        return False # Returns False so it doesn't waste their turn!
        
    print("\n--- Your Potions ---")
    for idx, p_name in enumerate(potions_in_bag, start=1):
        info = consumables[p_name]
        print("[" + str(idx) + "] " + p_name + " (+" + str(info["heal_hp"]) + " HP / +" + str(info["heal_mp"]) + " MP)")
    print("[0] Cancel")
    
    choice = input("Pick a potion to drink: ")
    if choice.isdigit() and 1 <= int(choice) <= len(potions_in_bag):
        chosen_potion = potions_in_bag[int(choice) - 1]
        info = consumables[chosen_potion]
        
        # Heal HP and MP (capped at max_hp and max_mp)
        player_data["hp"] = min(player_data["max_hp"], player_data["hp"] + info["heal_hp"])
        player_data["mp"] = min(player_data["max_mp"], player_data["mp"] + info["heal_mp"])
        
        # Remove the used potion from the bag
        player_data["inventory"].remove(chosen_potion)
        print("You drank " + chosen_potion + "! (HP: " + str(player_data["hp"]) + "/" + str(player_data["max_hp"]) + " | MP: " + str(player_data["mp"]) + "/" + str(player_data["max_mp"]) + ")")
        return True
        
    return False
def choose_attack(player_data):
    available_moves = get_available_moves(player_data)

    if not available_moves:
        print("You do not have any available moves.")
        return None, 0

    print("\n--- Your Moves (HP: " + str(player_data["hp"]) + "/" +
          str(player_data["max_hp"]) + " | MP: " +
          str(player_data["mp"]) + "/" + str(player_data["max_mp"]) + ") ---")

    # Organize Mage moves by element
    if player_data["class"] == "Mage":
        elements = {}

        for move in available_moves:
            element = move.get("element", "Other")

            if element not in elements:
                elements[element] = []

            elements[element].append(move)

        print("\n--- Select an Element ---")

        element_list = list(elements.keys())

        for index, element in enumerate(element_list, start=1):
            print("[" + str(index) + "] " + element)

        print("[0] Back")

        while True:
            choice = input("Choose an element: ")

            if choice == "0":
                return None, 0

            if choice.isdigit():
                element_num = int(choice) - 1

                if 0 <= element_num < len(element_list):
                    selected_element = element_list[element_num]
                    available_moves = elements[selected_element]
                    break

            print("Invalid element selection.")

    # Organize moves by level requirement
    grouped_moves = {}

    for move in available_moves:
        required_level = move.get("level_req", 1)

        if required_level not in grouped_moves:
            grouped_moves[required_level] = []

        grouped_moves[required_level].append(move)

    numbered_moves = []

    print("\n--- Available Moves ---")

    move_number = 1

    for level in sorted(grouped_moves):
        print("\n--- Level " + str(level) + " ---")

        for move in grouped_moves[level]:
            hp_cost = move.get("hp_cost", 0)

            line = ("[" + str(move_number) + "] " + move["name"] +
                    " | Dmg: " + str(move["damage"]) +
                    " | Mana: " + str(move["mana_cost"]))

            if hp_cost > 0:
                line += " | HP Cost: " + str(hp_cost)

            print(line)

            numbered_moves.append(move)
            move_number += 1

    print("[0] Back")

    while True:
        choice = input("Pick a move number: ")

        if choice == "0":
            return None, 0

        if choice.isdigit():
            move_num = int(choice) - 1

            if 0 <= move_num < len(numbered_moves):
                selected_move = numbered_moves[move_num]
                hp_cost = selected_move.get("hp_cost", 0)

                if player_data["mp"] < selected_move["mana_cost"]:
                    print("Not enough mana! You need " +
                          str(selected_move["mana_cost"]) + " MP.")

                elif player_data["hp"] <= hp_cost:
                    print("Not enough health to sacrifice! You need more "
                          "than " + str(hp_cost) + " HP.")

                else:
                    player_data["mp"] -= selected_move["mana_cost"]
                    player_data["hp"] -= hp_cost

                    if hp_cost > 0:
                        print("Sacrificed " + str(hp_cost) + " HP!")

                    final_damage = selected_move["damage"]

                    if final_damage > 0:
                        final_damage += get_weapon_bonus(player_data)

                        if selected_move.get("type") in [
                            "Magic",
                            "Area of Effect",
                            "Ultimate Magic",
                            "Lifesteal Magic"
                        ]:
                            final_damage += player_data["intelligence"]
                        else:
                            final_damage += player_data["strength"]

                    # Elemental affinity bonus
                    if (player_data["class"] == "Mage" and
                            selected_move.get("element") in
                            player_data["affinity"]):
                        final_damage = int(final_damage * 1.25)
                        print("Elemental Affinity bonus! (+25% damage)")

                    # Healing and lifesteal
                    heal = (selected_move.get("lifesteal", 0) +
                            selected_move.get("heal", 0))

                    if heal > 0:
                        player_data["hp"] = min(
                            player_data["max_hp"],
                            player_data["hp"] + heal
                        )

                        print("Restored " + str(heal) + " HP!")

                    return selected_move, final_damage

            else:
                print("Invalid move number.")

        else:
            print("Invalid move number.")
def spawn_enemy(player_data):
    valid_enemies = [name for name, info in enemies.items() if info["level"] <= player_data["level"]]
    if not valid_enemies:
        valid_enemies = list(enemies.keys())
        
    chosen_name = random.choice(valid_enemies)
    template = enemies[chosen_name]
    enemy_level = template["level"]
    
    scale = 1.0
    if player_data["level"] > 50:
        if random.randint(1, 2) == 1:
            chosen_name = "Ascended " + chosen_name
            enemy_level = player_data["level"]
            scale = 1 + (enemy_level - template["level"]) * 0.15

    unlocked_moves = [m for m in template["moveset"] if enemy_level >= m.get("level_req", 1)]
    
    return {
        "name": chosen_name,
        "level": enemy_level,
        "hp": int(template["stats"]["health"] * scale),
        "max_hp": int(template["stats"]["health"] * scale),
        "mp": int(template["stats"]["mana"] * scale),
        "defense": int(template["stats"]["defense"] * scale),
        "scale": scale, # Save scale so enemy attacks hit harder too!
        "moveset": unlocked_moves,
        "exp_reward": int(template["rewards"]["experience"] * scale),
        "gold_reward": int(template["rewards"]["gold"] * scale)
    }
def start_battle(player_data):
    enemy = spawn_enemy(player_data)
    base_name = enemy["name"].replace("Ascended ", "")
    if "discovered_enemies" not in player_data:
        player_data["discovered_enemies"] = []
    if base_name not in player_data["discovered_enemies"]:
        player_data["discovered_enemies"].append(base_name)
        print("New monster discovered! Check your Bestiary.")
    if enemy["level"] >= 30 and random.randint(1, 100) <= 25:
        boss_gear = []
        for gear_dict in [weapons, armor, accessories]:
            for g_name, g_info in gear_dict.items():
                if not g_info["obtainable_from"]["shop"] and g_info["obtainable_from"]["drop"]:
                    if g_info.get("class_req", "Any") in [player_data["class"], "Any"]:
                        boss_gear.append(g_name)
        if boss_gear:
            rare_drop = random.choice(boss_gear)
            player_data["inventory"].append(rare_drop)
            print("*** RARE BOSS DROP: You obtained " + rare_drop + "! ***")


    print("\n================================")
    print("A wild Lv." + str(enemy["level"]) + " " +
          enemy["name"] + " appeared!")
    print("================================")

    while player_data["hp"] > 0 and enemy["hp"] > 0:
        print("\n" + player_data["name"] + " HP: " +
              str(player_data["hp"]) + "/" + str(player_data["max_hp"]) +
              " | MP: " + str(player_data["mp"]) + "/" + str(player_data["max_mp"]) +
              " || " + enemy["name"] + " HP: " +
              str(enemy["hp"]) + "/" + str(enemy["max_hp"]))

        # --- PLAYER TURN ---
        while True:
            action = input("[1] Attack   [2] Drink Potion: ").strip()
            
            if action == "1":
                move, damage = choose_attack(player_data)

                if damage > 0:
                    actual_damage = max(1, damage - (enemy["defense"] // 2))
                    enemy["hp"] -= actual_damage
                    print("You used " + move["name"] + " and dealt " +
                          str(actual_damage) + " damage!")
                else:
                    print("You used " + move["name"] + "!")
                break # Ends player turn and moves to victory check / enemy turn

            elif action == "2":
                used = use_potion(player_data)
                if used:
                    break # Drinking a potion counts as your turn!
                # If 'used' is False (no potions or cancelled), the while loop asks again!

            else:
                print("Invalid choice. Please type 1 or 2.")

        # --- CHECK IF ENEMY IS DEFEATED ---
        if enemy["hp"] <= 0:
            print("\n*** You defeated " + enemy["name"] + "! ***")
            player_data["gold"] += enemy["gold_reward"]
            print("Looted " + str(enemy["gold_reward"]) + " gold!")
            
            for material_name, material_info in materials.items():
                if material_info["dropped_by"] == enemy["name"]:
                    player_data["inventory"].append(material_name)
                    print("Obtained drop: " + material_name + "!")

            gain_exp(player_data, enemy["exp_reward"])
            return

        # --- ENEMY TURN ---
        affordable = [
            move for move in enemy["moveset"]
            if enemy["mp"] >= move["mana_cost"]
        ]

        if not affordable:
            print(enemy["name"] + " has no mana for an attack!")
            continue

        enemy_move = random.choice(affordable)
        enemy["mp"] -= enemy_move["mana_cost"]

        if enemy_move["damage"] > 0:
            damage_taken = max(
                1,
                enemy_move["damage"] - (get_total_defense(player_data) // 2)
            )
            player_data["hp"] -= damage_taken
            print(enemy["name"] + " used " + enemy_move["name"] +
                  " for " + str(damage_taken) + " damage!")
        else:
            print(enemy["name"] + " used " + enemy_move["name"] + "!")

        enemy_heal = (enemy_move.get("lifesteal", 0) +
                      enemy_move.get("heal", 0))

        if enemy_heal > 0:
            enemy["hp"] = min(
                enemy["max_hp"],
                enemy["hp"] + enemy_heal
            )
            print(enemy["name"] + " recovered " +
                  str(enemy_heal) + " HP!")

    # --- PLAYER DEFEATED ---
    if player_data["hp"] <= 0:
        print("\nYou fainted! A passing priest revives you back at town...")
        player_data["hp"] = player_data["max_hp"]
        player_data["mp"] = player_data["max_mp"]
# --- 6. CHARACTER CREATION ---
def start_game():
    print("\n--- Welcome to the Goddess's Realm ---")
    name = input("What is your name, fortunate soul? ")
    available_classes = "/".join(classes.keys())

    while True:
        player_class = input(
            "Choose your class (" + available_classes + "): "
        ).capitalize()

        if player_class in classes:
            print("================================")
            print("   DESCRIPTION   ")
            print("================================")
            print(classes[player_class]["description"])
            print("================================")
            print("   CLASS STATS   ")
            print("================================")

            for stat, value in classes[player_class]["stats"].items():
                print(f"{stat.capitalize()}: {value}")
            print("================================")
            decision = input("Confirm this class? (y/n): ").strip().lower()

            if decision == "y":
                break
            elif decision == "n":
                print("Okay, pick a different class.")
            else:
                print("Invalid response.")
        else:
            print("Invalid class. Please choose from: " + available_classes)

    affinity =[]
    
    if player_class == "Mage":
        remaining_affinities = classes["Mage"]["available_affinities"].copy()
        while True:
            num_input = input("How many affinities do you have? (0-" + str(len(remaining_affinities)) + "): ").strip()
            if not num_input.isdigit():
                print("Invalid response. Please enter a number.")
                continue
            number_of_affinities = int(num_input)
            if number_of_affinities < 0 or number_of_affinities > len(remaining_affinities):
                print("Invalid response. Please enter (0-" + str(len(remaining_affinities)) + ").")
                continue
            elif number_of_affinities == 0:
                print("You walk the path of a non-elemental Mage!")
                break
            while len(affinity) < number_of_affinities:
                print("\nAvailable affinities: " + ", ".join(remaining_affinities))
                chosen_affinity = input("Choose affinity #" + str(len(affinity) + 1) + ": ").strip().capitalize()
                if chosen_affinity in remaining_affinities:
                    affinity.append(chosen_affinity)
                    remaining_affinities.remove(chosen_affinity)
                    print("You have been blessed with " + chosen_affinity + " affinity!")
                else:
                    print("Invalid affinity. Choose from: " + ", ".join(remaining_affinities))
            break
    base_stats = classes[player_class]["stats"]

    new_player = {
        "name": name,
        "class": player_class,
        "affinity": affinity,
        "level": 1,
        "exp": 0,
        "hp": base_stats["health"],
        "max_hp": base_stats["health"],
        "mp": base_stats["mana"],
        "max_mp": base_stats["mana"],
        "strength": base_stats["strength"],
        "intelligence": base_stats["intelligence"],
        "defense": base_stats["defense"],
        "speed": base_stats["speed"],
        "gold": 50,
        "equipped_weapon": None,
        "equipped_armor": None,
        "equipped_accessory": None,
        "inventory": []
    }

    return new_player
# --- 7. TOWN HUB & MAIN MENU ---
def open_compendium(player_data):
    while True:
        print("\n================================")
        print("   ADVENTURER'S COMPENDIUM      ")
        print("================================")
        print("[1] Skill Grimoire (Your Class Moveset)")
        print("[2] Monster Bestiary (Discovered Enemies)")
        print("[3] Back to Town")
        
        choice = input("Choose an index to view: ").strip()
        
        # --- 1. PLAYER SKILL GRIMOIRE ---
        if choice == "1":
            p_class = player_data["class"]
            raw_moveset = classes[p_class]["moveset"]

            print("\n=== " + p_class.upper() + " SKILL GRIMOIRE ===")

            if p_class == "Mage":
                elements = list(raw_moveset.keys())
                while True:
                    print("\n=== ELEMENTS ===")
                    for i, element in enumerate(elements):
                        print(str(i + 1) + ". " + element)
                    print("0. Go Back")
                    element_choice = input("\nChoose an element: ")
                    if element_choice == "0":
                        break
                    if element_choice.isdigit() and 1 <= int(element_choice) <= len(elements):
                        selected_element = elements[int(element_choice) - 1]
                        print("\n=== " + selected_element.upper() + " SPELLS ===")
                        
                        sorted_spells = sorted(
                            raw_moveset[selected_element], 
                            key=lambda move: (move["level_req"], move["name"])
                        )
                        
                        for move in sorted_spells:
                            status = "UNLOCKED" if player_data["level"] >= move["level_req"] else "LOCKED (Lv." + str(move["level_req"]) + ")"
                            print("\n* " + move["name"] + " - " + status)
                            print("  Type: " + move["type"] + " | Dmg: " + str(move["damage"]) + " | MP: " + str(move["mana_cost"]))
                            if move.get("hp_cost", 0) > 0:
                                print("  HP Cost: " + str(move["hp_cost"]))
                            if move.get("heal", 0) > 0 or move.get("lifesteal", 0) > 0:
                                print("  Heal/Lifesteal: " + str(move.get("heal", 0) + move.get("lifesteal", 0)) + " HP")
                            print("  Info: " + move.get("description", "No description."))
                            if "effect" in move:
                                print("  Effect: " + move["effect"])
                        input("\nPress Enter to return to elements.")
                    else:
                        print("Invalid choice.")
            else:
                sorted_moves = sorted(
                    raw_moveset, 
                    key=lambda move: (move["level_req"], move["name"])
                )
                
                for move in sorted_moves:
                    status = "UNLOCKED" if player_data["level"] >= move["level_req"] else "LOCKED (Lv." + str(move["level_req"]) + ")"
                    print("\n* " + move["name"] + " - " + status)
                    print("  Type: " + move["type"] + " | Dmg: " + str(move["damage"]) + " | MP: " + str(move["mana_cost"]))
                    if move.get("hp_cost", 0) > 0:
                        print("  HP Cost: " + str(move["hp_cost"]))
                    if move.get("heal", 0) > 0 or move.get("lifesteal", 0) > 0:
                        print("  Heal/Lifesteal: " + str(move.get("heal", 0) + move.get("lifesteal", 0)) + " HP")
                    print("  Info: " + move.get("description", "No description."))
                    if "effect" in move:
                        print("  Effect: " + move["effect"])
                    
        # --- 2. MONSTER BESTIARY ---
        elif choice == "2":
            discovered = player_data.get("discovered_enemies", [])
            all_enemy_names = sorted(enemies.keys(), key=lambda name: (enemies[name]["level"], name))
            
            print("\n=== MONSTER BESTIARY (" + str(len(discovered)) + "/" + str(len(all_enemy_names)) + " Discovered) ===")
            for idx, name in enumerate(all_enemy_names, start=1):
                if name in discovered:
                    print("[" + str(idx) + "] " + name + " (Lv." + str(enemies[name]["level"]) + " - " + enemies[name]["tier"] + ")")
                else:
                    print("[" + str(idx) + "] ??? (Undiscovered)")
            print("[0] Back")
            
            pick = input("\nEnter a number to inspect a monster: ").strip()
            if pick.isdigit() and 1 <= int(pick) <= len(all_enemy_names):
                target_name = all_enemy_names[int(pick) - 1]
                
                if target_name not in discovered:
                    print("You haven't encountered this monster yet! Go hunting to unlock its entry.")
                else:
                    info = enemies[target_name]
                    stats = info["stats"]
                    print("\n--- " + target_name.upper() + " (" + info["tier"] + " | Lv." + str(info["level"]) + ") ---")
                    print(info["description"])
                    print("Stats -> HP: " + str(stats["health"]) + " | MP: " + str(stats["mana"]) + " | STR: " + str(stats["strength"]) + " | DEF: " + str(stats["defense"]) + " | SPD: " + str(stats["speed"]))
                    print("Rewards -> " + str(info["rewards"]["experience"]) + " EXP | " + str(info["rewards"]["gold"]) + " Gold")
                    print("Known Moves:")
                    for m in info["moveset"]:
                        if info["level"] >= m.get("level_req", 1):
                            print("  - " + m["name"] + " (Dmg: " + str(m["damage"]) + " | MP: " + str(m["mana_cost"]) + "): " + m.get("description", ""))
                            
        elif choice == "3":
            break
def town_hub(player_data):
    while True:
        needed_xp = player_data["level"]*30
        print("\n================================")
        print("   STARTER TOWN: GUILD HUB      ")
        print("================================")
        print(player_data["name"] + " | Lv." + str(player_data["level"]) + " " + player_data["class"] + " | XP: " + str(player_data["exp"]) + "/" + str(needed_xp))
        print("HP: " + str(player_data["hp"]) + "/" + str(player_data["max_hp"]) + " | MP: " + str(player_data["mp"]) + "/" + str(player_data["max_mp"]) + " | Gold: " + str(player_data["gold"]))
        print("[1] Hunt Monsters  [2] Visit Shop  [3] Rest at Inn (15g)  [4] Gear & Bag  [5] Compendium  [6] Save Game  [7] Quit")

        action = input("Choose an action: ")

        if action == "1":
            start_battle(player_data)

        elif action == "2":
            open_shop(player_data)

        elif action == "3":
            if player_data["gold"] >= 15:
                player_data["gold"] -= 15
                player_data["hp"] = player_data["max_hp"]
                player_data["mp"] = player_data["max_mp"]
                print("You rested at the Inn. HP and MP fully restored!")
            else:
                print("Not enough gold! You need 15 gold.")

        elif action == "4":
            print("\n--- Equipped Gear ---")
            print("Weapon: " + str(player_data.get("equipped_weapon")))
            print("Armor: " + str(player_data.get("equipped_armor")))
            print("Accessory: " +
                  str(player_data.get("equipped_accessory")))
            print("Bag: " + str(player_data["inventory"]))
        elif action == "5":
            open_compendium(player_data)
        elif action == "6":
            save_game(player_data)
        elif action == "7":
            print("Safe travels, adventurer!")
            break
def main_menu():
    print("================================")
    print("   ISEKAI ADVENTURE: TEXT RPG   ")
    print("================================")

    while True:
        choice = input("[1] New Game  [2] Continue: ")

        if choice == "1":
            player = start_game()
            return player

        elif choice == "2":
            player = load_game()
            if player is not None:
                return player

        else:
            print("Invalid response.")
# --- RUN THE GAME ---
if __name__ == "__main__":
    player = main_menu()
    print("\nYour adventure begins, " + player["name"] +
          " the Level " + str(player["level"]) + " " +
          player["class"] + "!")
    town_hub(player)
