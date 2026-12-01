from common import fetch_handler, file_helper, reference, src_helper, tool
from datetime import datetime, timezone, timedelta
import time


script_start = time.perf_counter()

FORCE_FETCH = False

runs = []
valid_runs = []
invalid_runs = []

VERSIONLESS_CATEGORY_IDS = [
    'wk631opk', #plutonium 61 star
    '5dwny80d', #plutonium 101 star
    'rkl4qvwd', #dark matter 41 star
    '9kv5my0d' #dark matter 80 star
]

SM74_CATEGORY_IDS = [
    'w20pe5vk', #sm74 10 star
    'wdmzm7x2', #sm74 110 star
    'vdo0pn1d' #sm74 151 star
]

SM74_VERSION_LIST_ID = '68kw3y82'
SM74_V1_13_ID = 'ln87om6l'

start_time = datetime(year=2026, month=10, day=3, hour=4, minute=50, tzinfo=timezone.utc)
end_time = datetime(year=2026, month=12, day=1, hour=11, minute=0, tzinfo=timezone.utc)
    

def process_versionless_category_run_list(category_id):    
    category_runs = fetch_handler.get_category_run_list(category_id, FORCE_FETCH)

    for run in category_runs:
        runs.append(run)
        
        if start_time <= run.time_submitted <= end_time and run.verify_status == 'verified':
            valid_runs.append(run)

        else:
            invalid_runs.append(run)


def process_versioned_category_run_list(category_id, version_list_id, version_id):
    category_runs = fetch_handler.get_category_run_list(category_id, FORCE_FETCH)
    
    for run in category_runs:
        runs.append(run)
        
        if (start_time <= run.time_submitted <= end_time
            and run.verify_status == 'verified'
            and run.values[version_list_id] == version_id):
                valid_runs.append(run)

        else:
            invalid_runs.append(run)


def print_verify_stats():
    sum = timedelta()
    sum_without_self_verify = timedelta()
    count_without_self_verify = 0
    longest_verify_time = timedelta() 

    for run in valid_runs:
        time_to_verify = run.time_verified - run.time_submitted

        sum += time_to_verify

        if run.solo_player_id != run.verifier_id:
            sum_without_self_verify += time_to_verify
            count_without_self_verify += 1

        if time_to_verify > longest_verify_time:
            longest_verify_time = time_to_verify
            

    average_all = sum / len(valid_runs)
    average_without_self_verify = sum_without_self_verify / count_without_self_verify

    lines = []
    lines.append(f'verified runs {len(valid_runs)}')
    lines.append(f'non self-verify runs {count_without_self_verify}')
    lines.append(f'average time to verify (all runs): {tool.get_formatted_time_delta_hours_minutes(average_all)}')
    lines.append(f'average time to verify (excluding self-verify): {tool.get_formatted_time_delta_hours_minutes(average_without_self_verify)}')
    lines.append(f'longest verify time: {longest_verify_time}')

    print('\n'.join(lines))

    
def make_files_for_runs(runs, file_name):
    df = tool.get_data_frame_for_run_list(runs)
    file_helper.make_csv_file_from_data_frame(df, f'output/{file_name}.csv')
    
    file_helper.make_text_file(df.groupby('game_name').size().to_string(header=False), f'output/{file_name} - runs per game.txt')
    file_helper.make_text_file(df.groupby('category_name').size().to_string(header=False), f'output/{file_name} - runs per category.txt')
    file_helper.make_text_file(df.groupby('solo_player_name').size().to_string(header=False), f'output/{file_name} - runs per player.txt')
    file_helper.make_text_file(df.groupby('verifier_name').size().to_string(header=False), f'output/{file_name} - runs per verifier.txt')

    file_helper.make_text_file(df.groupby('category_name')['solo_player_name'].nunique().to_string(header=False), f'output/{file_name} - unique players per category.txt')
    file_helper.make_text_file(df.groupby('game_name')['solo_player_name'].nunique().to_string(header=False), f'output/{file_name} - unique players per game.txt')

    
if __name__ == '__main__':    
    for category_id in VERSIONLESS_CATEGORY_IDS:
        process_versionless_category_run_list(category_id)

    for category_id in SM74_CATEGORY_IDS:
        process_versioned_category_run_list(category_id, SM74_VERSION_LIST_ID, SM74_V1_13_ID)
    
    make_files_for_runs(valid_runs, 'valid_runs')
    make_files_for_runs(invalid_runs, 'invalid_runs')
    make_files_for_runs(runs, 'runs')

    print_verify_stats()
    
    script_end = time.perf_counter()
    print(f"\nElapsed time: {script_end - script_start:.2f} seconds")
    