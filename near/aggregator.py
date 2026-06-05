# for quick crawls that are done hourly, at 11.30pm:
# - take all crawls from the day get unique set of discovered and active nodes
# - save to a single folder

import os
from datetime import datetime

# path = "../data_new/"
path = os.path.join(os.path.dirname(__file__), '../../data/')


current_datetime = datetime.now()
formatted_datetime = current_datetime.strftime("%Y%m%d")


def daily_set(protocol):
    datadir = path+protocol+"/discovered/"
    # read in hourly discovered list and make a daily file of the unique set

    daydir = sorted(next(os.walk(datadir))[1])[-1]
    files = os.listdir(datadir+daydir)

    all_discovered = []
    for f in files:
        with open(datadir+daydir+"/"+f,"r") as f_in:
            for line in f_in.readlines():
                all_discovered.append(line[:-1])
    all_discovered = sorted(list(set(all_discovered)))

    with open(datadir+protocol+'_discovered_'+ formatted_datetime+'.json','w') as f_out:
        for ip in all_discovered:
            f_out.write(f'{ip}\n')

    datadir = path+protocol+"/active/"
    # read in hourly active list and make a daily file of the unique set

    daydir = sorted(next(os.walk(datadir))[1])[-1]
    files = os.listdir(datadir+daydir)

    all_active = []
    for f in files:
        with open(datadir+daydir+"/"+f,"r") as f_in:
            for line in f_in.readlines():
                all_active.append(line[:-1])
    all_active = sorted(list(set(all_active)))

    with open(datadir+protocol+'_active_'+ formatted_datetime+'.json','w') as f_out:
        for ip in all_active:
            f_out.write(f'{ip}\n')


if __name__ == "__main__":
    daily_set('near')
