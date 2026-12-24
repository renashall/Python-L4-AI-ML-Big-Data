#<Title> Python for AI Machine Learning and Big Data (Level 4)
#<Header 1> Lesson 7 - Fruit Image Recognition
#<Body> Turn fruit photos into grayscale pixel features, train a logistic regression classifier, and inspect misclassified images.
#<Body>
#<Body> Upload `fruits-images-dataset.zip` through the Colab Files pane before running Cell 2 while the course ZIP is pending publication on GitHub.

#<Cell 1> Import Tools
# os lists the fruit folders and the image files they contain.
import os
from pathlib import Path
# Use a temporary folder for the extracted images and generated files.
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve
from zipfile import ZipFile

# NumPy stores pixel values in arrays, and pandas stores the feature table.
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
# Pillow opens and converts images.
from PIL import Image
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

#<Cell 2> Extract the Fruit Image Dataset
archive_url = "https://raw.githubusercontent.com/renashall/Python-L4-AI-ML-Big-Data/main/Materials/Datasets/Lessons/fruits-images-dataset.zip"
#<Colab Replace> archive_path = Path("fruits-images-dataset.zip")
archive_path = Path(__file__).resolve().parents[2] / "Datasets" / "Lessons" / "fruits-images-dataset.zip"
workspace = TemporaryDirectory()
work_dir = Path(workspace.name)

# Use a course copy when available because the fruit ZIP is pending publication.
if not archive_path.is_file():
    archive_path = work_dir / "fruits-images-dataset.zip"
    urlretrieve(archive_url, archive_path)

with ZipFile(archive_path) as archive:
    archive.extractall(work_dir)

# We will resize every image to 64 by 64 pixels so each has the same number of features.
size = 64
trainPath = work_dir / "fruits-images-dataset" / "Training"

#<Cell 3> Turn an Image Into Pixel Values
def get_img(file):
    img_file = Image.open(file)
    img_file = img_file.resize([size, size])
    # Pillow's L mode stores one brightness value per pixel, from 0 to 255.
    img_grey = img_file.convert('L')
    # Read the single grayscale channel into a flat array of pixel values.
    img_array = np.array(list(img_grey.getdata(band=0)))
    return (img_array)

#<Cell 4> Compare the Original and Grayscale Images
def show_img(file_path, cmap=None):
    with Image.open(file_path) as image:
        plt.imshow(image, cmap=cmap, vmin=0, vmax=255)
        plt.axis("off")
        plt.show()


def show_bw(img_path, file_name="img.jpg"):
    # Put the flat pixel array back into a square image so we can view it.
    img_array = get_img(img_path)
    image = Image.new(mode="L", size=(size, size))
    image.putdata(img_array)
    output_path = work_dir / file_name
    image.save(output_path)
    show_img(output_path, cmap="gray")


fileName = "bw_apple.jpg"
filePath = trainPath / "Apple Granny Smith" / "0_100.jpg"

print("original")
show_img(filePath)
print("bw")
show_bw(filePath, fileName)

#<Cell 5> Collect Feature Rows From the Fruit Folders
def writeFeaturesData(dirPath, data, class_name, label, max_files):
    fileNameList = os.listdir(dirPath)
    for i, sampleFile in enumerate(fileNameList):
        if i < max_files:
            try:
                currentPath = dirPath + "/" + sampleFile
                img_data = get_img(currentPath).tolist()
                # Keep the class label and filename alongside the pixel values.
                featuresRow = img_data + [label] + [sampleFile]
                print("Converting image", i, "for", class_name, "data set.")
                data.append(featuresRow)
            except ValueError:
                pass


outputFileName = work_dir / "Fruits.csv"
class_folders = [
    'Apple Granny Smith', 'Apricot', 'Banana', 'Blueberry', 'Cantaloupe 1',
    'Cherry 1', 'Grape White', 'Grapefruit Pink', 'Guava', 'Kiwi', 'Mango',
    'Orange', 'Pear', 'Pomegranate', 'Strawberry', 'Watermelon'
]

# Each fruit's position in class_folders becomes its numeric label.
data = []
for item in os.scandir(trainPath):
    if item.is_dir() and item.name in class_folders:
        writeFeaturesData(item.path, data, item.name, class_folders.index(item.name), 70)

#<Cell 6> Save and Preview the Feature Table
# Each numbered column stores the brightness at the same pixel position in every image.
column_names = list(map(str, range(size * size))) + ["target"] + ["file"]
data = pd.DataFrame(data, columns=column_names)
data.to_csv(outputFileName, encoding='utf-8', index=False)

print("Completed")

data = pd.read_csv(outputFileName)

print(data.head())

#<Cell 7> Split the Images Into Training and Validation Sets
# Use only the pixel columns as input. Keep the labels and filenames aligned with the rows.
x = data.iloc[:, 0:(size * size)]
y = data['target']
img = data['file']
x_train, x_validation, y_train, y_validation, img_train, img_validation = train_test_split(x, y, img)

#<Cell 8> Train the Fruit Classifier
# Logistic regression learns which pixel values help distinguish the fruit classes.
lr_model = LogisticRegression()
lr_model.fit(x_train, y_train)

#<Cell 9> Measure Accuracy on the Validation Set
# Accuracy is the fraction of validation images the model labels correctly.
predictions = lr_model.predict(x_validation)
print(accuracy_score(y_validation, predictions))

#<Cell 10> Inspect Misclassified Images
# Use the actual label and saved filename to find each misclassified image.
for p, y, fp in zip(predictions, y_validation, img_validation):
    if p != y:
        print("\nPrediction:\t", class_folders[p])
        print("Actual:\t\t", class_folders[y])
        filePath = trainPath / class_folders[y] / fp
        show_img(filePath)
        show_bw(filePath)
