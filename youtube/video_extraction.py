

import re
import csv
import os
from datetime import timedelta
from urllib.parse import urlparse, parse_qs
from googleapiclient.discovery import build # type: ignore

API_KEY = "AIzaSyBrgPFYKcDmx7hehAleaDPYXKFgqR6ELZo"
folder_path = 'data/'


def sanitize_filename(filename):
    return re.sub(r'[<>:"/\\|?*\x00-\x1F ]', '_', filename)

def get_video_id_from_url(url):
    parsed_url = urlparse(url)
    if parsed_url.hostname == 'youtu.be':
        return parsed_url.path[1:]
    elif parsed_url.hostname in ('www.youtube.com', 'youtube.com'):
        if parsed_url.path == '/watch':
            return parse_qs(parsed_url.query).get('v', [None])[0]
        elif parsed_url.path[:7] == '/embed/':
            return parsed_url.path.split('/')[2]
        elif parsed_url.path[:3] == '/v/':
            return parsed_url.path.split('/')[2]
        elif parsed_url.path[:8] == '/shorts/':
            return parsed_url.path.split('/')[2]
    return None

def parse_duration(duration_str):
    duration_pattern = re.compile(r'PT(\d+H)?(\d+M)?(\d+S)?')
    match = duration_pattern.match(duration_str)
    if match:
        hours = int(match.group(1)[:-1]) if match.group(1) else 0
        minutes = int(match.group(2)[:-1]) if match.group(2) else 0
        seconds = int(match.group(3)[:-1]) if match.group(3) else 0
        return timedelta(hours=hours, minutes=minutes, seconds=seconds)
    return None

def search_videos_by_topic(youtube, query, max_results=3):
    search_response = youtube.search().list(
        part="snippet",
        q=query,
        type="video",
        maxResults=max_results,
        order="viewCount",  # Order by popularity (view count)
        relevanceLanguage="en",  # English language preference
        videoDuration="long",  # Medium or long duration
        videoCategoryId="27"  # Education category ID
    ).execute()
    return [item['id']['videoId'] for item in search_response['items']]

def get_trending_videos(region_code='IN', max_results=3):
    youtube = build("youtube", "v3", developerKey=API_KEY,cache_discovery=False)
    request = youtube.videos().list(
        part='snippet,statistics',
        chart='mostPopular',
        regionCode=region_code,
        maxResults=max_results
    )
    response = request.execute()
    video_ids = [item['id'] for item in response['items']]
    return video_ids
    # return response


def retrieve_video_details(youtube, video_id,topic=None):
    video_response = youtube.videos().list(
        part="snippet,statistics,contentDetails",
        id=video_id
    ).execute()

    if not video_response["items"]:
        return None

    video_details = video_response["items"][0]

    snippet = video_details.get("snippet", {})
    content_details = video_details.get("contentDetails", {})
    statistics = video_details.get("statistics", {})

    video_data = {
        
        'video_id': video_id,
        'publishedAt': snippet.get("publishedAt", ""),
        'channelId': snippet.get("channelId", ""),
        'title': snippet.get("title", ""),
        'description': snippet.get("description", ""),
        'thumbnails': snippet.get("thumbnails", ""),
        'channelTitle': snippet.get("channelTitle", ""),
        'tags': ",".join(snippet.get("tags", [])),
        'categoryId': snippet.get("categoryId", ""),
        'liveBroadcastContent': snippet.get("liveBroadcastContent", ""),
        'defaultAudioLanguage': snippet.get("defaultAudioLanguage", ""),
        'duration': content_details.get("duration", ""),
        'dimension': content_details.get("dimension", ""),
        'definition': content_details.get("definition", ""),
        'caption': content_details.get("caption", ""),
        'licensedContent': content_details.get("licensedContent", ""),
        'contentRating': content_details.get("contentRating", ""),
        'projection': content_details.get("projection", ""),
        'viewCount': statistics.get("viewCount", 0),
        'likeCount': statistics.get("likeCount", 0),
        'favoriteCount': statistics.get("favoriteCount", 0),
        'commentCount': statistics.get("commentCount", 0),
        'topic':topic
    }

    return video_data


def load_existing_data(file_path, key_field):
    existing_data = {}
    if os.path.exists(file_path):
        with open(file_path, mode="r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            for row in reader:
                existing_data[row[key_field]] = row
    return existing_data

def save_to_csv(file_path, data, fieldnames, key_field):
    existing_data = load_existing_data(file_path, key_field)
    
    # Update existing data with new data
    for item in data:
        key = item[key_field]
        if key in existing_data:
            existing_data[key].update(item)
        else:
            existing_data[key] = item

    with open(file_path, mode="w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(existing_data.values())

    return None
  
def youtube_data_collection(topic:str=None, limit=4):
    print("data collection initiated...")
    if not topic:
        print("Topic parameter not given...")
        return False
    youtube = build("youtube", "v3", developerKey=API_KEY,cache_discovery=False)
    g_topic=topic
    topic= sanitize_filename(topic)
    if topic=='trending':
        video_ids = get_trending_videos('IN',limit)
    else:
        video_ids = search_videos_by_topic(youtube, topic, max_results=limit)
    

    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
    
    video_details_list = []
    for video_id in video_ids:
        video_details = retrieve_video_details(youtube, video_id,g_topic)
        if video_details:
            video_details_list.append(video_details)
            try:
                sanitized_title = sanitize_filename(video_details['title'])
            except Exception as e:
                print(f"Skipping comments for video ID {video_id} due to error: {e}")

    video_details_file = os.path.join(folder_path, 'Video_Details.csv')
    save_to_csv(video_details_file, video_details_list, [
        'video_id', 'publishedAt', 'channelId', 'title', 'description', 'thumbnails', 'channelTitle',
        'tags', 'categoryId', 'defaultAudioLanguage', 'duration', 'viewCount',
        'likeCount','topic'
    ], 'video_id')


    print(f"Video details have been updated for topic: {topic}")
    print("data collection done..")
    return topic


topic_list=["machine learning by Khan Academy","Data science Khan Academy","deep learning Khan Academy","Large language model Khan Academy","web developement Khan Academy","natural language processing Khan Academy"]

for topic in topic_list:
    youtube_data_collection(topic)

