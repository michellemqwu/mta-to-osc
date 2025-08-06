from nyct_gtfs import NYCTFeed
from datetime import datetime
import time 
from pythonosc.udp_client import SimpleUDPClient

mta_api_key = ""

def getClosestTrains(trains, line_id, stop_id):
    all_data = []
    now = datetime.now()
    for train in trains:
        for stop in train.stop_time_updates:
            if stop.stop_id == stop_id and stop.arrival:
                delta = now - stop.arrival  
                all_data.append([line_id, delta.seconds])
    all_data = min(all_data, key=lambda x: x[1])
    return all_data

client = SimpleUDPClient("127.0.0.1", 4560)

feed = NYCTFeed("A", api_key=mta_api_key)

while True:
    trainsA = feed.filter_trips(line_id=["A"], headed_for_stop_id=["A31S"], underway=True)
    closest = getClosestTrains(trainsA, "A", "A31S")

    trainsC = feed.filter_trips(line_id=["C"], headed_for_stop_id=["A31S"], underway=True)
    closest += getClosestTrains(trainsC, "C", "A31S")

    trainsC = feed.filter_trips(line_id=["E"], headed_for_stop_id=["A31S"], underway=True)
    closest += getClosestTrains(trainsC, "E", "A31S")
    
    if closest:
        print("sending to sonic pi")
        client.send_message("/mta/arrival", closest)
    else:
        print("No upcoming trains found.")
    
    time.sleep(5) 


