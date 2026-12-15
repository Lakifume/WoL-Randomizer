import os
import shutil
import random
import json
import subprocess
import xml.etree.cElementTree as ET
from xml.dom import minidom
from pathlib import Path
from glob import glob
from helper import *

#hash.load_labels("ParamLabels.csv")

def init():
    global use_event_data
    use_event_data = os.path.isdir(r"Data/Event")
    global spirit_list
    spirit_list = []
    global summonable
    summonable = []
    global food_type
    food_type = hash_var([
        0x1c4da84251,
        0x1cd4a113eb,
        0x1ca3a6237d,
        0x1c3dc2b6de,
        0x1c4ac58648,
        0x1cd3ccd7f2,
        0x1ca4cbe764,
        0x1c3474faf5,
        0x1c4373ca63,
        0x1c23b44386,
        0x1c54b37310,
        0x1ccdba22aa,
        0x1cbabd123c,
        0x1c24d9879f,
        0x1c53deb709,
        0x1ccad7e6b3,
        0x1cbdd0d625,
        0x1c2d6fcbb4,
        0x1c5a68fb22,
        0x1c08991045,
        0x1c7f9e20d3,
        0x1ce6977169,
        0x1c919041ff,
        0x1c0ff4d45c,
        0x1c78f3e4ca
    ])
    global reward_type
    reward_type = hash_var([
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
    #Rank stuff
    global rank_to_intensity
    rank_to_intensity = hash_var({
        "normal": 1250,
        "hope"  : 1650,
        "ace"   : 3750,
        "legend": 6250
    })
    global rank_to_star
    rank_to_star = hash_var({
        "normal": 1,
        "hope"  : 2,
        "ace"   : 3,
        "legend": 4
    })
    #Boss chara ID to its map spirit ID, extra item and progress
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
    #Master spirit ID to its subtype, activity index, activity subtype and element
    global master_to_properties
    master_to_properties = hash_var({
        "honey_queen"      : (0x2a59b39d70, [797]         , 0x2aea045355, b"light"),
        "toadett"          : (0x2398f9aaa9, [793]         , 0x231af91025, b"light"),
        "funky_kong"       : (0x1f2b9d45c7, []            , 0x1f8bc1e12b, b"light"),
        "darunia"          : (0x26c5417601, [798]         , 0x263344d255, b"light"),
        "beedle"           : (0x1b98f4e4f7, [791]         , 0x1b9a1ebbce, b"light"),
        "linebeck"         : (0x2422f84412, [802]         , 0x24c6748ba3, b"light"),
        "kraid"            : (0x24242e1893, [222]         , 0x24c0a2d722, b"dark" ),
        "peppy_hare"       : (0x29c1f75be9, [804]         , 0x2910435011, b"light"),
        "dr_stewart"       : (0x290368eb66, [198]         , 0x29d2dce09e, b"dark" ),
        "anna"             : (0x19f5e68478, [790]         , 0x19317695e9, b"light"),
        "ryoma"            : (0x24804776e0, [799]         , 0x2464cbb951, b"light"),
        "dyntos"           : (0x255bc35997, [803]         , 0x25e7415642, b"light"),
        "kat_and_ana"      : (0x2a7ba17117, [805]         , 0x2ac816bf32, b"light"),
        "captain_charlie"  : (0x2bb5b7161f, [810]         , 0x2bfe007596, b"light"),
        "timmy_and_tommy"  : (0x24837d8277, [789]         , 0x2467f14dc6, b"light"),
        "copper_and_booker": (0x30cc2908d3, [792]         , 0x308ad0fc86, b"light"),
        "wii_balance_board": (0x305f1e1814, [796]         , 0x3019e7ec41, b"light"),
        "doc_louis"        : (0x287fa826ba, [795]         , 0x2870c42f1e, b"light"),
        "riki"             : (0x23525cf9bf, [801]         , 0x23d05c4333, b"light"),
        "capn_cuttlefish"  : (0x2e4a15a72e, [794]         , 0x2ebf249921, b"light"),
        "sheldon"          : (0x1c173625f0, [806]         , 0x1c483147a7, b"light"),
        "slowpoke"         : (0x27049da4f9, [800]         , 0x27686d34b0, b"light"),
        "gravity_man"      : (0x2aaaa363eb, [199]         , 0x2a1914adce, b"dark" ),
        "zangief"          : (0x269a3eb82f, [17, 148, 254], 0x266c3b1c7b, b"light")
    })
    global master_to_properties_invert
    master_to_properties_invert = {val[0]: key for key, val in master_to_properties.items()}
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
    for file in os.listdir(r"Data/Param"):
        file_name = os.path.splitext(file)[0]
        game_param[file_name] = param(fr"Data/Param/{file}")
    #Override any params that contains event spirit data
    if use_event_data:
        for file in os.listdir(r"Data/Event/Param"):
            file_name = os.path.splitext(file)[0]
            game_param[file_name] = param(fr"Data/Event/Param/{file}")

def load_text():
    global game_text
    game_text = {}
    #Initially populate with event text data if any
    if use_event_data:
        for file in os.listdir(r"Data/Event/Message"):
            file_name = os.path.splitext(file)[0]
            game_text[file_name] = ET.parse(fr"Data/Event/Message/{file}").getroot()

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
    #FIGHTER
    #Some fighter battles are incomplete and need to be fixed
    #Battle data
    for entry in game_param["ui_spirits_battle_db"]["battle_data_tbl"]:
        id = entry["battle_id"].value
        if struct_contains(mod_data["FighterBattle"], id):
            merge_structs(entry, mod_data["FighterBattle"][id])
            entry["stage_type"].value    = "final_stage"
            entry["item_table"].value    = "normal"
            entry["item_level"].value    = "no_item"
            entry["hint1_visible"].value = False
            entry["hint2_visible"].value = False
            entry["hint3_visible"].value = False
    #Enemy data
    for entry in game_param["ui_spirits_battle_db"]["fighter_data_tbl"]:
        id = entry["battle_id"].value
        if struct_contains(mod_data["FighterBattle"], id):
            merge_structs(entry, mod_data["FighterBattle"][id])
            entry["fly_rate"].value            = 1.0
            entry["enable_charge_final"].value = True
            entry["spirit_name"].value         = "none"
            entry["ability1"].value            = "none"
            entry["ability2"].value            = "none"
            entry["ability3"].value            = "none"
    #CUSTOM
    #Apply custom spirits
    existing_spirits = []
    for entry in game_param["ui_spirit_db"]["db_root"]:
        id = entry["ui_spirit_id"].value
        if struct_contains(mod_data["CustomSpirit"], id):
            existing_spirits.append(id)
            merge_structs(entry, mod_data["CustomSpirit"][id])
            patch_text_entry("msg_spirits", f"spi_{mod_data["CustomSpirit"][id]["spirit_string"].value}", mod_data["CustomSpirit"][id]["display_name"].value)
            update_appear_condition(entry)
            change_directory_id(entry["directory_id"].value, mod_data["CustomSpirit"][id]["spirit_slot"].value)
            fix_spirit_stand_pos(id,  mod_data["CustomSpirit"][id]["center_x"].value,      mod_data["CustomSpirit"][id]["center_y"].value)
            fix_spirit_effect_pos(id, mod_data["CustomSpirit"][id]["similar_shape"].value, mod_data["CustomSpirit"][id]["effect_offset_x"].value, mod_data["CustomSpirit"][id]["effect_offset_y"].value)
        #Make added spirit fights rematchable and non-enhanceable
        if struct_contains(mod_data["CustomBattle"], id):
            entry["evolve_src"].value        = "0"
            entry["is_board_appear"].value   = True
            entry["is_rematch_target"].value = True
    #If spirit doesn't exist then create it
    for key, val in mod_data["CustomSpirit"]:
        if not key in existing_spirits:
            add_new_spirit(key)
    #Some spirits have no real battle assigned to them so they need to be fixed
    #Battle data
    for entry in game_param["ui_spirits_battle_db"]["battle_data_tbl"]:
        id = entry["battle_id"].value
        if struct_contains(mod_data["CustomBattle"], id):
            merge_structs(entry, mod_data["CustomBattle"][id])
    #Enemy data
    #Add or remove enemy entries as needed
    new_list = []
    previous_id = ""
    for index, entry in enumerate(game_param["ui_spirits_battle_db"]["fighter_data_tbl"]):
        current_id = entry["battle_id"].value
        if current_id == previous_id:
            count += 1
            if struct_contains(mod_data["CustomBattle"], previous_id):
                if count > len(mod_data["CustomBattle"][previous_id]["enemy"]):
                    continue
        else:
            if struct_contains(mod_data["CustomBattle"], previous_id):
                for subindex in range(len(mod_data["CustomBattle"][previous_id]["enemy"]) - count):
                    new_entry = game_param["ui_spirits_battle_db"]["fighter_data_tbl"][index - 1].clone()
                    merge_battles(new_entry, mod_data["CustomBattle"][previous_id]["enemy"][count + subindex])
                    new_list.append(new_entry)
            count = 1
            previous_id = current_id
        if struct_contains(mod_data["CustomBattle"], current_id):
            merge_battles(entry, mod_data["CustomBattle"][current_id]["enemy"][count - 1])
        new_list.append(entry)
    game_param["ui_spirits_battle_db"]["fighter_data_tbl"].set_list(new_list)
    #CPU personality
    new_list = list(game_param["personality_param"]["cp_personality"])
    for key, val in mod_data["CustomCPU"]:
        new_entry = game_param["personality_param"]["cp_personality"][0].clone()
        new_entry["name"].value = key
        merge_structs(new_entry, val)
        new_list.append(new_entry)
    game_param["personality_param"]["cp_personality"].set_list(new_list)
    #TWEAK
    #Some existing spirits may need quick minor changes
    #Battle data
    for entry in game_param["ui_spirits_battle_db"]["battle_data_tbl"]:
        id = entry["battle_id"].value
        if struct_contains(mod_data["BattleTweak"], id):
            merge_structs(entry, mod_data["BattleTweak"][id])
    #Enemy data
    for entry in game_param["ui_spirits_battle_db"]["fighter_data_tbl"]:
        #Only allow tweaks to the main enemy
        if entry["entry_type"].value != hash("main_type"):
            continue
        id = entry["battle_id"].value
        if struct_contains(mod_data["BattleTweak"], id):
            merge_structs(entry, mod_data["BattleTweak"][id])
    #Skin
    #Adapt the skin colors used in spirit battle to the user's mods
    for entry in game_param["ui_spirits_battle_db"]["fighter_data_tbl"]:
        id = entry["battle_id"].value
        fighter = entry["fighter_kind"].value
        if struct_contains(mod_data["Skin"], fighter) and not struct_contains(mod_data["FighterBattle"], id):
            entry["color"].value = mod_data["Skin"][fighter][entry["color"].value].value
    #MISC
    #Decrease downtime and slightly increase health on the true final boss so that it isn't easier than the standalone versions
    for boss in ["kiila", "darz"]:
        game_param[f"{boss}-duet_param"]["max_hp"]["value_level_min"].value        = 450
        game_param[f"{boss}-duet_param"]["max_hp"]["value_level_max"].value        = 1050
        game_param[f"{boss}-duet_param"]["wait_time_min"]["value_level_min"].value = 150
        game_param[f"{boss}-duet_param"]["wait_time_min"]["value_level_max"].value = 100
        game_param[f"{boss}-duet_param"]["wait_time_max"]["value_level_min"].value = 220
        game_param[f"{boss}-duet_param"]["wait_time_max"]["value_level_max"].value = 180

def add_new_spirit(spirit):
    has_battle = struct_contains(mod_data["CustomBattle"], spirit)
    #Only allow the spirit to use a middle slot if event spirits are in
    max_directory_id = 0
    for entry in game_param["ui_spirit_db"]["db_root"]:
        if entry["directory_id"].value > max_directory_id:
            max_directory_id = entry["directory_id"].value
    max_directory_id = max(max_directory_id, 1520) + 1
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
    if has_battle:
        merge_structs(new_entry, mod_data["CustomBattle"][spirit])
    new_entry["battle_id"].value = spirit
    #Append enemy entry
    param_list = list(game_param["ui_spirits_battle_db"]["fighter_data_tbl"])
    if has_battle:
        for entry in mod_data["CustomBattle"][spirit]["enemy"]:
            param_list.append(param_list[0].clone())
            param_list[-1]["battle_id"].value = spirit
            merge_battles(param_list[-1], entry)
    else:
        param_list.append(param_list[0].clone())
        param_list[-1]["battle_id"].value = spirit
    game_param["ui_spirits_battle_db"]["fighter_data_tbl"].set_list(param_list)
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
    data = []
    entry = get_param_entry_from_name(game_param["ui_spirit_layout_db"]["db_root"], "ui_spirit_layout_id", new_layout)
    effect_num = entry["effect_num"].value
    for index in range(15):
        data.append((entry[f"effect_pos_{index}_x"].value, entry[f"effect_pos_{index}_y"].value))
    entry = get_param_entry_from_name(game_param["ui_spirit_layout_db"]["db_root"], "ui_spirit_layout_id", old_layout)
    entry["effect_num"].value = effect_num
    for index in range(15):
        entry[f"effect_pos_{index}_x"].value = data[index][0] + offset_x
        entry[f"effect_pos_{index}_y"].value = data[index][1] + offset_y

def gather_data():
    #List spirits
    for entry in game_param["ui_spirit_db"]["db_root"]:
        id = entry["ui_spirit_id"].value
        #Fill regular spirit list
        if entry["type"].value in [hash("spirits_type_attack"), hash("spirits_type_support")] and entry["is_rematch_target"].value:
            spirit_list.append(id)
        #Get all summonable spirits
        if entry["summon_sp"].value:
            summonable.append(id)
        #Get all spirit indexes
        spirit_to_index[id] = entry["save_no"].value
        #Get all spirit ranks
        spirit_to_rank[id]  = entry["rank"].value
        #Get all spirit types
        spirit_to_type[id]  = entry["type"].value
        #Get all spirit colors
        spirit_to_color[id] = entry["attr"].value
    #Get all battle powers
    for entry in game_param["ui_spirits_battle_db"]["battle_data_tbl"]:
        spirit_to_power[entry["battle_id"].value] = entry["battle_power"].value
    #Finalize logic list for light maps
    for param in game_param:
        if "map_param" in param and not "dark" in param:
            for entry in game_param[param]["map_spot_tbl"]:
                id = entry["spirit"].value
                if id in spirit_list:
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

def no_dlc_unlock():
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
    game_param["spirits_common"][0x103a9abb0e].value /= 5
    game_param["spirits_common"][0x10fb1464ce].value /= 5
    game_param["spirits_common"][0x1007948b03].value /= 5

def remove_dlc(fighter):
    #Remove DLC fighter from the pool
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
    #Remove DLC spirit
    for dlc in fighter_to_dlc.get(hash(fighter), []):
        if dlc in spirit_list:
            spirit_list.remove(dlc)

def add_dlc_to_map(fighter):
    #Replace a chest by a DLC fighter
    map, spot = fighter_to_spot[hash(fighter)]
    entry = get_param_entry_from_name(game_param[f"spirits_campaign_map_param_{map.decode()}"]["map_spot_tbl"], "hash", spot)
    entry["type"].value         = "spot_type_fighter"
    entry["spirit"].value       = fighter
    entry["battle_id"].value    = "-1"
    entry["sub_type"].value     = 0x16aa11d6c1 if "dark" in map.decode() else 0x17ada7e82e
    entry["item"].value         = ""
    entry["model_degree"].value = 0

def randomize_spirit(b_fighter, b_spirit, b_master, b_boss):
    #Fighter
    fighter_dict = create_fighter_dict()
    values = list(fighter_dict.values())
    random.shuffle(values)
    fighter_replacement = dict(zip(fighter_dict, values))
    #Spirit
    values = [element for element in spirit_list]
    random.shuffle(values)
    spirit_replacement = dict(zip(spirit_list, values))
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
    #This stage ID does not exist in vanilla so it needs to be created
    new_entry = get_param_entry_from_name(game_param["ui_stage_db"]["db_root"], "ui_stage_id", "ui_stage_setting_stage").clone()
    param_list_append(game_param["ui_stage_db"]["db_root"], new_entry)
    new_entry["ui_stage_id"].value           = "ui_stage_result_stage"
    new_entry["name_id"].value               = "ResultStage"
    new_entry["stage_place_id"].value        = "resultstage"
    new_entry["secret_stage_place_id"].value = "resultstage"
    #Increase Giga Bowser's size to make up for the bigger stage
    entry = get_param_entry_from_name(game_param["fighter_param"]["fighter_param_table"], "fighter_kind", "fighter_kind_koopag")
    entry["scale"].value *= 1.5
    game_param["vl"]["param_special_n"][0]["fire_scale_min"].value *= 1.5
    game_param["vl"]["param_special_n"][0]["fire_scale_max"].value *= 1.5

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
            if struct_contains(chosen_gimmick, "floor_place_id"):
                chosen_gimmick["floor_place_id"].value = "preset1"
        for boss in boss_sublist:
            boss_to_gimmick[boss] = chosen_gimmick
    for entry in game_param["ui_spirits_battle_db"]["battle_data_tbl"]:
        if entry["battle_id"].value in boss_to_gimmick:
            merge_structs(entry, boss_to_gimmick[entry["battle_id"].value])
    #Fix the deceptive description for low brow away up
    patch_text_entry("msg_name", "nam_spirits_rule_launch_down",                 "Easier to Launch")
    patch_text_entry("msg_name", "nam_spirits_hint_rule_browawayup_down_all",    "• All fighters are easier to launch")
    patch_text_entry("msg_name", "nam_spirits_hint_rule_browawayup_down_enemy",  "• The enemy is easier to launch")
    patch_text_entry("msg_name", "nam_spirits_hint_rule_browawayup_down_player", "• You are easy to launch")
    #Add text to some of the missing events
    patch_text_entry("msg_name", "nam_spirits_hint_rule_charge_max_all",         "• Everyone will get a Final Smash")
    patch_text_entry("msg_name", "nam_spirits_hint_rule_powerup_jump_up_player", "• You have increased jump power")
    patch_text_entry("msg_name", "nam_spirits_hint_rule_gravity_down_player",    "• You are less affected by gravity")
    patch_text_entry("msg_name", "nam_spirits_hint_rule_speed_wild_player",      "• You are very fast and can't stop quickly")
    patch_text_entry("msg_name", "nam_spirits_hint_rule_sleep_player",           "• You are sleepy")
    patch_text_entry("msg_name", "nam_spirits_hint_rule_dark",                   "• The stage is shrouded in darkness")
    patch_text_entry("msg_name", "nam_spirits_rule_dark",                        "Dark Shift")
    #Add entries for player jump up
    new_list = list(game_param["spirits_battle_event"]["powerup_param"])
    for index in range(3):
        new_list.append(new_list[0].clone())
        new_list[-1]["label"].value            = f"player_jump_up_{"lms"[index]}"
        new_list[-1]["is_player_target"].value = True
        new_list[-1]["is_enemy_target"].value  = False
        new_list[-1]["power_type"].value       = "jump"
        new_list[-1]["value"].value            = new_list[index+9]["value"].value
    game_param["spirits_battle_event"]["powerup_param"].set_list(new_list)
    #Add an entry for 300 damage
    new_entry = game_param["spirits_battle_event"]["damage_param"][0].clone()
    new_entry["label"].value            = "player_xl"
    new_entry["is_player_target"].value = True
    new_entry["is_enemy_target"].value  = False
    new_entry["value"].value            = 300
    param_list_append(game_param["spirits_battle_event"]["damage_param"], new_entry)
    #Add an entry for 300 heal
    new_entry = game_param["spirits_battle_event"]["heal_param"][0].clone()
    new_entry["label"].value            = "player_xl"
    new_entry["is_player_target"].value = True
    new_entry["is_enemy_target"].value  = False
    new_entry["value"].value            = 300
    param_list_append(game_param["spirits_battle_event"]["heal_param"], new_entry)

def is_compatible_gimmick(gimmick, battle_entry):
    #The true ending ignores all events for some reason
    if battle_entry["battle_id"].value == hash("final_stage3"):
        for index in range(3):
            if struct_contains(gimmick, f"event{index + 1}_type"):
                return False
    return True

def split_dark_crazy_fights():
    #Make unique battle ids for the 3 crazy hand fights in the dark realm for gimmick rando
    #Act events
    param_list = list(game_param["spirits_campaign_act_param"]["act_tbl"])
    entry = get_param_entry_from_name(param_list, "hash", 0x134c238f64)
    for char in ['a', 'c']:
        param_list.append(entry.clone())
        param_list[-1]["hash"].value           = f"dark_crazy_{char}_event_1"
        param_list[-1]["next_act_01"].value    = f"dark_crazy_{char}_event_2"
    entry = get_param_entry_from_name(param_list, "hash", 0x16479b1010)
    for char in ['a', 'c']:
        param_list.append(entry.clone())
        param_list[-1]["hash"].value           = f"dark_crazy_{char}_event_2"
        param_list[-1]["event_arg_hash"].value = f"spot_crazy_{char}"
    game_param["spirits_campaign_act_param"]["act_tbl"].set_list(param_list)
    #Battle spots
    param_list = list(game_param["spirits_campaign_map_param_dark"]["map_spot_tbl"])
    entry = get_param_entry_from_name(param_list, "hash", "spot_crazy_b")
    for char in ['a', 'c']:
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
    for char in ['a', 'c']:
        battle_list.append(get_param_entry_from_name(battle_list, "battle_id", "crazy_hand").clone())
        battle_list[-1]["battle_id"].value = f"crazy_hand_{char}"
        fighter_list.append(get_param_entry_from_name(fighter_list, "battle_id", "crazy_hand").clone())
        fighter_list[-1]["battle_id"].value = f"crazy_hand_{char}"
    game_param["ui_spirits_battle_db"]["battle_data_tbl"].set_list(battle_list)
    game_param["ui_spirits_battle_db"]["fighter_data_tbl"].set_list(fighter_list)

def randomize_skill():
    #Get all skill data as tuples
    data = []
    for entry in game_param["ui_campaign_skill_db"]["db_root"]:
        if entry["spirits_ability_id"].value != hash("none"):
            data.append((
                entry["node_index"].value,
                entry["connection0"].value,
                entry["connection1"].value,
                entry["connection2"].value,
                entry["connection3"].value,
                entry["connection4"].value,
                entry["connection_count"].value
            ))
    #Reassign data at random
    for entry in game_param["ui_campaign_skill_db"]["db_root"]:
        if entry["spirits_ability_id"].value != hash("none"):
            chosen = pick_and_remove(data)
            entry["node_index"].value       = chosen[0]
            entry["connection0"].value      = chosen[1]
            entry["connection1"].value      = chosen[2]
            entry["connection2"].value      = chosen[3]
            entry["connection3"].value      = chosen[4]
            entry["connection4"].value      = chosen[5]
            entry["connection_count"].value = chosen[6]

def rebalance_spirit(is_boss_shuffle):
    #SPIRIT
    for entry in game_param["ui_spirit_db"]["db_root"]:
        #Check ID and evolve from
        id     = entry["ui_spirit_id"].value
        origin = entry["evolve_src"].value
        #Get multiplier and rank
        if is_boss_shuffle and id in spirit_to_boss:
            #Get rank difference between original and replacement
            new_boss = spirit_to_boss[id]
            old_boss = all_replacement_invert[new_boss]
            difference = boss_to_properties[old_boss][2] - boss_to_properties[new_boss][2]
            star_num   = rank_to_star[spirit_to_rank[id]] + difference
        elif not id in all_replacement_invert and not origin in all_replacement_invert:
            continue
        elif origin == hash("0"):
            star_num = rank_to_star[spirit_to_rank[all_replacement_invert[id]]]
        else:
            #Get rank difference between original and upgraded
            difference = rank_to_star[spirit_to_rank[id]] - rank_to_star[spirit_to_rank[origin]]
            star_num   = rank_to_star[spirit_to_rank[all_replacement_invert[origin]]] + difference
            #Stars must be in range
            star_num = max(min(star_num, 4), 1)
        #Change rank
        entry["rank"].value = list(rank_to_star)[star_num-1]
        update_appear_condition(entry)
        #Base fighter and master spirits on battle power
        if struct_contains(mod_data["FighterBattle"], id) or id in master_to_properties:
            multiplier = spirit_to_power[all_replacement_invert[id]]/spirit_to_power[id]
        #Base regular spirits on rank
        else:
            multiplier = rank_to_intensity[entry["rank"].value]/rank_to_intensity[spirit_to_rank[id]]
        #Multiply spirit stats
        if entry["type"].value         == hash("spirits_type_attack"):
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
        if entry["battle_id"].value in spirit_override:
            id = spirit_override[entry["battle_id"].value]
        else:
            id = entry["battle_id"].value
        #Skip if not randomized
        if not id in all_replacement_invert:
            continue
        #Base fighter and master spirits on battle power
        if struct_contains(mod_data["FighterBattle"], id) or id in master_to_properties:
            multiplier = spirit_to_power[all_replacement_invert[id]]/spirit_to_power[id]
        #Base regular spirit on rank
        else:
            multiplier = rank_to_intensity[spirit_to_rank[all_replacement_invert[id]]]/rank_to_intensity[spirit_to_rank[id]]
        #Multiply battle stats
        entry["battle_power"].value = round(entry["battle_power"].value * multiplier ** 1.0)
        #Make stats multiples of specific numbers
        entry["battle_power"].value = round(entry["battle_power"].value/100)*100
    #FIGHTER
    for entry in game_param["ui_spirits_battle_db"]["fighter_data_tbl"]:
        #Check ID with potential override
        if entry["battle_id"].value in spirit_override:
            id = spirit_override[entry["battle_id"].value]
        else:
            id = entry["battle_id"].value
        #Skip if not randomized
        if not id in all_replacement_invert:
            continue
        #Base fighter and master spirits on battle power
        if struct_contains(mod_data["FighterBattle"], id) or id in master_to_properties:
            multiplier = spirit_to_power[all_replacement_invert[id]]/spirit_to_power[id]
        #Base regular spirit on rank
        else:
            multiplier = rank_to_intensity[spirit_to_rank[all_replacement_invert[id]]]/rank_to_intensity[spirit_to_rank[id]]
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
    irrelevent = hash_var([
        "",
        "spot_blind_flag_002",
        "spot_blind_flag_013",
        "spot_blind_flag_004",
        "spot_blind_flag_020"
    ])
    remove_list = []
    keep_list   = []
    for param in game_param:
        if "map_param" in param:
            important   = []
            tutorial    = []
            if param == "spirits_campaign_map_param_light":
                #One spot to uncover all clouds
                important.append(hash("sp01_02"))
                for entry in game_param[param]["map_blind_tbl"]:
                    entry["chain_spot_01"].value = "sp01_02"
                    for index in range(9):
                        entry["chain_spot_" + "{:02d}".format(index + 2)].value = ""
                #Button prompt tutorials
                tutorial.append(hash("sp01_01"))
                tutorial.append(hash("fig01_01"))
                tutorial.append(hash("fig01_02"))
                tutorial.append(hash("fig01_03"))
                tutorial.append(hash("fig01_04"))
            if param == "spirits_campaign_map_param_dark":
                #One spot to uncover all top clouds
                important.append(hash("sp52_01"))
                for index in range(7):
                    game_param[param]["map_blind_tbl"][index]["chain_spot_01"].value = "sp52_01"
                    for subindex in range(9):
                        game_param[param]["map_blind_tbl"][index]["chain_spot_" + "{:02d}".format(subindex + 2)].value = ""
                #One spot to uncover all left clouds
                important.append(hash("sp53_01"))
                for index in range(5):
                    game_param[param]["map_blind_tbl"][index + 7]["chain_spot_01"].value = "sp53_01"
                    for subindex in range(9):
                        game_param[param]["map_blind_tbl"][index + 7]["chain_spot_" + "{:02d}".format(subindex + 2)].value = ""
                #One spot to uncover all right clouds
                important.append(hash("sp_54_01"))
                for index in range(5):
                    game_param[param]["map_blind_tbl"][index + 7 + 5]["chain_spot_01"].value = "sp_54_01"
                    for subindex in range(9):
                        game_param[param]["map_blind_tbl"][index + 7 + 5]["chain_spot_" + "{:02d}".format(subindex + 2)].value = ""
            #Remove spirits spots for shorter length
            for entry in game_param[param]["map_spot_tbl"]:
                id = entry["spirit"].value
                remove = False
                #Determine if the spirit must be removed
                if id in keep_list:
                    pass
                elif id in remove_list:
                    remove = True
                elif random.randint(1, 5) <= length:
                    pass
                elif entry["hash"].value in important:
                    pass
                elif struct_contains(mod_data["FighterBattle"], id) or id in spirit_list or id in master_to_properties:
                    remove = True
                #Proceed
                if remove:
                    #Remove spirit from logic
                    for key in spirit_logic:
                        if id in spirit_logic[key][b"spirit"]:
                            spirit_logic[key][b"spirit"].remove(id)
                    #Remove spirit from map
                    entry["type"].value = "spot_type_space"
                    #Keep a random food item if the spirit spawns from event
                    if entry[0x1849e18674].value in irrelevent:
                        entry["sub_type"].value = ""
                    else:
                        entry["sub_type"].value = random.choice(food_type)
                    #Disable the last map event
                    if entry["act_hash_clear"].value == hash(0x1838832598):
                        entry["act_hash_clear"].value = ""
                    #Remove the button promptfor the few tutorial spots
                    if entry["hash"].value in tutorial:
                        entry["act_hash_decide"].value = ""
                    #Remove corresponding master activity too
                    if id in master_to_properties:
                        for index in master_to_properties[id][1]:
                            game_param[param]["map_spot_tbl"][index]["sub_type"].value = ""
                    #Keep spirit status in memory
                    remove_list.append(id)
                else:
                    keep_list.append(id)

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
                        entry["sub_type"].value = master_to_properties[all_replacement[id]][0]
                        for index in master_to_properties[id][1]:
                            game_param[param]["map_spot_tbl"][index]["sub_type"].value = master_to_properties[all_replacement[id]][2]
                #Change the corresponding rewards for boss characters
                if id in map_spot_to_boss:
                    if map_spot_to_boss[id] in all_replacement:
                        #Battle ID must remain the same
                        if entry["battle_id"].value == hash("-1"):
                            entry["battle_id"].value = id
                        entry["spirit"].value = boss_to_properties[all_replacement[map_spot_to_boss[id]]][0]
                        entry["item"].value   = boss_to_properties[all_replacement[map_spot_to_boss[id]]][1]

def randomize_rewards():
    skip_list = []
    for index in range(10):
        skip_list.append(hash("spirit_" + "{:02d}".format(index + 1)))
    #Randomize standard pickups found in chests
    for param in game_param:
        if "map_param" in param:
            for entry in game_param[param]["map_spot_tbl"]:
                if entry["type"].value == hash("spot_type_item") and not entry["item"].value in skip_list:
                    entry["item"].value = random.choice(reward_type)

def patch_requirement(spirit):
    #Determine logic behind key spirits
    barrier = list(spirit_logic)
    barrier.remove(hash("none"))
    random.shuffle(barrier)
    #If a barrier doesn't lock anything append it at the end
    for key in spirit_logic:
        if key == hash("none"):
            continue
        if not spirit_logic[key][b"spirit"]:
            barrier.remove(key)
            barrier.append(key)
    #Assign keys
    for key in barrier:
        spirit_logic[key][b"key"] = pick_and_remove(spirit_logic[hash("none")][b"spirit"])
        #Checking if barrier is locked behind another barrier
        if spirit_logic[spirit_logic[key][b"lock"]][b"spirit"]:
            lock = spirit_logic[key][b"lock"]
        else:
            lock = hash("none")
        spirit_logic[lock][b"spirit"].extend(spirit_logic[key][b"spirit"])
        spirit_logic[lock][b"spirit"] = list(dict.fromkeys(spirit_logic[lock][b"spirit"]))
        spirit_logic[key][b"spirit"].clear()
    #Change blockade spirit requirements to reflect the logic
    for entry in game_param["spirits_campaign_barrier_param"]["barrier_tbl"]:
        id = entry["spirit_01"].value
        if id == hash(""):
            continue
        key = spirit_logic[id][b"key"]
        entry["spirit_01"].value = all_replacement[key] if spirit else key
        for index in range(9):
            entry["spirit_" + "{:02d}".format(index + 2)].value = ""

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
        if all_replacement_invert[id] in summonable:
            #Get number of items required
            item_num   = random.choice(item_num_list)
            common_num = random.choice(common_num_list)
            #Make sure that there is at least one normal spirit
            while common_num > item_num - 1:
                common_num = random.choice(common_num_list)
            #Patch entries
            for index in range(5):
                if index < item_num - common_num:
                    entry[f"summon_item{index + 1}"].value     = random.choice(spirit_list)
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
    for entry in game_param["spirits_campaign_resource_param"][0x11a29ee536]:
        id = entry["type_sub"].value
        if id in master_to_properties_invert:
            element = master_to_properties[all_replacement_invert[master_to_properties_invert[id]]][3].decode()
            entry["obj_model_resource_name"].value       = f"point_spirit_{element}_on"
            entry["obj_model_resource_name_clear"].value = f"point_spirit_{element}_off"
            entry["obj_effect_hash"].value               = f"cp_map_{element}spirits"
            entry["obj_effect_hash_out"].value           = f"cp_map_{element}spirits_release"
    #This however does not affect the intro animations, maybe those are hardcoded

def merge_battles(source_battle, target_battle):
    merge_structs(source_battle, target_battle)
    source_battle["spirit_name"].value = source_battle["battle_id"].value if target_battle["use_spirit"].value else "none"

def patch_text_entry(file, entry, text):
    #Create msbt patches directly when changing a string entry
    try:
        game_text[file]
    except KeyError:
        game_text[file] = ET.Element("xmsbt")
    entry = ET.SubElement(game_text[file], "entry", label=entry)
    ET.SubElement(entry, "text").text = text

def save_param(path):
    for param in game_param:
        game_param[param].save(fr"{path}/{file_to_path[param]}/{param.split("-")[-1]}.prc")

def save_floor(path):
    for item in os.listdir(r"Data/Floor"):
        if os.path.isfile(fr"Data/Floor/{item}"):
            shutil.copyfile(fr"Data/Floor/{item}", fr"{path}/{item}")
        if os.path.isdir(fr"Data/Floor/{item}"):
            shutil.copytree(fr"Data/Floor/{item}", fr"{path}/{item}", dirs_exist_ok=True)

def save_text(path):
    for text in game_text:
        tree = minidom.parseString(ET.tostring(game_text[text])).toprettyxml(encoding="utf-16", indent="    ")
        with open(fr"{path}/ui/message/{text}.xmsbt", "wb") as filewriter:
            filewriter.write(tree)

def save_texture(path):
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
                shutil.copyfile(fr"Data/{input}/spirits_{index}_{image}.bntx", fr"{path}/ui/{output}/spirits/spirits_{index}/spirits_{index}_{image}.bntx")
    #To make outlines:
    #Image dimensions x0.55
    #Content dimensions x0.9
    #Drop shadow grow radius 1
    #Gaussian blur 1.25

def convert_param_to_patch(path):
    for param in game_param:
        vanilla_file = Path(fr"Data/Param/{param}.prc").resolve()
        modded_file = Path(fr"{path}/{file_to_path[param]}/{param.split("-")[-1]}.prc").resolve()
        parcel_exe = Path(resource_path(fr"parcel/parcel{".exe" if IS_WINDOWS else ""}")).resolve()
        subprocess.check_call([parcel_exe, "diff", vanilla_file, modded_file, f"{modded_file}x"])
        os.remove(modded_file)

def reset_spirit(path):
    with open(path, "r+b") as file:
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

def start_spirit(path):
    #Determine starting spirits
    spirit_in_wol = get_spirits_in_wol()
    start_spirits = []
    spirit_pool = [element for element in spirit_list]
    #One primary of each color
    for attr in ["atk", "def", "trw"]:
        chosen = random.choice(spirit_pool)
        while get_current_rank(chosen) != hash("hope") or spirit_to_type[chosen] != hash("spirits_type_attack") or spirit_to_color[chosen] != hash(f"spirits_attr_{attr}") or chosen in spirit_in_wol:
            chosen = random.choice(spirit_pool)
        spirit_pool.remove(chosen)
        start_spirits.append(chosen)
    #Three supports
    for index in range(3):
        chosen = random.choice(spirit_pool)
        while get_current_rank(chosen) != hash("hope") or spirit_to_type[chosen] != hash("spirits_type_support") or chosen in spirit_in_wol:
            chosen = random.choice(spirit_pool)
        spirit_pool.remove(chosen)
        start_spirits.append(chosen)
    #Open save
    with open(path, "r+b") as file:
        #Put spirits in inventory
        file.seek(0x43471C)
        for index, spirit in enumerate(start_spirits):
            file.write(index.to_bytes(4, "little"))
            file.write((0).to_bytes(6, "little"))
            file.write(spirit_to_index[spirit].to_bytes(2, "little"))
            file.write((0).to_bytes(4, "little"))
            file.write((0xFF0E).to_bytes(2, "little"))
            file.write((0).to_bytes(34, "little"))
        #Unlock them in collection
        for spirit in start_spirits:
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
        if id in spirit_list:
            current_list.append(id)
    #Summonable spirits
    for entry in game_param["ui_spirit_db"]["db_root"]:
        if entry["summon_item1"].value != hash("none"):
            current_list.append(entry["ui_spirit_id"].value)
    #Shop spirits
    for index in range(5):
        for entry in game_param["ui_shop_db"][f"shop_spirit_adv_{index + 1}"]:
            id = entry["ui_spirit_id"].value
            if id in spirit_list:
                current_list.append(id)
    return current_list

def update_appear_condition(entry):
    rank_num = rank_to_star[entry["rank"].value]
    entry["appear_conditions"].value = f"conditions_lv{rank_num}"

def get_current_rank(spirit):
    try:
        return spirit_to_rank[all_replacement_invert[spirit]]
    except KeyError:
        return spirit_to_rank[spirit]

def pick_and_remove(array):
    item = random.choice(array)
    array.remove(item)
    return item
