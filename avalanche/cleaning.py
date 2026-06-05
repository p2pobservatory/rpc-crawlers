from datetime import datetime, timedelta
from sys import argv
import os
import shutil

CURRENCIES = ["avalanche"]


def compress_crawldata(today,direc):
    today_obj = datetime.strptime(today, '%Y%m%d')
    three_days_ago = (today_obj - timedelta(days=1)).strftime("%Y%m%d")
    # Define the path to the directory
    for currency in CURRENCIES:
        directory_path = direc+f"{currency}/crawl_data"
        sub_dir_list = [name for name in os.listdir(directory_path)
                        if os.path.isdir(os.path.join(directory_path, name))]

        for sub_dir in sub_dir_list:
            #if(sub_dir < three_days_ago):
            if(True):
                full_path = direc+f"{currency}/crawl_data/{sub_dir}"
                print(f"compress {full_path}")
                shutil.make_archive(full_path, 'gztar', full_path)
                # delete the sub_dir
                shutil.rmtree(full_path)

# Workflow
def main():
    if len(argv) > 1:
        direc = argv[1]
    else:
        # Default to relative path similar to other scripts
        direc = os.path.join(os.path.dirname(__file__), '../../data/')
    
    if(direc[-1]!= '/'):
        direc = direc + '/'
    today = datetime.today().date().strftime("%Y%m%d")
    yesterday = (datetime.today().date() - timedelta(days=1)).strftime("%Y%m%d")
    print(f"today: {today}")

    print("\n Compressing peer tables \n")
    compress_crawldata(today,direc)

if __name__ == "__main__":
    main()
