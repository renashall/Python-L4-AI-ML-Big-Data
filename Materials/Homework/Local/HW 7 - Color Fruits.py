#<Title> Python for AI Machine Learning and Big Data (Level 4)
#<Header 1> HW 7 - Color Fruits
#<Body> Extract red, green, and blue pixel values from fruit photos, then train a classifier and inspect its mistakes.
#<Body>
#<Body> Upload `fruits-images-dataset.zip` through the Colab Files pane before running Cell 2 while the course ZIP is pending publication on GitHub.

#<Cell 1> Import Tools
# Python's standard library locates and unpacks the images and writes the feature CSV.
import csv
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve
from zipfile import ZipFile

# Pillow processes images, Matplotlib displays them, and pandas reads the feature table.
from PIL import Image
from matplotlib import pyplot as plt
import pandas as pd
# scikit-learn splits the data, trains the classifier, and measures accuracy.
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

#<Cell 2> Extract the Fruit Image Dataset
#<Colab Replace> dataset_dir = Path(".")
dataset_dir = Path(__file__).resolve().parents[2] / "Datasets" / "Lessons"
archive_url = "https://raw.githubusercontent.com/renashall/Python-L4-AI-ML-Big-Data/main/Materials/Datasets/Lessons/fruits-images-dataset.zip"
archive_path = dataset_dir / "fruits-images-dataset.zip"
archive_root = "fruits-images-dataset"
# The original lesson archive is still available in older checkouts.
if not archive_path.is_file():
    archive_path = dataset_dir / "Fruit-Images-Dataset.zip"
    archive_root = "Fruit-Images-Dataset-master"
# Keep the extracted images and generated CSV together in a temporary directory.
workspace = TemporaryDirectory()
work_dir = Path(workspace.name)

# Use a course copy when available because the fruit ZIP is pending publication.
if not archive_path.is_file():
    archive_path = work_dir / "fruits-images-dataset.zip"
    urlretrieve(archive_url, archive_path)
    archive_root = "fruits-images-dataset"

with ZipFile(archive_path) as archive:
    archive.extractall(work_dir)

#<Cell 3> Define RGB Image Features
# Resize every image to the same dimensions so each one has the same number of features.
size = 64
num_features = size * size * 3


def get_img(file_path):
    with Image.open(file_path) as image:
        resized = image.convert("RGB").resize((size, size))

    # Put all red values first, followed by green and blue, in one feature row.
    red, green, blue = resized.split()
    return list(red.getdata()) + list(green.getdata()) + list(blue.getdata())

#<Cell 4> Preview an Original and Resized Image
trainPath = work_dir / archive_root / "Training"

def show_img(img_path, resize=True):
    with Image.open(img_path) as source:
        image = source.convert("RGB")

    if resize:
        image = image.resize((size, size), Image.Resampling.BOX)

    plt.imshow(image)
    plt.axis("off")
    plt.show()

filePath = trainPath / "Apple Granny Smith" / "0_100.jpg"

print("original")
show_img(filePath, resize=False)
print("resized")
show_img(filePath)

#<Cell 5> Define the Feature CSV Writer
# Save one row per image with its pixel values, numeric class label, and filename.
def writeFeaturesData(samplePath, csv_write, class_name, label, max_files):
    writer = csv_write
    fileNameList = os.listdir(samplePath)
    for i, sampleFile in enumerate(fileNameList):
        if i < max_files:
            try:
                currentPath = samplePath + "/" + sampleFile
                data = get_img(currentPath)
                featuresRow = data + [label] + [sampleFile]
                print("Converting image number " + str(i) +
                      " for " + class_name + " data set.")
                writer.writerow(featuresRow)
            except ValueError:
                pass

#<Cell 6> Write RGB Features to CSV
# The position of each fruit name in class_folders is its numeric label.
outputFileName = work_dir / "Fruits.csv"
class_folders = ['Apple Granny Smith', 'Apricot', 'Banana', 'Blueberry', 'Cantaloupe 1', \
                 'Cherry 1', 'Grape White', 'Grapefruit Pink', 'Guava', 'Kiwi', 'Mango', \
                 'Orange', 'Pear', 'Pomegranate', 'Strawberry', 'Watermelon']

with outputFileName.open("w", encoding="utf-8", newline="") as output:
    writer = csv.writer(output)
    for item in os.scandir(trainPath):
        if item.is_dir() and item.name in class_folders:
            writeFeaturesData(item.path, writer, item.name, class_folders.index(item.name), 200)

print("Completed")

#<Cell 7> Load the Feature CSV
column_names = list(range(num_features)) + ["target", "file"]
data = pd.read_csv(outputFileName, names=column_names)

#<Cell 8> Split the Dataset
# Split the pixels, labels, and filenames together so each row stays linked to its photo.
x = data.iloc[:, :num_features]
y = data['target']
img = data['file']

x_train, x_validation, y_train, y_validation, img_train, img_validation = train_test_split(x, y, img)

#<Cell 9> Train the Classifier
# Logistic regression learns to predict a fruit class from the RGB pixel values.
lr_model = LogisticRegression()

lr_model.fit(x_train, y_train)

#<Cell 10> Measure Accuracy
predictions = lr_model.predict(x_validation)
print(accuracy_score(y_validation, predictions))

#<Cell 11> Inspect Incorrect Predictions
# Turn numeric labels back into fruit names and display the photos the model misclassified.
for p, y, im in zip(predictions, y_validation, img_validation):

  if p != y:
    print("\nPrediction:\t", class_folders[p])
    print("Actual:\t\t", class_folders[y])
    show_img(trainPath / class_folders[y] / im)
