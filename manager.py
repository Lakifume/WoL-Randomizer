from helper import *
from glob import glob
from pathlib import Path
from xml.dom import minidom
from xml.etree import cElementTree

import json
import shutil
import random
import subprocess

#hash.load_labels("ParamLabels.csv")

def init():
    global use_event_data
    use_event_data = os.path.isdir(r"Data/Event")
    global std_spirit_list
    std_spirit_list = []
    global smn_spirit_list
    smn_spirit_list = []
    global chest_item_list
    chest_item_list = hash_var([
        "sp_500",
        "sp_1000",
        "sp_2000",
        "sp_3000",
        "sp_5000",
        "skill_5",
        "skill_10",
        "skill_25",
        "skill_50",
        "energy_s_1",
        "energy_s_2",
        "energy_s_3",
        "energy_s_5",
        "energy_s_10",
        "energy_m_1",
        "energy_m_2",
        "energy_m_3",
        "energy_m_5",
        "energy_l_1",
        "energy_l_2",
        "energy_l_3"
    ])
    global rank_to_intensity
    rank_to_intensity = hash_var({
        "normal": 1250,
        "hope"  : 1650,
        "ace"   : 3750,
        "legend": 6250
    })
    global rank_list
    rank_list = list(rank_to_intensity)
    global boss_to_properties
    boss_to_properties = hash_var({
        "ui_chara_lioleus"  : ("rathian"       ,""                , 1),
        "ui_chara_koopag"   : ("bowser"        ,"spirit_koopag"   , 1),
        "ui_chara_galleom"  : ("galleom"       ,""                , 1),
        "ui_chara_ganonboss": ("ganon_ocarina" ,""                , 2),
        "ui_chara_marx"     : ("marx"          ,""                , 2),
        "ui_chara_dracula"  : ("vampire"       ,"spirit_dracula02", 2)
    })
    global map_spot_to_boss
    map_spot_to_boss = {val[0]: key for key, val in boss_to_properties.items()}
    global spirit_to_boss
    spirit_to_boss = hash_var({
        "rathian"          : "ui_chara_lioleus",
        "giga_bawser"      : "ui_chara_koopag",
        "galleom"          : "ui_chara_galleom",
        "ganon_ocarina"    : "ui_chara_ganonboss",
        "marx"             : "ui_chara_marx",
        "marx_soul"        : "ui_chara_marx",
        "vampire"          : "ui_chara_dracula",
        "vampire_seondform": "ui_chara_dracula"
    })
    global boss_list
    boss_list = hash_var([
        ["giga_bawser"],
        ["galleom"],
        ["rathian"],
        ["marx"],
        ["ganon_ocarina"],
        ["vampire_seondform"],
        ["master_hand"],
        ["master_hand_final_weak",   "master_hand_final_weak_light",   "master_hand_final_weak_dark"],
        ["master_hand_final_strong", "master_hand_final_strong_light", "master_hand_final_strong_dark"],
        ["crazy_hand_a"],
        ["crazy_hand"],
        ["crazy_hand_c"],
        ["crazy_hand_final_weak",   "crazy_hand_final_weak_light",   "crazy_hand_final_weak_dark"],
        ["crazy_hand_final_strong", "crazy_hand_final_strong_light", "crazy_hand_final_strong_dark"],
        ["kiila", "kiila_1st"],
        ["kiila_twilight"],
        ["darz",  "darz_1st"],
        ["darz_twilight"],
        ["final_stage3"]
    ])
    global master_to_properties
    master_to_properties = hash_var({
        "funky_kong"       : (b"shop_funky_kong"                 , b"light", []            ),
        "beedle"           : (b"shop_beedle"                     , b"light", [791]         ),
        "anna"             : (b"shop_anna"                       , b"light", [790]         ),
        "timmy_and_tommy"  : (b"shop_timmy_and_tommy"            , b"light", [789]         ),
        "sheldon"          : (b"shop_sheldon"                    , b"light", [806]         ),
        "toadett"          : (b"search_item_toadett"             , b"light", [793]         ),
        "linebeck"         : (b"search_item_linebeck"            , b"light", [802]         ),
        "captain_charlie"  : (b"search_item_captain_charlie"     , b"light", [810]         ),
        "honey_queen"      : (b"training_skill_honey_queen"      , b"light", [797]         ),
        "darunia"          : (b"training_skill_darunia"          , b"light", [798]         ),
        "peppy_hare"       : (b"training_skill_peppy_hare"       , b"light", [804]         ),
        "slowpoke"         : (b"training_skill_slowpoke"         , b"light", [800]         ),
        "ryoma"            : (b"training_skill_ryoma"            , b"light", [799]         ),
        "dyntos"           : (b"training_skill_dyntos"           , b"light", [803]         ),
        "kat_and_ana"      : (b"training_skill_kat_and_ana"      , b"light", [805]         ),
        "copper_and_booker": (b"training_skill_copper_and_booker", b"light", [792]         ),
        "wii_balance_board": (b"training_skill_wii_balance_board", b"light", [796]         ),
        "doc_louis"        : (b"training_level_doc_louis"        , b"light", [795]         ),
        "riki"             : (b"training_skill_riki"             , b"light", [801]         ),
        "zangief"          : (b"training_skill_zangief"          , b"light", [17, 148, 254]),
        "capn_cuttlefish"  : (b"training_skill_capn_cuttlefish"  , b"light", [794]         ),
        "kraid"            : (b"training_skill_kraid"            , b"dark" , [222]         ),
        "dr_stewart"       : (b"training_skill_dr_stewart"       , b"dark" , [198]         ),
        "gravity_man"      : (b"training_skill_gravity_man"      , b"dark" , [199]         )
    })
    global activity_to_master
    activity_to_master = {hash(f"spot_build_type_{val[0].decode()}"): key for key, val in master_to_properties.items()}
    global all_replacement
    all_replacement = {}
    global all_replacement_invert
    all_replacement_invert = {}
    global spirit_to_index
    spirit_to_index = {}
    global spirit_to_rank
    spirit_to_rank = {}
    global spirit_to_power
    spirit_to_power = {}
    global spirit_to_type
    spirit_to_type = {}
    global spirit_to_color
    spirit_to_color = {}
    global spirit_override
    spirit_override = {}
    global spirit_logic
    spirit_logic = hash_var({
        "bomberman": {
            b"spirit": [
                "cammy",
                "diggernaut",
                "eggplant_wizard",
                "zebesian",
                "medeus",
                "squawks",
                "daruk",
                "james_mccloud",
                "volcanion",
                "metroid",
                "prince_peasley"
            ],
            b"area": b"none",
            b"lock": "none"
        },
        "megaman_exe": {
            b"spirit": [
                "sigma"
            ],
            b"area": b"base",
            b"lock": "none"
        },
        "reese_and_cyrus": {
            b"spirit": [
                "yellow_wollywog",
                "kid",
                "the_boss",
                "pak_e_derm",
                "viruses",
                "camilla"
            ],
            b"area": b"none",
            b"lock": "none"
        },
        "ho_oh": {
            b"spirit": [],
            b"area": b"none",
            b"lock": "none"
        },
        "viridi": {
            b"spirit": [
                "centurion",
                "odyssey",
                "pegasus_sisters",
                "super_star",
                "revali",
                "chao",
                "tiki",
                "mallow",
                "spirit_who_loves_surprises",
                "hewdraw"
            ],
            b"area": b"star",
            b"lock": "bomberman"
        },
        "kappn": {
            b"spirit": [
                "balloon_fish",
                "mermaid",
                "star_rod"
            ],
            b"area": b"world_tour",
            b"lock": "none"
        },
        "pico": {
            b"spirit": [
                "nico_fire",
                "mach_rider",
                "motocrosser",
                "gyrowing",
                "jack_levin",
                "mighty_gazelle"
            ],
            b"area": b"none",
            b"lock": "none"
        },
        "kappn_ww": {
            b"spirit": [],
            b"area": b"none",
            b"lock": "none"
        },
        "alfonzo": {
            b"spirit": [
                "phantom",
                "mouser",
                "dk_jumbo",
                "guts_man",
                "nibbles",
                "cammy",
                "diggernaut",
                "eggplant_wizard",
                "zebesian"
            ],
            b"area": b"none",
            b"lock": "none"
        },
        "slippy_toad": {
            b"spirit": [
                "jody_summer",
                "trace",
                "galaxy_man",
                "starmen",
                "wolfen",
                "starship_mario",
                "winged_aparoid",
                "luma",
                "magolor",
                "geno"
            ],
            b"area": b"none",
            b"lock": "none"
        },
        "lapras": {
            b"spirit": [
                "fishmen",
                "alolan_exeggutor",
                "emperor_bulblax",
                "cream_and_cheese",
                "ryota_hayami",
                "shantae",
                "tapu_koko",
                "rick",
                "alfonzo",
                "old_man_lobber"
            ],
            b"area": b"woods",
            b"lock": "none"
        },
        "none": {
            b"spirit": [],
            b"area": b"none",
            b"lock": "none"
        }
    })
    global fighter_to_dlc
    fighter_to_dlc = hash_var({
        "jack_phantom_thief": [
            "jack_phantom_thieves",
            "jack_igor",
            "jack_caroline_justine",
            "jack_morgana",
            "jack_ryuji_sakamoto",
            "jack_anne_takamaki",
            "jack_yusuke_kitagawa",
            "jack_makoto_niijima",
            "jack_futaba_sakura",
            "jack_haru_okumura",
            "jack_goro_akechi"
        ],
        "brave_11": [
            "brave_group",
            "brave_cetacea",
            "brave_slime",
            "brave_king_slime",
            "brave_dracky",
            "brave_golem",
            "brave_baby_panther",
            "brave_killer_panther",
            "brave_liquid_metal"
        ],
        "buddy": [
            "buddy_tooty",
            "buddy_bottles",
            "buddy_mumbo_jumbo",
            "buddy_jinjo",
            "buddy_jinjonator",
            "buddy_jigsaw_piece",
            "buddy_gruntilda",
            "buddy_buzzbomb"
        ],
        "dolly": [
            "dolly_andy_bogard",
            "dolly_joe_higashi",
            "dolly_kim_kaphwan",
            "dolly_geese_howard",
            "dolly_ryo_sakazaki",
            "dolly_kyo_kusanagi",
            "dolly_iori_yagami",
            "dolly_haohmaru",
            "dolly_nakoruru",
            "dolly_athena_asamiya",
            "dolly_ralf_and_clark"
        ],
        "master_1": [
            "master_edelgard_1",
            "master_edelgard_2",
            "master_dimitri_1",
            "master_dimitri_2",
            "master_claude_1",
            "master_claude_2",
            "master_sothis",
            "master_rhea",
            "master_seteth",
            "master_dorothea",
            "master_ingrid",
            "master_hilda"
        ],
        "tantan_minmin": [
            "tantan_mastermummy",
            "tantan_mechanica",
            "tantan_byte_barq",
            "tantan_kidcobra",
            "tantan_helix",
            "tantan_maxbrass"
        ],
        "pickel_steve": [
            "pickel_zombie",
            "pickel_creeper",
            "pickel_skeleton",
            "pickel_slime",
            "pickel_enderman",
            "pickel_irongolem_villager",
            "pickel_ghast",
            "pickel_piglin",
            "pickel_enderdragon"
        ],
        "edge_sephiroth": [
            "edge_tifa",
            "edge_barret",
            "edge_aerith",
            "edge_red_xiii",
            "edge_cid",
            "edge_cait_sith",
            "edge_yuffie",
            "edge_vincent",
            "edge_turks_rufus",
            "edge_bahamut_zero",
            "edge_chocobo_moogle",
            "edge_shiva",
            "edge_ifrit"
        ],
        "element_homura": [
            "element_rex_2",
            "element_lora",
            "element_amalthus",
            "element_shin",
            "element_metsu",
            "element_puneuma"
        ],
        "element_hikari": [
            "element_rex_2",
            "element_lora",
            "element_amalthus",
            "element_shin",
            "element_metsu",
            "element_puneuma"
        ],
        "demon_kazuya_mishima_00": [
            "demon_heihachi_mishima",
            "demon_jin_kazama",
            "demon_devil_jin",
            "demon_kuma_panda",
            "demon_nina_williams",
            "demon_king_armor_king",
            "demon_ling_xiaoyu",
            "demon_paul_law",
            "demon_yoshimitsu",
            "demon_jack7",
            "demon_asuka_kazama"
        ],
        "trail_sora": [
            "trail_riku",
            "trail_kairi",
            "trail_roxas",
            "trail_axel",
            "trail_xion",
            "trail_terra",
            "trail_ventus",
            "trail_aqua"
        ]
    })
    global fighter_to_spot
    fighter_to_spot = hash_var({
        "piranha_plant":           (b"light"               , "spot00210"),
        "jack_phantom_thief":      (b"sub_006_base"        , "spot00013"),
        "brave_11":                (b"sub_002_woods"       , "spot00137"),
        "buddy":                   (b"light"               , "spot00183"),
        "dolly":                   (b"light"               , "spot07754"),
        "master_1":                (b"sub_014_dark_ganon"  , "spot00306"),
        "tantan_minmin":           (b"sub_007_power_plant" , "spot00031"),
        "pickel_steve":            (b"dark"                , "spot00025"),
        "edge_sephiroth":          (b"sub_013_dark_marx"   , "spot00063"),
        "element_homura":          (b"light"               , "spot07782"),
        "demon_kazuya_mishima_00": (b"sub_015_dark_dracula", "spot00131"),
        "trail_sora":              (b"light"               , "spot00159")
    })

def load_param():
    global game_param
    game_param = {}
    #Apply event params on top if found
    for folder in [r"Data/Param"] + ([r"Data/Event/Param"] if use_event_data else []):
        for file in os.listdir(folder):
            file_name = os.path.splitext(file)[0]
            game_param[file_name] = param(fr"{folder}/{file}")

def load_text():
    global game_text
    game_text = {}
    #Initially populate with event text data if any
    if use_event_data:
        for file in os.listdir(r"Data/Event/Message"):
            file_name = os.path.splitext(file)[0]
            game_text[file_name] = cElementTree.parse(fr"Data/Event/Message/{file}").getroot()

def load_json():
    global mod_data
    mod_data = {}
    #Load all jsons into one dictionary
    for file_path in glob(r"Data/Json/*.json"):
        file_name = os.path.split(os.path.splitext(file_path)[0])[-1]
        with open(file_path, "r", encoding="utf8") as file_reader:
            mod_data[file_name] = json.load(file_reader)
    #Gather new spirit entries from the directory
    temp_dict = {}
    for file_path in glob(r"Data/Json/NewSpirit/*.json"):
        file_name = os.path.split(os.path.splitext(file_path)[0])[-1]
        with open(file_path, "r", encoding="utf8") as file_reader:
            temp_dict[file_name] = json.load(file_reader)
    #Merge new spirits with the custom ones by ordering them based on the sort order hint
    mod_data["CustomSpirit"].update(dict(sorted(temp_dict.items(), key=lambda item: item[1].get("sort_order_hint", 0))))
    #Encode fields that shouldn't be hashed later
    for key, val in mod_data["CustomSpirit"].items():
        val["display_name"]  = val["display_name"].encode()
        val["spirit_string"] = key.encode()
        val.pop("sort_order_hint", None)
    #Append all new battles to the existing ones
    for file_path in glob(r"Data/Json/NewBattle/*.json"):
        file_name = os.path.split(os.path.splitext(file_path)[0])[-1]
        with open(file_path, "r", encoding="utf8") as file_reader:
            mod_data["CustomBattle"][file_name] = json.load(file_reader)
    #Store all new behavior entries in one dict
    mod_data["CustomCPU"] = {}
    for file_path in glob(r"Data/Json/NewCPU/*.json"):
        file_name = os.path.split(os.path.splitext(file_path)[0])[-1]
        with open(file_path, "r", encoding="utf8") as file_reader:
            mod_data["CustomCPU"][file_name] = json.load(file_reader)
    #Open text files for skin mods
    mod_data["Skin"] = {}
    for file in os.listdir(r"Data/Mod"):
        file_name = os.path.splitext(file)[0]
        with open(fr"Data/Mod/{file}", "r", encoding="utf8") as file_reader:
            character = f"ui_chara_{file_name}"
            mod_data["Skin"][character] = []
            for line in file_reader.readlines():
                mod_data["Skin"][character].append(int(line[1:].strip()))
    #Convert mod data to a param-type container
    mod_data = param_var(mod_data)
    #Store param path info in a separate variable
    global file_to_path
    with open(r"Data/file_to_path.json", "r", encoding="utf8") as file_reader:
        file_to_path = json.load(file_reader)

def apply_default_tweaks():
    #FIGHTER BATTLE
    #Some fighter battles are incomplete and need to be fixed
    #Battle data
    for entry in game_param["ui_spirits_battle_db"]["battle_data_tbl"]:
        id = entry["battle_id"].value
        if buffer := get_struct_value(mod_data["FighterBattle"], id):
            merge_structs(entry, buffer)
            entry["stage_type"].value    = "final_stage"
            entry["item_table"].value    = "normal"
            entry["item_level"].value    = "no_item"
            entry["hint1_visible"].value = False
            entry["hint2_visible"].value = False
            entry["hint3_visible"].value = False
    #Enemy data
    for entry in game_param["ui_spirits_battle_db"]["fighter_data_tbl"]:
        id = entry["battle_id"].value
        if buffer := get_struct_value(mod_data["FighterBattle"], id):
            merge_structs(entry, buffer)
            entry["fly_rate"].value            = 1.0
            entry["enable_charge_final"].value = True
            entry["spirit_name"].value         = "none"
            entry["ability1"].value            = "none"
            entry["ability2"].value            = "none"
            entry["ability3"].value            = "none"
    #CUSTOM SPIRIT
    #Import custom spirit data
    existing_spirits = []
    for entry in game_param["ui_spirit_db"]["db_root"]:
        id = entry["ui_spirit_id"].value
        if buffer := get_struct_value(mod_data["CustomSpirit"], id):
            existing_spirits.append(id)
            merge_structs(entry, buffer)
            patch_text_entry("msg_spirits", f"spi_{buffer["spirit_string"].value}", buffer["display_name"].value)
            update_appear_condition(entry)
            change_directory_id(entry["directory_id"].value, buffer["spirit_slot"].value)
            fix_spirit_stand_pos(id,  buffer["center_x"].value,      buffer["center_y"].value)
            fix_spirit_effect_pos(id, buffer["similar_shape"].value, buffer["effect_offset_x"].value, buffer["effect_offset_y"].value)
        #Make added spirit fights rematchable and non-enhanceable
        if get_struct_value(mod_data["CustomBattle"], id):
            entry["evolve_src"].value        = "0"
            entry["is_board_appear"].value   = True
            entry["is_rematch_target"].value = True
    #If spirit doesn't exist then create it
    for key, val in mod_data["CustomSpirit"]:
        if not key in existing_spirits:
            add_new_spirit(key)
    #CUSTOM BATTLE
    #Import custom battle data
    import_battle_list(mod_data["CustomBattle"])
    #Add battles for DLC overrides
    for entry in game_param["ui_spirit_db"]["db_root"]:
        id = entry["ui_spirit_id"].value
        if buffer := get_struct_value(mod_data["BattleDLC"], id):
            merge_structs(entry, buffer)
    #
    current_param = game_param["ui_spirits_battle_db"]["battle_data_tbl"]
    new_list = list(current_param)
    for entry in current_param:
        id = entry["battle_id"].value
        if buffer := get_struct_value(mod_data["BattleDLC"], id):
            new_entry = entry.clone()
            new_entry["battle_id"].value = buffer["replace_battle_id"].value
            new_list.append(new_entry)
    current_param.set_list(new_list)
    #
    current_param = game_param["ui_spirits_battle_db"]["fighter_data_tbl"]
    new_list = list(current_param)
    for entry in current_param:
        id = entry["battle_id"].value
        if buffer := get_struct_value(mod_data["BattleDLC"], id):
            new_entry = entry.clone()
            new_entry["battle_id"].value = buffer["replace_battle_id"].value
            new_list.append(new_entry)
    current_param.set_list(new_list)
    #
    import_battle_list(mod_data["BattleTweak"])
    #CPU personality
    new_list = list(game_param["personality_param"]["cp_personality"])
    for key, val in mod_data["CustomCPU"]:
        new_entry = game_param["personality_param"]["cp_personality"][0].clone()
        new_entry["name"].value = key
        merge_structs(new_entry, val)
        new_list.append(new_entry)
    game_param["personality_param"]["cp_personality"].set_list(new_list)
    #SKIN
    #Adapt the skin colors used in spirit battle to the user's mods
    for entry in game_param["ui_spirits_battle_db"]["fighter_data_tbl"]:
        id = entry["battle_id"].value
        fighter = entry["fighter_kind"].value
        if (buffer := get_struct_value(mod_data["Skin"], fighter)) and not get_struct_value(mod_data["FighterBattle"], id):
            entry["color"].value = buffer[entry["color"].value].value
    #MISC
    #Decrease downtime and slightly increase health on the true final boss so that it isn't easier than the standalone versions
    for boss in ["kiila", "darz"]:
        game_param[f"{boss}-duet_param"]["max_hp"]["value_level_min"].value        = 450
        game_param[f"{boss}-duet_param"]["max_hp"]["value_level_max"].value        = 1050
        game_param[f"{boss}-duet_param"]["wait_time_min"]["value_level_min"].value = 150
        game_param[f"{boss}-duet_param"]["wait_time_min"]["value_level_max"].value = 100
        game_param[f"{boss}-duet_param"]["wait_time_max"]["value_level_min"].value = 220
        game_param[f"{boss}-duet_param"]["wait_time_max"]["value_level_max"].value = 180
    #Add events for player jump up
    new_list = list(game_param["spirits_battle_event"]["powerup_param"])
    for index in range(3):
        new_list.append(new_list[0].clone())
        new_list[-1]["label"].value            = f"player_jump_up_{"lms"[index]}"
        new_list[-1]["is_player_target"].value = True
        new_list[-1]["is_enemy_target"].value  = False
        new_list[-1]["power_type"].value       = "jump"
        new_list[-1]["value"].value            = new_list[index+9]["value"].value
    game_param["spirits_battle_event"]["powerup_param"].set_list(new_list)
    #Add an event for player 300 damage
    new_entry = game_param["spirits_battle_event"]["damage_param"][0].clone()
    new_entry["label"].value            = "player_xl"
    new_entry["is_player_target"].value = True
    new_entry["is_enemy_target"].value  = False
    new_entry["value"].value            = 300
    param_list_append(game_param["spirits_battle_event"]["damage_param"], new_entry)
    #Add an event for player 300 heal
    new_entry = game_param["spirits_battle_event"]["heal_param"][0].clone()
    new_entry["label"].value            = "player_xl"
    new_entry["is_player_target"].value = True
    new_entry["is_enemy_target"].value  = False
    new_entry["value"].value            = 300
    param_list_append(game_param["spirits_battle_event"]["heal_param"], new_entry)
    #Fix the deceptive description for low brow away up
    patch_text_entry("msg_name", "nam_spirits_rule_launch_down",                 "Increased knockback")
    patch_text_entry("msg_name", "nam_spirits_hint_rule_browawayup_down_all",    "• All fighters have increased knockback")
    patch_text_entry("msg_name", "nam_spirits_hint_rule_browawayup_down_enemy",  "• The enemy has increased knockback")
    patch_text_entry("msg_name", "nam_spirits_hint_rule_browawayup_down_player", "• You have increased knockback")
    #Add text to some of the missing events
    patch_text_entry("msg_name", "nam_spirits_hint_rule_charge_max_all",         "• Everyone will get a Final Smash")
    patch_text_entry("msg_name", "nam_spirits_hint_rule_powerup_jump_up_player", "• You have increased jump power")
    patch_text_entry("msg_name", "nam_spirits_hint_rule_gravity_down_player",    "• You are less affected by gravity")
    patch_text_entry("msg_name", "nam_spirits_hint_rule_speed_wild_player",      "• You are very fast and can't stop quickly")
    patch_text_entry("msg_name", "nam_spirits_hint_rule_sleep_player",           "• You are sleepy")
    patch_text_entry("msg_name", "nam_spirits_hint_rule_dark",                   "• The stage is shrouded in darkness")
    patch_text_entry("msg_name", "nam_spirits_rule_dark",                        "Dark Shift")

def add_new_spirit(spirit):
    has_battle = bool(get_struct_value(mod_data["CustomBattle"], spirit))
    #Only allow the spirit to use a middle slot if event spirits are in
    max_directory_id = 0
    for entry in game_param["ui_spirit_db"]["db_root"]:
        if entry["directory_id"].value > max_directory_id:
            max_directory_id = entry["directory_id"].value
    max_directory_id = max(max_directory_id, 1528) + 1
    current_slot = mod_data["CustomSpirit"][spirit]["spirit_slot"].value
    directory_id = current_slot if use_event_data and current_slot >= 0 else max_directory_id
    #Append spirit entry
    new_entry = game_param["ui_spirit_db"]["db_root"][0].clone()
    param_list_append(game_param["ui_spirit_db"]["db_root"], new_entry)
    merge_structs(new_entry, mod_data["CustomSpirit"][spirit])
    new_entry["ui_spirit_id"].value      = spirit
    new_entry["name_id"].value           = mod_data["CustomSpirit"][spirit]["spirit_string"].value
    new_entry["save_no"].value           = max_directory_id - 1
    new_entry["directory_id"].value      = max_directory_id
    new_entry["is_board_appear"].value   = has_battle
    new_entry["is_rematch_target"].value = has_battle
    update_appear_condition(new_entry)
    change_directory_id(max_directory_id, directory_id)
    #Append layout entry
    new_entry = game_param["ui_spirit_layout_db"]["db_root"][0].clone()
    param_list_append(game_param["ui_spirit_layout_db"]["db_root"], new_entry)
    new_entry["ui_spirit_layout_id"].value = spirit
    fix_spirit_stand_pos(spirit,  mod_data["CustomSpirit"][spirit]["center_x"].value,      mod_data["CustomSpirit"][spirit]["center_y"].value)
    fix_spirit_effect_pos(spirit, mod_data["CustomSpirit"][spirit]["similar_shape"].value, mod_data["CustomSpirit"][spirit]["effect_offset_x"].value, mod_data["CustomSpirit"][spirit]["effect_offset_y"].value)
    #Append battle entry
    new_entry = game_param["ui_spirits_battle_db"]["battle_data_tbl"][0].clone()
    param_list_append(game_param["ui_spirits_battle_db"]["battle_data_tbl"], new_entry)
    new_entry["battle_id"].value = spirit
    #Append enemy entry
    new_entry = game_param["ui_spirits_battle_db"]["fighter_data_tbl"][0].clone()
    param_list_append(game_param["ui_spirits_battle_db"]["fighter_data_tbl"], new_entry)
    new_entry["battle_id"].value = spirit
    #Append text entry
    patch_text_entry("msg_spirits", f"spi_{mod_data["CustomSpirit"][spirit]["spirit_string"].value}", mod_data["CustomSpirit"][spirit]["display_name"].value)

def change_directory_id(old_slot, new_slot):
    if old_slot == new_slot:
        return
    #Change slot id and shift the value for all other spirits in between
    for entry in game_param["ui_spirit_db"]["db_root"]:
        if entry["directory_id"].value == old_slot:
            entry["directory_id"].value = new_slot
            continue
        if new_slot < old_slot:
            if new_slot <= entry["directory_id"].value < old_slot:
                entry["directory_id"].value += 1
        if new_slot > old_slot:
            if new_slot >= entry["directory_id"].value > old_slot:
                entry["directory_id"].value -= 1
    #Do it in the mod data too
    for key, val in mod_data["CustomSpirit"]:
        if new_slot < old_slot:
            if new_slot <= val["spirit_slot"].value < old_slot:
                val["spirit_slot"].value += 1
        if new_slot > old_slot:
            if new_slot >= val["spirit_slot"].value > old_slot:
                val["spirit_slot"].value -= 1

def fix_spirit_stand_pos(spirit, center_x, center_y):
    #Adjust the center point of a spirit image based on chosen image coordinates
    with open(fr"Data/Texture/spirits_0_{mod_data["CustomSpirit"][spirit]["spirit_string"].value}.bntx", "r+b") as file:
        file.seek(file.read().find(b"BRTI") + 0x24)
        width = int.from_bytes(file.read(4), "little")
        height = int.from_bytes(file.read(4), "little")
    entry = get_param_entry_from_name(game_param["ui_spirit_layout_db"]["db_root"], "ui_spirit_layout_id", spirit)
    entry["ui_art_on_stand_center_px_x"].value = round(width/2  - center_x)
    entry["ui_art_on_stand_center_px_y"].value = round(center_y - height/2)
    entry["ui_art_on_stand_scale"].value = 1
    entry["ui_art_center_px_x"].value = entry["ui_art_on_stand_center_px_x"].value - 5
    entry["ui_art_center_px_y"].value = entry["ui_art_on_stand_center_px_y"].value - 130
    entry["ui_art_scale"].value = 1
    entry["ui_art_type_under_center_px_x"].value = entry["ui_art_on_stand_center_px_x"].value
    entry["ui_art_type_under_center_px_y"].value = entry["ui_art_on_stand_center_px_y"].value - 20
    entry["ui_art_type_under_scale"].value = 1
    entry["ui_art_chara_sel_center_px_x"].value = entry["ui_art_on_stand_center_px_x"].value
    entry["ui_art_chara_sel_center_px_y"].value = entry["ui_art_on_stand_center_px_y"].value + 30
    entry["ui_art_chara_sel_scale"].value = 1

def fix_spirit_effect_pos(old_layout, new_layout, offset_x, offset_y):
    #Position graphical spirit effects based on another spirit of similar shape
    buffer = []
    entry = get_param_entry_from_name(game_param["ui_spirit_layout_db"]["db_root"], "ui_spirit_layout_id", new_layout)
    effect_num = entry["effect_num"].value
    for index in range(15):
        buffer.append((
            entry[f"effect_pos_{index}_x"].value,
            entry[f"effect_pos_{index}_y"].value
        ))
    entry = get_param_entry_from_name(game_param["ui_spirit_layout_db"]["db_root"], "ui_spirit_layout_id", old_layout)
    entry["effect_num"].value = effect_num
    for index in range(15):
        entry[f"effect_pos_{index}_x"].value = buffer[index][0] + offset_x
        entry[f"effect_pos_{index}_y"].value = buffer[index][1] + offset_y

def gather_data():
    #List spirits
    for entry in game_param["ui_spirit_db"]["db_root"]:
        id = entry["ui_spirit_id"].value
        #Fill regular spirit list
        if entry["is_rematch_target"].value and entry["type"].value in [hash("spirits_type_attack"), hash("spirits_type_support")]:
            std_spirit_list.append(id)
        #Fill summonable spirit list
        if entry["summon_sp"].value:
            smn_spirit_list.append(id)
        #Get various spirit properties
        spirit_to_index[id] = entry["save_no"].value
        spirit_to_rank[id]  = entry["rank"].value
        spirit_to_type[id]  = entry["type"].value
        spirit_to_color[id] = entry["attr"].value
    #Get all battle powers
    for entry in game_param["ui_spirits_battle_db"]["battle_data_tbl"]:
        spirit_to_power[entry["battle_id"].value] = entry["battle_power"].value
    #Finalize logic list for light maps
    for param in game_param:
        if "map_param" in param and not "dark" in param:
            for entry in game_param[param]["map_spot_tbl"]:
                id = entry["spirit"].value
                if id in std_spirit_list:
                    check = True
                    for key in spirit_logic:
                        #Is spirit already locked ?
                        if id in spirit_logic[key][b"spirit"]:
                            check = False
                            break
                        #Is spirit in an area already locked ?
                        if spirit_logic[key][b"area"].decode() in param:
                            check = False
                            spirit_logic[key][b"spirit"].append(id)
                    if check:
                        spirit_logic[hash("none")][b"spirit"].append(id)

def rebalance_fs_meter():
    #Change the multipliers of the final smash meter to reward good performance rather than loss
    for entry in game_param["spirits_battle_level_param"]["charge_final_param"]:
        entry["by_time_mul"].value   = 0
        entry["by_attack_mul"].value = 5
        entry["damage_mul"].value    = 0

def disable_dlc_unlock():
    #Remove the auto unlock of DLC characters
    game_param["spirits_campaign_common_param"]["unlock_dlc_fighter_count"].value = 999

def shorten_final_boss():
    #Set the stage of the first fight to the boss rush one but without the bosses
    entry = get_param_entry_from_name(game_param["ui_spirits_battle_db"]["battle_data_tbl"], "battle_id", "final_stage1")
    entry["battle_type"].value = "stock"
    entry["ui_stage_id"].value = "ui_stage_boss_final2"
    entry["stage_additional_setting"].value = 0
    #Tweak the enemies of the first fight to work properly
    entry = get_param_entry_from_name(game_param["ui_spirits_battle_db"]["fighter_data_tbl"], "battle_id", "final_stage1")
    entry["entry_type"].value   = "main_type"
    entry["first_appear"].value = True
    entry["cpu_lv"].value       = 100
    entry["fly_rate"].value     = 1
    entry["attack"].value       = 6200
    entry["defense"].value      = 6200
    #Set the stage of the second fight to the same as the third and skip immediately
    entry = get_param_entry_from_name(game_param["ui_spirits_battle_db"]["battle_data_tbl"], "battle_id", "final_stage2")
    entry["battle_type"].value = "stock"
    entry["ui_stage_id"].value = "ui_stage_boss_final3"
    entry["stage_additional_setting"].value = 0
    entry["result_type"].value = "win_alive"
    entry["battle_time_sec"].value = 1

def nerf_snacks():
    #Drastically reduce the exp given from snacks
    game_param["spirits_common"]["item_l_exp_value"].value /= 5
    game_param["spirits_common"]["item_m_exp_value"].value /= 5
    game_param["spirits_common"]["item_s_exp_value"].value /= 5

def remove_dlc(fighter):
    #Remove a DLC fighter from the pool
    found = False
    temp_dict= dict(mod_data["FighterBattle"])
    for key, val in mod_data["FighterBattle"]:
        if key == hash(fighter):
            del temp_dict[key]
            found = True
        elif found:
            if val["main_entry"].value:
                break
            del temp_dict[key]
    temp_dict = [(key, val) for key, val in temp_dict.items()]
    mod_data["FighterBattle"].set_struct(temp_dict)
    #Remove corresponding DLC spirits
    for dlc in fighter_to_dlc.get(hash(fighter), []):
        if dlc in std_spirit_list:
            std_spirit_list.remove(dlc)

def add_dlc_to_map(fighter):
    #Replace a chest by a DLC fighter
    map, spot = fighter_to_spot[hash(fighter)]
    map = map.decode()
    entry = get_param_entry_from_name(game_param[f"spirits_campaign_map_param_{map}"]["map_spot_tbl"], "hash", spot)
    entry["type"].value         = "spot_type_fighter"
    entry["spirit"].value       = fighter
    entry["battle_id"].value    = "-1"
    entry["sub_type"].value     = "spot_fighter_type_dark" if "dark" in map else "spot_fighter_type_light"
    entry["item"].value         = ""
    entry["model_degree"].value = 0

def randomize_spirits(b_fighter, b_spirit, b_master, b_boss):
    #Fighter
    fighter_dict = create_fighter_dict()
    values = list(fighter_dict.values())
    random.shuffle(values)
    fighter_replacement = dict(zip(fighter_dict, values))
    #Spirit
    values = [item for item in std_spirit_list]
    random.shuffle(values)
    spirit_replacement = dict(zip(std_spirit_list, values))
    #Master
    values = list(master_to_properties.keys())
    random.shuffle(values)
    master_replacement = dict(zip(master_to_properties, values))
    #Boss
    values = list(boss_to_properties.keys())
    random.shuffle(values)
    boss_replacement = dict(zip(boss_to_properties, values))
    #Place all information in a single dict
    if b_fighter:
        all_replacement.update(fighter_replacement)
    if b_spirit:
        all_replacement.update(spirit_replacement)
    if b_master:
        all_replacement.update(master_replacement)
    if b_boss:
        all_replacement.update(boss_replacement)
    #Invert dictionary
    all_replacement_invert.update({val: key for key, val in all_replacement.items()})

def create_fighter_dict():
    #Pick one skin to use per fighter
    old_fighter_pool = []
    new_fighter_pool = []
    fighter_alt      = []
    for key, val in mod_data["FighterBattle"]:
        if val["main_entry"].value:
            old_fighter_pool.append(key)
            if fighter_alt:
                new_fighter_pool.append(random.choice(fighter_alt))
            fighter_alt = [key]
        else:
            fighter_alt.append(key)
    #Do it one more time for the end of the file
    new_fighter_pool.append(random.choice(fighter_alt))
    return dict(zip(old_fighter_pool, new_fighter_pool))

def randomize_mii_specials():
    #Randomize special move selection for Miis used in fighter-unlock battles
    for entry in game_param["ui_spirits_battle_db"]["fighter_data_tbl"]:
        id = entry["battle_id"].value
        if id in [hash("mii_brawler_ssb"), hash("mii_swordfighter_ssb"), hash("mii_gunner_ssb")]:
            for direction in ["n", "s", "hi", "lw"]:
                entry[f"mii_sp_{direction}"].value = random.randint(0, 2)

def patch_boss_entities():
    #Update sub boss placement
    for entry in game_param["ui_spirits_battle_db"]["fighter_data_tbl"]:
        value = entry["fighter_kind"].value
        if value in boss_to_properties:
            entry["fighter_kind"].value = all_replacement[value]
    #Change Giga Bowser's stage to a standard walkoff as most bosses don't work on Final Destination
    #The best fit for this would be the result stage
    entry = get_param_entry_from_name(game_param["ui_spirits_battle_db"]["battle_data_tbl"], "battle_id", "giga_bawser")
    entry["ui_stage_id"].value = "ui_stage_result_stage"
    entry["stage_additional_setting"].value = 0
    #This stage ID does not exist in the base game so it needs to be created
    new_entry = get_param_entry_from_name(game_param["ui_stage_db"]["db_root"], "ui_stage_id", "ui_stage_setting_stage").clone()
    param_list_append(game_param["ui_stage_db"]["db_root"], new_entry)
    new_entry["ui_stage_id"].value           = "ui_stage_result_stage"
    new_entry["name_id"].value               = "ResultStage"
    new_entry["stage_place_id"].value        = "resultstage"
    new_entry["secret_stage_place_id"].value = "resultstage"
    #Increase Giga Bowser's size to make up for the bigger stage
    entry = get_param_entry_from_name(game_param["fighter_param"]["fighter_param_table"], "fighter_kind", "fighter_kind_koopag")
    entry["scale"].value *= 1.5
    game_param["koopag-vl"]["param_special_n"][0]["fire_scale_min"].value *= 1.5
    game_param["koopag-vl"]["param_special_n"][0]["fire_scale_max"].value *= 1.5

def randomize_boss_gimmicks():
    split_dark_crazy_fights()
    #Assign gimmicks to each boss
    boss_to_gimmick = {}
    for boss_sublist in boss_list:
        entry = get_param_entry_from_name(game_param["ui_spirits_battle_db"]["battle_data_tbl"], "battle_id", boss_sublist[0])
        #Check gimmick compatibility
        valid_gimmicks = []
        for gimmick in mod_data["BossGimmick"]:
            if is_compatible_gimmick(gimmick, entry):
                valid_gimmicks.append(gimmick)
        chosen_gimmick = random.choice(valid_gimmicks).clone()
        #Only use different presets for the final stage
        if entry["ui_stage_id"].value != hash("ui_stage_boss_final3"):
            set_struct_value(chosen_gimmick, "floor_place_id", "preset1")
        for boss in boss_sublist:
            boss_to_gimmick[boss] = chosen_gimmick
    #Apply changes in the battle param
    for entry in game_param["ui_spirits_battle_db"]["battle_data_tbl"]:
        if entry["battle_id"].value in boss_to_gimmick:
            merge_structs(entry, boss_to_gimmick[entry["battle_id"].value])
    #Slumber floor causes softlocks with Galeem & Darkhon's summons
    #Remove the delay on their final explosion to prevent it
    for boss in ["kiila", "kiila_1st", "kiila_twilight"]:
        if get_struct_value(boss_to_gimmick[hash(boss)], "stage_attr") == hash("sleep_floor"):
            game_param["kiila-param"]["summon_fighter_effect_param"]["bomb_ready_frame"].value = 1
            break
    for boss in ["darz", "darz_1st", "darz_twilight"]:
        if get_struct_value(boss_to_gimmick[hash(boss)], "stage_attr") == hash("sleep_floor"):
            game_param["darz-param"]["summon_fighter_effect_param"]["bomb_ready_frame"].value = 1
            break
    if get_struct_value(boss_to_gimmick[hash("final_stage3")], "stage_attr") == hash("sleep_floor"):
        game_param["kiila-duet_param"]["summon_fighter_effect_param"]["bomb_ready_frame"].value = 1
        game_param["darz-duet_param"]["summon_fighter_effect_param"]["bomb_ready_frame"].value = 1

def is_compatible_gimmick(gimmick, battle_entry):
    #The true ending ignores all events for some reason
    if battle_entry["battle_id"].value == hash("final_stage3"):
        for index in range(3):
            if get_struct_value(gimmick, f"event{index + 1}_type"):
                return False
    return True

def split_dark_crazy_fights():
    #Make unique battle ids for the 3 crazy hand fights in the dark realm for gimmick rando
    char_list = ['a', 'c']
    #Act events
    param_list = list(game_param["spirits_campaign_act_param"]["act_tbl"])
    entry = get_param_entry_from_name(param_list, "hash", 0x134c238f64)
    for char in char_list:
        param_list.append(entry.clone())
        param_list[-1]["hash"].value           = f"dark_crazy_{char}_event_1"
        param_list[-1]["next_act_01"].value    = f"dark_crazy_{char}_event_2"
    entry = get_param_entry_from_name(param_list, "hash", 0x16479b1010)
    for char in char_list:
        param_list.append(entry.clone())
        param_list[-1]["hash"].value           = f"dark_crazy_{char}_event_2"
        param_list[-1]["event_arg_hash"].value = f"spot_crazy_{char}"
    game_param["spirits_campaign_act_param"]["act_tbl"].set_list(param_list)
    #Battle spots
    param_list = list(game_param["spirits_campaign_map_param_dark"]["map_spot_tbl"])
    entry = get_param_entry_from_name(param_list, "hash", "spot_crazy_b")
    for char in char_list:
        param_list.append(entry.clone())
        param_list[-1]["hash"].value      = f"spot_crazy_{char}"
        param_list[-1]["label"].value     = f"SPOT_CRAZY_{char.upper()}"
        param_list[-1]["battle_id"].value = f"crazy_hand_{char}"
    game_param["spirits_campaign_map_param_dark"]["map_spot_tbl"].set_list(param_list)
    #Barrier spots
    for entry in game_param["spirits_campaign_map_param_dark"]["map_spot_tbl"]:
        if entry["hash"].value in [hash("spot_boss_crazy_pos_01"), hash("spot_boss_crazy_pos_01_b"), hash("spot_boss_crazy_pos_01_c"), hash("spot_boss_crazy_pos_02"), hash("spot_boss_crazy_pos_02_b")]:
            for index in range(5):
                parameter = "chain_clear_spot_" + "{:02d}".format(index + 1)
                if entry[parameter].value == hash("spot_crazy_b"):
                    entry[parameter].value = "spot_crazy_a"
            entry["act_hash_decide"].value = "dark_crazy_a_event_1"
        if entry["hash"].value in [hash("spot_boss_crazy_pos_05"), hash("spot_boss_crazy_pos_05_b"), hash("spot_boss_crazy_pos_05_c")]:
            for index in range(5):
                parameter = "chain_clear_spot_" + "{:02d}".format(index + 1)
                if entry[parameter].value == hash("spot_crazy_b"):
                    entry[parameter].value = "spot_crazy_c"
            entry["act_hash_decide"].value = "dark_crazy_c_event_1"
    #Battle data
    battle_list  = list(game_param["ui_spirits_battle_db"]["battle_data_tbl"])
    fighter_list = list(game_param["ui_spirits_battle_db"]["fighter_data_tbl"])
    for char in char_list:
        battle_list.append(get_param_entry_from_name(battle_list, "battle_id", "crazy_hand").clone())
        battle_list[-1]["battle_id"].value = f"crazy_hand_{char}"
        fighter_list.append(get_param_entry_from_name(fighter_list, "battle_id", "crazy_hand").clone())
        fighter_list[-1]["battle_id"].value = f"crazy_hand_{char}"
    game_param["ui_spirits_battle_db"]["battle_data_tbl"].set_list(battle_list)
    game_param["ui_spirits_battle_db"]["fighter_data_tbl"].set_list(fighter_list)

def randomize_skill():
    skill_entries = []
    argument_list = [
        "node_index",
        "connection0",
        "connection1",
        "connection2",
        "connection3",
        "connection4",
        "connection_count"
    ]
    #List all skill entries for later
    for entry in game_param["ui_campaign_skill_db"]["db_root"]:
        if entry["spirits_ability_id"].value != hash("none"):
            skill_entries.append(param.struct([(hash(arg), entry[arg].clone()) for arg in argument_list]))
    #Reassign entries at random
    for entry in game_param["ui_campaign_skill_db"]["db_root"]:
        if entry["spirits_ability_id"].value != hash("none"):
            merge_structs(entry, pick_and_remove(skill_entries))

def update_spirit_balance(is_boss_shuffle):
    #SPIRIT
    for entry in game_param["ui_spirit_db"]["db_root"]:
        #Check ID and evolve from
        id     = entry["ui_spirit_id"].value
        origin = entry["evolve_src"].value
        #For bosses get rank difference between original and replacement
        if is_boss_shuffle and id in spirit_to_boss:
            new_boss = spirit_to_boss[id]
            old_boss = all_replacement_invert[new_boss]
            difference = boss_to_properties[old_boss][2] - boss_to_properties[new_boss][2]
            star_index = rank_list.index(spirit_to_rank[id]) + difference
        #For summonables get rank difference between original and upgraded
        elif origin != hash("0") and origin in all_replacement_invert:
            difference = rank_list.index(spirit_to_rank[id]) - rank_list.index(spirit_to_rank[origin])
            star_index = rank_list.index(spirit_to_rank[all_replacement_invert[origin]]) + difference
            star_index = max(min(star_index, len(rank_list)-1), 0)
        #For all other spirits inherit the rank from the original
        elif id in all_replacement_invert:
            star_index = rank_list.index(spirit_to_rank[all_replacement_invert[id]])
        else:
            continue
        #Change rank
        new_rank = rank_list[star_index]
        entry["rank"].value = new_rank
        update_appear_condition(entry)
        #Base fighter and master spirits on battle power
        if get_struct_value(mod_data["FighterBattle"], id) or id in master_to_properties:
            multiplier = spirit_to_power[all_replacement_invert[id]]/spirit_to_power[id]
        #Base regular spirits on rank
        else:
            multiplier = rank_to_intensity[new_rank]/rank_to_intensity[spirit_to_rank[id]]
        #Multiply spirit stats
        if entry["type"].value == hash("spirits_type_attack"):
            entry["base_attack"].value  = round(entry["base_attack"].value  * multiplier ** 0.6)
            entry["max_attack"].value   = round(entry["max_attack"].value   * multiplier ** 0.6)
            entry["base_defense"].value = round(entry["base_defense"].value * multiplier ** 0.6)
            entry["max_defense"].value  = round(entry["max_defense"].value  * multiplier ** 0.6)
        #Make sure stats don't exceed the max
        entry["max_attack"].value  = min(entry["max_attack"].value,  10000)
        entry["max_defense"].value = min(entry["max_defense"].value, 10000)
        #Other properties
        entry["reward_capacity"].value = round(entry["reward_capacity"].value * multiplier ** 1.25)
        entry["exp_lv_max"].value      = round(entry["exp_lv_max"].value      * multiplier ** 0.88)
        entry["battle_exp"].value      = round(entry["battle_exp"].value      * multiplier ** 0.5)
        entry["shop_price"].value      = round(entry["shop_price"].value      * multiplier ** 1.8)
        #Make stats multiples of specific numbers                                                                     
        entry["exp_lv_max"].value = round(entry["exp_lv_max"].value/5)  *5
        entry["battle_exp"].value = round(entry["battle_exp"].value/50) *50
        entry["shop_price"].value = round(entry["shop_price"].value/500)*500
        #Get fallback battle ID in case there is one
        if entry["replace_battle_id"].value != hash(""):
            spirit_override[entry["replace_battle_id"].value] = id
    #BATTLE
    for entry in game_param["ui_spirits_battle_db"]["battle_data_tbl"]:
        #Check ID with potential override
        id = spirit_override.get(entry["battle_id"].value, entry["battle_id"].value)
        #Skip if not randomized
        if not id in all_replacement_invert:
            continue
        #Base fighter and master spirits on battle power
        if get_struct_value(mod_data["FighterBattle"], id) or id in master_to_properties:
            multiplier = spirit_to_power[all_replacement_invert[id]]/spirit_to_power[id]
        #Base regular spirit on rank
        else:
            new_rank = spirit_to_rank[all_replacement_invert[id]]
            multiplier = rank_to_intensity[new_rank]/rank_to_intensity[spirit_to_rank[id]]
        #Multiply battle stats
        entry["battle_power"].value = round(entry["battle_power"].value * multiplier ** 1.0)
        entry["battle_power"].value = round(entry["battle_power"].value/100)*100
    #FIGHTER
    for entry in game_param["ui_spirits_battle_db"]["fighter_data_tbl"]:
        #Check ID with potential override
        id = spirit_override.get(entry["battle_id"].value, entry["battle_id"].value)
        #Skip if not randomized
        if not id in all_replacement_invert:
            continue
        #Base fighter and master spirits on battle power
        if get_struct_value(mod_data["FighterBattle"], id) or id in master_to_properties:
            multiplier = spirit_to_power[all_replacement_invert[id]]/spirit_to_power[id]
        #Base regular spirit on rank
        else:
            new_rank = spirit_to_rank[all_replacement_invert[id]]
            multiplier = rank_to_intensity[new_rank]/rank_to_intensity[spirit_to_rank[id]]
        #Multiply enemy stats
        attack  = round(entry["attack"].value  * multiplier ** 1.0)
        defense = round(entry["defense"].value * multiplier ** 1.2)
        cpu_lv  = round(entry["cpu_lv"].value  * multiplier ** 0.56)
        #Make stats multiples of specific numbers
        attack  = round(attack/50) *50
        defense = round(defense/50)*50
        #Make sure stats don't exceed the max
        attack  = min(attack,  10000)
        defense = min(defense, 10000)
        cpu_lv  = min(cpu_lv,    100)
        #Patch values
        entry["attack"].value  = attack
        entry["defense"].value = defense
        entry["cpu_lv"].value  = cpu_lv

def shorten_playthrough(length):
    #Create shorter playthroughs by removing spirit spots at random
    spirits_to_remove = []
    spirits_to_keep   = []
    cloud_spots  = []
    cloud_events = hash_var([
        "spot_blind_flag_002",
        "spot_blind_flag_004",
        "spot_blind_flag_013",
        "spot_blind_flag_020"
    ])
    tutorial_events = hash_var([
        0x0f33c7168e,
        0x0f43ade201,
        0x0fdaa4b3bb
    ])
    for param in game_param:
        if "map_param" in param:
            cloud_spots.clear()
            if param == "spirits_campaign_map_param_light":
                #One spot to uncover all clouds
                cloud_spots.append(hash("sp01_02"))
                for entry in game_param[param]["map_blind_tbl"]:
                    entry["chain_spot_01"].value = "sp01_02"
                    for index in range(9):
                        entry[f"chain_spot_{(index + 2):02d}"].value = ""
            if param == "spirits_campaign_map_param_dark":
                #Three spots to uncover all clouds
                for spot, num, shift in [("sp52_01", 7, 0), ("sp53_01", 5, 7), ("sp_54_01", 5, 12)]:
                    cloud_spots.append(hash(spot))
                    for index in range(num):
                        entry = game_param[param]["map_blind_tbl"][index + shift]
                        entry["chain_spot_01"].value = spot
                        for subindex in range(9):
                            entry[f"chain_spot_{(subindex + 2):02d}"].value = ""
            #Remove spirits spots for shorter length
            for entry in game_param[param]["map_spot_tbl"]:
                id = entry["spirit"].value
                #Determine if the spirit must be removed
                if id in spirits_to_keep:
                    should_remove = False
                elif id in spirits_to_remove:
                    should_remove = True
                elif random.randint(1, 5) <= length:
                    should_remove = False
                elif entry["hash"].value in cloud_spots:
                    should_remove = False
                elif get_struct_value(mod_data["FighterBattle"], id) or id in std_spirit_list or id in master_to_properties:
                    should_remove = True
                else:
                    should_remove = False
                #Proceed
                if should_remove:
                    #Remove spirit from map
                    entry["type"].value = "spot_type_space"
                    #Determine if the spirit spawns from a valid event
                    has_condition = False
                    for index in range(5):
                        current_condition = entry[f"active_condition_spot_{(index + 1):02d}"].value
                        if current_condition != hash("") and not current_condition in cloud_events:
                            has_condition = True
                            break
                    #Keep a random food item if the spirit spawns from event
                    entry["sub_type"].value = f"spot_space_type_obj_food_{random.randint(1, 25):03d}" if has_condition else ""
                    #Disable the last map event that shifts the balance
                    if entry["act_hash_clear"].value == hash(0x1838832598):
                        entry["act_hash_clear"].value = ""
                    #Remove the button prompt for the few tutorial spots
                    if entry["act_hash_decide"].value in tutorial_events:
                        entry["act_hash_decide"].value = ""
                    #Remove corresponding master activity
                    if id in master_to_properties:
                        for index in master_to_properties[id][2]:
                            game_param[param]["map_spot_tbl"][index]["sub_type"].value = ""
                    #Remove spirit from logic
                    for key in spirit_logic:
                        if id in spirit_logic[key][b"spirit"]:
                            spirit_logic[key][b"spirit"].remove(id)
                    #Keep spirit status in memory
                    spirits_to_remove.append(id)
                else:
                    spirits_to_keep.append(id)

def patch_spot():
    #Apply shuffled changes to all spirit spots
    for param in game_param:
        if "map_param" in param:
            for entry in game_param[param]["map_spot_tbl"]:
                id = entry["spirit"].value
                #Change spirit
                if id in all_replacement:
                    entry["spirit"].value    = all_replacement[id]
                    entry["battle_id"].value = "-1"
                    entry["item"].value      = ""
                    #Change the corresponding activity spots for master spirits
                    if entry["type"].value == hash("spot_type_build"):
                        subtype = master_to_properties[all_replacement[id]][0].decode()
                        entry["sub_type"].value = f"spot_build_type_{subtype}"
                        for index in master_to_properties[id][2]:
                            game_param[param]["map_spot_tbl"][index]["sub_type"].value = f"spot_space_type_{subtype}"
                #Change the corresponding rewards for boss characters
                if id in map_spot_to_boss:
                    if map_spot_to_boss[id] in all_replacement:
                        spirit, reward, index = boss_to_properties[all_replacement[map_spot_to_boss[id]]]
                        entry["spirit"].value = spirit
                        entry["item"].value   = reward
                        #Battle ID must remain the same
                        if entry["battle_id"].value == hash("-1"):
                            entry["battle_id"].value = id

def randomize_rewards():
    skip_list = [hash(f"spirit_{(index + 1):02d}") for index in range(10)]
    #Randomize standard pickups found in chests
    for param in game_param:
        if "map_param" in param:
            for entry in game_param[param]["map_spot_tbl"]:
                if entry["type"].value == hash("spot_type_item") and not entry["item"].value in skip_list:
                    entry["item"].value = random.choice(chest_item_list)

def patch_requirement():
    #Determine logic behind key spirits
    barrier = list(spirit_logic)
    barrier.remove(hash("none"))
    random.shuffle(barrier)
    #If a barrier doesn't lock anything append it at the end
    for key, val in spirit_logic.items():
        if not val[b"spirit"] and key != hash("none"):
            barrier.remove(key)
            barrier.append(key)
    #Assign keys
    for key in barrier:
        key_logic = spirit_logic[key]
        key_logic[b"key"] = pick_and_remove(spirit_logic[hash("none")][b"spirit"])
        #Checking if barrier is locked behind another barrier
        lock = key_logic[b"lock"] if spirit_logic[key_logic[b"lock"]][b"spirit"] else hash("none")
        lock_logic = spirit_logic[lock]
        lock_logic[b"spirit"].extend(key_logic[b"spirit"])
        lock_logic[b"spirit"] = list(dict.fromkeys(lock_logic[b"spirit"]))
        key_logic[b"spirit"].clear()
    #Change blockade spirit requirements to reflect the logic
    for entry in game_param["spirits_campaign_barrier_param"]["barrier_tbl"]:
        id = entry["spirit_01"].value
        if id != hash(""):
            key = spirit_logic[id][b"key"]
            entry["spirit_01"].value = all_replacement.get(key, key)
            for index in range(9):
                entry[f"spirit_{(index + 2):02d}"].value = ""

def patch_reward():
    #Change spirits that are found directly in chests
    for entry in game_param["spirits_campaign_item_param"]["item_tbl"]:
        id = entry["key"].value
        if id in all_replacement:
            entry["key"].value = all_replacement[id]

def patch_shop():
    #Change spirits that are sold at the shops
    for index in range(5):
        for entry in game_param["ui_shop_db"][f"shop_spirit_adv_{index + 1}"]:
            id = entry["ui_spirit_id"].value
            if id in all_replacement:
                entry["ui_spirit_id"].value = all_replacement[id]

def patch_summon():
    #Replace summonable spirits and randomize their requirements
    #Create lists
    common_list = [
        "common_none",
        "common_spt",
        "common_atk",
        "common_def",
        "common_trw"
    ]
    common_num_list      = [0, 0, 0, 0, 1, 1, 1, 2, 2, 3]
    common_quantity_list = [1, 1, 1, 1, 1, 1, 1, 2, 2, 3]
    item_num_list        = [2, 2, 2, 3, 3, 4]
    #Change spirits that are summonable
    for entry in game_param["ui_spirit_db"]["db_root"]:
        id = entry["ui_spirit_id"].value
        if not id in all_replacement_invert:
            continue
        if all_replacement_invert[id] in smn_spirit_list:
            #Get number of items required
            item_num   = random.choice(item_num_list)
            common_num = random.choice(common_num_list)
            #Make sure that there is at least one normal spirit
            while common_num > item_num - 1:
                common_num = random.choice(common_num_list)
            #Patch entries
            for index in range(5):
                if index < item_num - common_num:
                    entry[f"summon_item{index + 1}"].value     = random.choice(std_spirit_list)
                    entry[f"summon_item{index + 1}_num"].value = 1
                elif index < item_num:
                    entry[f"summon_item{index + 1}"].value     = random.choice(common_list)
                    entry[f"summon_item{index + 1}_num"].value = random.choice(common_quantity_list)
                else:
                    entry[f"summon_item{index + 1}"].value     = "none"
                    entry[f"summon_item{index + 1}_num"].value = 0
        else:
            #Make the rest non-summonable
            for index in range(5):
                entry[f"summon_item{index + 1}"].value     = "none"
                entry[f"summon_item{index + 1}_num"].value = 0

def patch_master_element():
    #Change master spirit spot elements based on their new location
    for entry in game_param["spirits_campaign_resource_param"]["resource_tbl_spot"]:
        id = entry["type_sub"].value
        if id in activity_to_master:
            element = master_to_properties[all_replacement_invert[activity_to_master[id]]][1].decode()
            entry["obj_model_resource_name"].value       = f"point_spirit_{element}_on"
            entry["obj_model_resource_name_clear"].value = f"point_spirit_{element}_off"
            entry["obj_effect_hash"].value               = f"cp_map_{element}spirits"
            entry["obj_effect_hash_out"].value           = f"cp_map_{element}spirits_release"
    #This however does not affect the intro animations, maybe those are hardcoded

def import_battle_list(battle_list):
    #Battle data
    for entry in game_param["ui_spirits_battle_db"]["battle_data_tbl"]:
        id = entry["battle_id"].value
        if buffer := get_struct_value(battle_list, id):
            merge_structs(entry, buffer)
    #Enemy data
    #Add or remove enemy entries as needed
    count = 1
    new_list = []
    previous_id = ""
    current_param = game_param["ui_spirits_battle_db"]["fighter_data_tbl"]
    
    for index, entry in enumerate(list(current_param) + [None]):
        current_id = entry["battle_id"].value if entry else ""
        
        current_depth = 0
        current_enemy_list = []
        if buffer := get_struct_value(battle_list, current_id):
            current_depth += 1
            if subbuffer := get_struct_value(buffer, "enemy"):
                current_depth += 1
                current_enemy_list = subbuffer
        
        previous_depth = 0
        previous_enemy_list = []
        if buffer := get_struct_value(battle_list, previous_id):
            previous_depth += 1
            if subbuffer := get_struct_value(buffer, "enemy"):
                previous_depth += 1
                previous_enemy_list = subbuffer
        
        if current_id == previous_id:
            count += 1
            if current_depth > 1 and count > len(current_enemy_list):
                continue
        else:
            for subindex in range(len(previous_enemy_list) - count):
                new_entry = current_param[index - 1].clone()
                merge_structs(new_entry, previous_enemy_list[count + subindex])
                new_list.append(new_entry)
            count = 1
            previous_id = current_id
        
        if current_depth > 1:
            merge_structs(entry, current_enemy_list[count - 1])
        new_list.append(entry)
    
    new_list.pop()
    current_param.set_list(new_list)

def patch_text_entry(file, entry, text):
    #Create msbt patches directly when changing a string entry
    if not file in game_text:
        game_text[file] = cElementTree.Element("xmsbt")
    entry = cElementTree.SubElement(game_text[file], "entry", label=entry)
    cElementTree.SubElement(entry, "text").text = text

def save_param(directory):
    for param in game_param:
        game_param[param].save(fr"{directory}/{file_to_path[param]}/{param.split("-")[-1]}.prc")

def save_floor(directory):
    for item in os.listdir(r"Data/Floor"):
        if os.path.isfile(fr"Data/Floor/{item}"):
            shutil.copyfile(fr"Data/Floor/{item}", fr"{directory}/{item}")
        if os.path.isdir(fr"Data/Floor/{item}"):
            shutil.copytree(fr"Data/Floor/{item}", fr"{directory}/{item}", dirs_exist_ok=True)

def save_text(directory):
    for text in game_text:
        tree = minidom.parseString(cElementTree.tostring(game_text[text])).toprettyxml(encoding="utf-16", indent="    ")
        with open(fr"{directory}/ui/message/{text}.xmsbt", "wb") as filewriter:
            filewriter.write(tree)

def save_texture(directory):
    #Copy spirit UIs to mod folder
    param_list = [("Texture", "replace")]
    if use_event_data:
        param_list.append((r"Event/Texture", "replace_patch"))
    for input, output in param_list:
        spirit_images = []
        for file in os.listdir(fr"Data/{input}"):
            file_name = os.path.splitext(file)[0]
            spirit_id = "_".join(file_name.split("_")[2:])
            if not spirit_id in spirit_images:
                spirit_images.append(spirit_id)
        for image in spirit_images:
            for index in range(3):
                shutil.copyfile(fr"Data/{input}/spirits_{index}_{image}.bntx", fr"{directory}/ui/{output}/spirits/spirits_{index}/spirits_{index}_{image}.bntx")
    #To make outlines:
    #Image dimensions x0.55
    #Content dimensions x0.9
    #Drop shadow grow radius 1
    #Gaussian blur 1.25

def convert_params_to_patches(directory):
    for param in game_param:
        vanilla_file = Path(fr"Data/Param/{param}.prc").resolve()
        modded_file = Path(fr"{directory}/{file_to_path[param]}/{param.split("-")[-1]}.prc").resolve()
        parcel_exe = Path(resource_path(fr"parcel/parcel{".exe" if IS_WINDOWS else ""}")).resolve()
        subprocess.check_call([parcel_exe, "diff", vanilla_file, modded_file, f"{modded_file}x"])
        os.remove(modded_file)

def reset_spirit_inventory(file_path):
    with open(file_path, "r+b") as file:
        #Spirits
        file.seek(0x43471C)
        for index in range(6000):
            file.write((0xFFFFFFFF).to_bytes(4, "little"))
            file.write((0).to_bytes(6, "little"))
            file.write((0xFFFF).to_bytes(2, "little"))
            file.write((0).to_bytes(40, "little"))
        #Activities
        #Seems jank so disable it for now
        #file.seek(0xD4)
        #file.write((0).to_bytes(252, "little"))
        #Cores
        file.seek(0x426C5C)
        for index in range(2000):
            file.write((0).to_bytes(26, "little"))
            #Skip the collection unlock
            file.read(1)
            file.write((0).to_bytes(1, "little"))
        #Gold
        file.seek(0x5506DC)
        file.write((0).to_bytes(4, "little"))
        #SP
        file.seek(0x4831E4)
        file.write((0).to_bytes(4, "little"))
        #Snacks
        file.seek(0x4831CE)
        file.write((0).to_bytes(2, "little"))
        file.seek(0x4831D0)
        file.write((0).to_bytes(2, "little"))
        file.seek(0x4831D2)
        file.write((0).to_bytes(2, "little"))
        #Spirit board items
        file.seek(0x4831C0)
        file.write((0).to_bytes(1, "little"))
        file.seek(0x4831C1)
        file.write((0).to_bytes(1, "little"))
        file.seek(0x4831C2)
        file.write((0).to_bytes(1, "little"))
        file.seek(0x4831C4)     
        file.write((0).to_bytes(1, "little"))
        file.seek(0x4831C3)
        file.write((0).to_bytes(1, "little"))
        file.seek(0x4831C6)
        file.write((0).to_bytes(1, "little"))
        file.seek(0x4831C7)
        file.write((0).to_bytes(1, "little"))
        file.seek(0x4831C8)
        file.write((0).to_bytes(1, "little"))
        file.seek(0x4831C9)
        file.write((0).to_bytes(1, "little"))
        file.seek(0x4831CA)
        file.write((0).to_bytes(1, "little"))
        file.seek(0x4831CB)
        file.write((0).to_bytes(1, "little"))
        file.seek(0x4831CC)
        file.write((0).to_bytes(1, "little"))

def assign_starting_spirits(file_path):
    #Determine starting spirits
    starting_spirits = []
    spirits_in_wol = get_spirits_in_wol()
    spirit_pool = [element for element in std_spirit_list]
    #One primary of each color
    for attr in ["atk", "def", "trw"]:
        chosen = random.choice(spirit_pool)
        while get_current_rank(chosen) != hash("hope") or spirit_to_type[chosen] != hash("spirits_type_attack") or spirit_to_color[chosen] != hash(f"spirits_attr_{attr}") or chosen in spirits_in_wol:
            chosen = random.choice(spirit_pool)
        spirit_pool.remove(chosen)
        starting_spirits.append(chosen)
    #Three supports
    for index in range(3):
        chosen = random.choice(spirit_pool)
        while get_current_rank(chosen) != hash("hope") or spirit_to_type[chosen] != hash("spirits_type_support") or chosen in spirits_in_wol:
            chosen = random.choice(spirit_pool)
        spirit_pool.remove(chosen)
        starting_spirits.append(chosen)
    #Open save
    with open(file_path, "r+b") as file:
        #Put spirits in inventory
        file.seek(0x43471C)
        for index, spirit in enumerate(starting_spirits):
            file.write(index.to_bytes(4, "little"))
            file.write((0).to_bytes(6, "little"))
            file.write(spirit_to_index[spirit].to_bytes(2, "little"))
            file.write((0).to_bytes(4, "little"))
            file.write((0xFF0E).to_bytes(2, "little"))
            file.write((0).to_bytes(34, "little"))
        #Unlock them in collection
        for spirit in starting_spirits:
            file.seek(0x426C5C + spirit_to_index[spirit]*0x1C + 0x1A)
            file.write((0x0D).to_bytes(1, "little"))

def get_spirits_in_wol():
    #Get a list of the spirits that can be obtained through WoL
    current_list = []
    #Map spirits
    for param in game_param:
        if "map_param" in param:
            for entry in game_param[param]["map_spot_tbl"]:
                if entry["type"].value == hash("spot_type_spirit"):
                    current_list.append(entry["spirit"].value)
    #Chest spirits
    for entry in game_param["spirits_campaign_item_param"]["item_tbl"]:
        id = entry["key"].value
        if id in std_spirit_list:
            current_list.append(id)
    #Summonable spirits
    for entry in game_param["ui_spirit_db"]["db_root"]:
        if entry["summon_item1"].value != hash("none"):
            current_list.append(entry["ui_spirit_id"].value)
    #Shop spirits
    for index in range(5):
        for entry in game_param["ui_shop_db"][f"shop_spirit_adv_{index + 1}"]:
            id = entry["ui_spirit_id"].value
            if id in std_spirit_list:
                current_list.append(id)
    return current_list

def update_appear_condition(entry):
    rank_index = rank_list.index(entry["rank"].value)
    entry["appear_conditions"].value = f"conditions_lv{rank_index+1}"

def get_current_rank(spirit):
    try:
        return spirit_to_rank[all_replacement_invert[spirit]]
    except KeyError:
        return spirit_to_rank[spirit]

def pick_and_remove(array):
    item = random.choice(array)
    array.remove(item)
    return item
