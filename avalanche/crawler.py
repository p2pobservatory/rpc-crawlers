
import os
from datetime import datetime
import requests
import json
import concurrent.futures
import threading

seed = "api.avax.network"

datadir = os.path.join(os.path.dirname(__file__), '../../data/')
dirpath = datadir+'avalanche/'

current_datetime = datetime.now()
formatted_datetime = current_datetime.strftime("%Y%m%d")
formatted_date = formatted_datetime.split('_')[0]

file_lock = threading.Lock()

# if the main data directory does not exist, create it
if not os.path.exists(dirpath):
    # Create the directory
    os.makedirs(dirpath)
    print(f"Directory '{dirpath}' created.")
save_folder = dirpath+'discovered/'
if not os.path.exists(save_folder):
    # Create the directory
    os.makedirs(save_folder)
    print(f"Directory '{save_folder}' created.")
save_folder = dirpath+'active/'
if not os.path.exists(save_folder):
    # Create the directory
    os.makedirs(save_folder)
    print(f"Directory '{save_folder}' created.")
save_folder = dirpath+'crawl_data/'
if not os.path.exists(save_folder):
    # Create the directory
    os.makedirs(save_folder)
    print(f"Directory '{save_folder}' created.")


def query_node(add, timeout=8, retry=0):
    """
    Query a node with the given address
    """
    if(len(add.split(':'))==2):
        #add = add.split(':')[0]+':9650'
        url = f'http://{add}/ext/info'
    else:
        url = f'https://{add}/ext/info'

    try:
        headers = {"Content-Type": "application/json"}
        payload = {"jsonrpc": "2.0","id": 1,"method": "info.peers", "params": []}
        #url = f'https://{add}/ext/info'
        #response = requests.get(url, verify=False, timeout=timeout)
        response = requests.post(url, headers=headers, data=json.dumps(payload), timeout=timeout)

        if response.status_code == 200:
            # Parse response as a list of known nodes
            data = response.json()['result']  # Expecting the response to be a JSON list of "ip:port
            print('learned about '+str(data['numPeers'])+' new peers')
            peers = [p['publicIP'] for p in data['peers']] #returns a list of ip:ports
            return peers, data
        else:
            print(f"Non-200 response from {add} - Status code: {response.status_code}")
            if(retry<3):
                return query_node(add, 4, retry+1)
    except Exception as e:
        err = f"Error querying {add} - {e}"
        if(retry<3):
            return query_node(add, 4, retry+1)
    return [],[]

def crawl_nodes(initial_nodes, timeout=8):
    """
    Crawl nodes starting from the initial set of nodes.
    """
    queried_nodes = []  # To keep track of already queried nodes
    to_query = set(initial_nodes)  # Nodes left to query

    responsive_nodes = []
    f_node_data = 'avalanche_node_responses_'+formatted_datetime+'.json'
    save_dir = dirpath+'crawl_data/'+formatted_date+'/'
    if not os.path.exists(save_dir):
        # Create the directory
        os.makedirs(save_dir)
        print(f"Directory '{save_dir}' created.")

    while to_query:
        print(f"Nodes remaining to query: {len(to_query)}, nodes queried: {len(queried_nodes)}, nodes responded: {len(responsive_nodes)}")
        current_batch = list(to_query)  # Convert to list for parallel processing
        to_query.clear()  # Clear to_query for this batch

        queried_nodes += current_batch
        with concurrent.futures.ThreadPoolExecutor(max_workers=200) as executor:
            future_to_node = {
                executor.submit(query_node, ip, timeout): ip
                for ip in current_batch
            }

            for future in concurrent.futures.as_completed(future_to_node):
                ip = future_to_node[future]
                try:
                    new_nodes,data = future.result()
                    if(len(new_nodes) != 0):
                       with file_lock:
                            with open(save_dir+f_node_data, "a") as f:
                                f.write(f"{ip},{json.dumps(data)}\n")
                       responsive_nodes.append(ip)

                    # Add new nodes to the to_query set, ensuring uniqueness
                    for new_ip in new_nodes:
                        if new_ip  not in queried_nodes:
                            to_query.add(new_ip)
                            to_query.add(new_ip.split(':')[0]+':9650')
                except Exception as e:
                    print(f"Error processing node {ip} - {e}")
    f_disc = 'avalanche_discovered_'+ formatted_datetime+'.json'
    save_dir = dirpath+'discovered/'+formatted_date+'/'
    if not os.path.exists(save_dir):
        # Create the directory
        os.makedirs(save_dir)
        print(f"Directory '{save_dir}' created.")
    with open(save_dir+f_disc, "w") as f:
        for ip in sorted(list(queried_nodes)):
            f.write(f'{ip}\n')

    f_disc = 'avalanche_active_'+ formatted_datetime+'.json'
    save_dir = dirpath+'active/'+formatted_date+'/'
    if not os.path.exists(save_dir):
        # Create the directory
        os.makedirs(save_dir)
        print(f"Directory '{save_dir}' created.")
    with open(save_dir+f_disc, "w") as f:
        for ip in sorted(list(responsive_nodes)):
            f.write(f'{ip}\n')

    print("Crawling complete.")
    print(f"Nodes discovered: {len(queried_nodes)}, nodes responded: {len(responsive_nodes)}")
    return queried_nodes

if __name__ == "__main__":
    seed = ['api.avax.network']
    try:
        files = sorted(os.listdir(dirpath+'active/'))
    except:
        files = []
    if(len(files) > 0):
        with open(dirpath+'active/'+files[-1], "r") as f:
            for line in f.readlines():
                seed.append(line[:-1])
    crawl_nodes(seed)


#addr = [(x.split(':')[0],x.split(':')[1]) for x in queried if len(x.split(':'))==2]
#print(ping_all(addr))
