# query the  IC registery for all online nodes

import os
import requests
from datetime import datetime
import json

# datadir = '../data_new/'
datadir = os.path.join(os.path.dirname(__file__), '../../data/')
dirpath = datadir+'icp/'


current_datetime = datetime.now()
formatted_datetime = current_datetime.strftime("%Y%m%d_%H")
formatted_date = formatted_datetime.split('_')[0]


if not os.path.exists(dirpath):
    # Create the directory
    os.makedirs(dirpath)
    print(f"Directory '{dirpath}' created.")

url = "https://ic-api.internetcomputer.org/api/v3/nodes"
params = {
    "include_status": ["DOWN", "UP", "UNASSIGNED", "DISABLED", "DEGRADED"],
    "include_node_type": ["REPLICA","API_BOUNDARY"],
    "format": "json"
}
headers = {"accept": "application/json"}

data = []
tries = 0
while(tries<3):
    response = requests.get(url, params=params, headers=headers)

    if response.status_code == 200:
        data = response.json()['nodes']
        break
    tries +=1


## get list of validators
save_folder = dirpath+'nodes/'
if not os.path.exists(save_folder):
    # Create the directory
    os.makedirs(save_folder)
    print(f"Directory '{save_folder}' created.")

ips = []
f_nodes = 'icp_nodes_'+formatted_date+'.json'
with open(save_folder+f_nodes, 'w') as f:
    for node in data:
        ip = node['ip_address']
        ips.append(ip)
        f.write(json.dumps(node)+'\n')

## get list of validators
save_folder = dirpath+'ips/'
if not os.path.exists(save_folder):
    # Create the directory
    os.makedirs(save_folder)
    print(f"Directory '{save_folder}' created.")

ips = sorted(list(set(ips)))
f_ip = 'icp_ips_'+formatted_date+'.json'
with open(save_folder+f_ip, 'w') as f:
    for ip in ips:
        f.write(ip+'\n')
