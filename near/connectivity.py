# go through list of discovered nodes and send a HTTPs get HEAD request as a ping

import os
from datetime import datetime
import requests
import json
import concurrent.futures
import urllib3
import threading
import requests
import socket


# Suppress SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
file_lock = threading.Lock()

default_ports = ['3030','24567']

datadir = os.path.join(os.path.dirname(__file__), '../../data/')
dirpath = datadir+'near/'

current_datetime = datetime.now()
formatted_datetime = current_datetime.strftime("%Y%m%d %H")
formatted_date = formatted_datetime.split(' ')[0]

# if the main data directories do not exist, create them
if not os.path.exists(dirpath):
    # Create the directory
    os.makedirs(dirpath)
    print(f"Directory '{dirpath}' created.")

save_folder = dirpath+'responded_peerList/'
if not os.path.exists(save_folder):
    # Create the directory
    os.makedirs(save_folder)
    print(f"Directory '{save_folder}' created.")

save_folder = dirpath+'pinged_peerList/'
if not os.path.exists(save_folder):
    # Create the directory
    os.makedirs(save_folder)
    print(f"Directory '{save_folder}' created.")

def query_status(add, timeout=8):
    """
    Query a node with the given address (IP:port) with a GET request for the /status
    a "healthy" node should respond only with a {'info':{}} pretty empty message
    """
    try:
        headers = {"Content-Type": "application/json"}
        payload = {"jsonrpc": "2.0","id": "dontcare","method": "status", "params": []}
        url = f'http://{add}'
        response = requests.post(url, headers=headers, data=json.dumps(payload), timeout=timeout)
        if response.status_code == 200:
            # Parse response as a list of known nodes
            data = response.json()['result']  # Expecting the response to be a JSON list of "ip:port
            return (add,data,1)
        else:
            #print(f"Non-200 response from {add}:{port} - Status code: {response.status_code}")
            return (add,response.status_code,0)
    except Exception as e:
        err = f"Error querying {add} - {e}"
        #print(err)
        return (add,err,0)
    return (add,None,0)

def tcp_ping(host, port, timeout=8):
    """
    Attempt to establish a TCP connection to the specified host and port.

    Args:
        host (str): The target hostname or IP address.
        port (int): The target port.
        timeout (int): Timeout in seconds for the connection attempt.

    Returns:
        bool: True if the connection is successful, False otherwise.
    """
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return (host,port, True)
    except (socket.timeout, ConnectionRefusedError, socket.error):
        return (host,port,False)

# in-protocol query for all nodes in parallel
def query_all(addresses, timeout = 8,max_workers= 200):
    # save all nodes that return the empty data as active, and the ones that return something else save what that is in another file
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(query_status, host, timeout) for host in addresses]
        for future in futures:
            results.append(future.result())
    # create directory and save to file
    f_ping = 'near_response_'+ formatted_datetime+'.json'
    f_err = 'near_error_'+ formatted_datetime+'.json'
    dir = dirpath+'responded_peerList/'+formatted_date+'/'
    if not os.path.exists(dir):
        # Create the directory
        os.makedirs(dir)
        print(f"Directory '{dir}' created.")

    f_response = open(dir+f_ping, "w")
    f_error = open(dir+f_err,'w')
    for ip,out,conn in sorted(results):
        if conn:
            f_response.write(f'{ip}\t{out}\n')
        else:
            f_error.write(f'{ip}\t{out}\n')


# in-protocol ping for all nodes in parallel
def ping_all(addresses, timeout = 8, max_workers= 200):
    """
    Ping a list of addresses in parallel using TCP
    """
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(tcp_ping, host, port, timeout) for host, port in addresses]
        for future in futures:
            result = future.result()
            if(result[2]):
                results.append(result)
    # create directory and save to file
    f_ping = 'near_ping_'+ formatted_datetime+'.json'
    dir = dirpath+'pinged_peerList/'+formatted_date+'/'
    if not os.path.exists(dir):
        # Create the directory
        os.makedirs(dir)
        print(f"Directory '{dir}' created.")
    with open(dir+f_ping, "w") as f:
        for ip,port,bool in sorted(results):
            f.write(f'{ip}:{port}\n')


if __name__ == "__main__":

    # read in the latest crawl data and make list of ip,port with also the default ports
    dir = 'discovered/'
    files = sorted(os.listdir(dirpath+dir))
    nodes = []
    with open(dirpath+dir+files[-1], "r") as f:
        for line in f.readlines():
            nodes.append(tuple(line[:-1].split(':')))

    all_nodes = set(nodes)
    for ip,port in nodes:
        for p in default_ports:
            all_nodes.add((ip,p))
    all_nodes = list(set(all_nodes))
    ping_all(list(all_nodes)) #ping all
    all_nodes = [ip+':'+port for ip,port in all_nodes]
    query_all(list(all_nodes)) #query all
