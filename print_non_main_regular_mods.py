from common import fetch_handler, file_helper, reference, src_helper, tool, constants
import time


script_start = time.perf_counter()

FORCE_FETCH = False

MAIN_MODS = {
     'zxzlkr08', #AndrewSM64
     '68wzrnv8', #aussieadam
     'qxkrpqm8', #Dackage
     'kj957778', #DJ_Tala
     'pj0n70m8', #FrostyZako
     'v8lyv4jm', #MarvJungs
     'qjopronx' #Tomatobird8
}


if __name__ == '__main__':
    data = fetch_handler.get_series_info(constants.MAIN_SERIES, FORCE_FETCH)
    data.extend(fetch_handler.get_series_info(constants.SECONDARY_SERIES, FORCE_FETCH))

    for game_data in data:
        non_main_regular_mods = []

        for mod_id, mod_type in game_data['moderators'].items():
            if mod_id not in MAIN_MODS and mod_type == 'moderator':
                name = fetch_handler.get_user_name(mod_id)
                non_main_regular_mods.append(name)

        if non_main_regular_mods:
                print(f"{game_data['abbreviation']} has non-main regular mods of {non_main_regular_mods}")

    script_end = time.perf_counter()
    print(f"\nElapsed time: {script_end - script_start:.2f} seconds")
    