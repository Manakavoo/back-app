import re
from youtube_transcript_api import YouTubeTranscriptApi
from pytube import YouTube
import pandas as pd
import csv

def extract_transcript(video_id):
    try:
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        transcript = " ".join([entry['text'] for entry in transcript_list])
        return transcript
    except Exception as e:
        print(f"Error extracting transcript for video ID {video_id}: {e}")
        return None


def extract_explanations(df):
  all_explanations = []

  for index, row in df.iterrows():
    video_id = row['video_id']
    transcript = extract_transcript(video_id)

    if transcript:
      # explanation = get_explanation_from_transcript(transcript)  # You need to define this function
      explanation = transcript  # For now, just storing the entire transcript
      all_explanations.append([video_id, explanation])
    else:
      all_explanations.append([video_id, None])

  # Create a Pandas DataFrame from the explanations
  explanations_df = pd.DataFrame(all_explanations, columns=['video_id', 'explanation'])
  return explanations_df

def get_explanation_from_transcript(transcript, keywords):
  explanations = []
  for keyword in keywords:
    matches = re.findall(f".*{keyword}.*", transcript, re.IGNORECASE)
    explanations.extend(matches)
  return explanations

# Example usage:
def context():
    # keywords = ["machine learning", "definition", "model", "algorithm"]

    # Get your video DataFrame (video_data)
    video_data = pd.read_csv('data/Video_Details.csv')

    # Extract explanations using your defined functions
    explanations_df = extract_explanations(video_data)

    # Merge explanations with original data
    video_data = pd.merge(video_data, explanations_df, on='video_id', how='left')
    video_data.to_csv('data/Video_Details_with_explanations.csv', index=False, encoding='utf-8-sig')  # Store in a new CSV file

    print("Explanations extracted and saved to Video_Details_with_explanations.csv")