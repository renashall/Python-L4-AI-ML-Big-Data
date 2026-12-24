#<Title> Python for AI Machine Learning and Big Data (Level 4)
#<Header 1> Lesson 1 - Machine Learning
#<Body> Train a model to classify vehicle names as Wheels or No Wheels.

#<Cell 1> Create the Notebook and Import Tools
# csv reads the dataset rows using the column names in the file.
import csv
# TextIOWrapper converts the downloaded bytes into UTF-8 text.
from io import TextIOWrapper
# urllib.request's urlopen opens the dataset URL on GitHub.
from urllib.request import urlopen

# scikit-learn provides tools for turning text into numbers and training models.
# CountVectorizer gives each known word a column and counts how often it appears in the text.
from sklearn.feature_extraction.text import CountVectorizer
# Multinomial Naive Bayes learns which words are common for each label
# and uses that information to predict "Wheels" or "No Wheels".
from sklearn.naive_bayes import MultinomialNB


#<Cell 2> Read the CSV Dataset
def read_csv_data():
    dataset_url = "https://raw.githubusercontent.com/renashall/Python-L4-AI-ML-Big-Data/main/Materials/Datasets/Lessons/vehicle-wheels.csv"
    # Open the GitHub CSV as UTF-8 text and read each row by column name.
    with urlopen(dataset_url) as response, TextIOWrapper(response, encoding="utf-8", newline="") as dataset_file:
        examples = list(csv.DictReader(dataset_file))

    # Read both columns in the same row order so each vehicle keeps its label.
    vehicles = [example["vehicle"] for example in examples]
    labels = [example["label"] for example in examples]
    return vehicles, labels


#<Cell 3> Build the Labeled Dataset
def create_data():
    # Group the training examples by their assigned category.
    wheels = ["bike", "car", "bus", "motorcycle", "unicycle", "scooter", "truck"]
    no_wheels = ["train", "yacht", "plane", "boat", "submarine", "tank", "helicopter"]

    # Join the examples and give each vehicle a label in the same order.
    vehicles = wheels + no_wheels
    labels = ["Wheels"] * len(wheels) + ["No Wheels"] * len(no_wheels)
    return vehicles, labels


#<Cell 4> Choose the Training Data
# Change which set of training data to use, either create_data() or read_csv_data()
# Both are the same!
vehicles, labels = create_data()
# vehicles, labels = read_csv_data()

#<Cell 5> Turn Vehicle Names Into Numbers
# CountVectorizer turns each vehicle name into a row of word counts.
vectorizer = CountVectorizer()
# fit_transform learns which words to count and creates a column for each word.
training_data = vectorizer.fit_transform(vehicles)

#<Cell 6> Train the Classifier
# MultinomialNB is a Naive Bayes classifier that works with counts.
model = MultinomialNB()
# fit learns which words appear with each label in the training examples.
model.fit(training_data, labels)

#<Cell 7> Ask for a Vehicle and Predict
# Count familiar words in a vehicle name or phrase.
description = input("Enter a vehicle name or description: ")
features = vectorizer.transform([description])

# nnz counts how many word-count columns are nonzero.
if features.nnz:
    print(model.predict(features)[0])
else:
    print("No familiar words found. Showing baseline probabilities.")

# Get both class probabilities for this one input and print them as percentages.
probabilities = model.predict_proba(features)[0]
for label, probability in zip(model.classes_, probabilities):
    print(f"{label}: {probability:.0%}")
