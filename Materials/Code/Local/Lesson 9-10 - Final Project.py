#<Title> Python for AI Machine Learning and Big Data (Level 4)
#<Header 1> Lesson 9-10 - Final Project
#<Body> Practice loading image and tabular data for your final project.

#<Cell 1> Import Tools
# Path builds file paths. The tempfile tools keep downloaded and extracted files separate.
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp
from urllib.request import urlretrieve
from zipfile import ZipFile

# pandas reads CSV files into DataFrames for inspection and analysis.
import pandas as pd

#<Cell 2> Locate the Course Datasets
# Change these links to use a different image ZIP or CSV for your project.
image_dataset_url = "https://raw.githubusercontent.com/renashall/Python-L4-AI-ML-Big-Data/main/Materials/Datasets/Lessons/weather-classification.zip"
csv_dataset_url = "https://raw.githubusercontent.com/renashall/Python-L4-AI-ML-Big-Data/main/Materials/Datasets/Lessons/body-performance.csv"

#<Cell 3> Choose and Extract an Image Dataset
# Use this example for a project that works with images from a ZIP archive.
# Extract the image folders to a fresh directory and print its path for later use.
with TemporaryDirectory() as download_dir:
    archive_path = Path(download_dir) / image_dataset_url.rsplit("/", 1)[-1]
    urlretrieve(image_dataset_url, archive_path)
    data_dir = Path(mkdtemp(prefix="weather-classification-"))
    with ZipFile(archive_path) as archive:
        archive.extractall(data_dir)

print(f"Images extracted to {data_dir}")

#<Cell 4> Choose and Inspect a CSV Dataset
# Use this example for a project that works with tabular data. Read the CSV and inspect its columns.
data = pd.read_csv(csv_dataset_url)

print(data)
