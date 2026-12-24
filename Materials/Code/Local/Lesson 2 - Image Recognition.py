#<Title> Python for AI Machine Learning and Big Data (Level 4)
#<Header 1> Lesson 2 - Image Recognition
#<Body> Use pretrained MobileNet features to train a cat and dog classifier, measure its accuracy on new photos, and see how it labels a rabbit.

#<Cell 1> Create the Notebook and Import Tools
import random
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve
# A ZIP file bundles files together. ZipFile opens it so we can unpack the photos.
from zipfile import ZipFile

# Matplotlib displays photos and their predicted labels.
import matplotlib.pyplot as plt
# NumPy works with arrays of numbers, such as the features for a set of photos.
import numpy as np
# PyTorch (torch) runs neural networks and works with tensors, which are arrays of numbers.
import torch
# PIL is the import name for Pillow, a library for opening and editing images.
from PIL import Image, ImageOps
# Logistic regression is a classification model that estimates class probabilities.
from sklearn.linear_model import LogisticRegression
# MobileNetV3 Small is a lightweight neural network that recognizes patterns in images.
from torchvision.models import MobileNet_V3_Small_Weights, mobilenet_v3_small

#<Cell 2> Open and Extract the Image ZIP
archive_url = "https://raw.githubusercontent.com/renashall/Python-L4-AI-ML-Big-Data/main/Materials/Datasets/Lessons/cats-dogs-rabbits-images.zip"

with TemporaryDirectory() as download_dir:
    archive_path = Path(download_dir) / "cats-dogs-rabbits-images.zip"
    urlretrieve(archive_url, archive_path)
    with ZipFile(archive_path) as archive:
        archive.extractall()

dataset_path = Path("cats-dogs-rabbits-images")

#<Cell 3> Read the Labels From Folder Names
def load_images(split, animal):
    images = sorted((dataset_path / split / animal).glob("*.jpg"))
    print(f"{split} {animal}: {len(images)} images")
    return images

train_cats = load_images("train", "cats")
train_dogs = load_images("train", "dogs")
test_cats = load_images("test", "cats")
test_dogs = load_images("test", "dogs")

#<Cell 4> Choose Training, Validation, and Test Photos
# Randomly pick distinct photos and divide them between training and validation.
def split_training(images, train_count, validation_count):
    samples = random.sample(images, train_count + validation_count)
    return samples[:train_count], samples[train_count:]

# Use each photo's folder name to give it a Cat or Dog label.
def make_labels(images):
    labels = {"cats": "Cat", "dogs": "Dog"}
    return [labels[image.parent.name] for image in images]

random.seed(42)
cat_train, cat_validation = split_training(train_cats, 100, 30)
dog_train, dog_validation = split_training(train_dogs, 100, 30)

# Combine cats and dogs for each set. Training photos teach the classifier,
# validation photos check how well it is learning, and separate test photos
# measure how well the finished classifier works on new images.
train_images = cat_train + dog_train
validation_images = cat_validation + dog_validation
test_images = random.sample(test_cats, 30) + random.sample(test_dogs, 30)

# Create the correct labels in the same order as the photos in each set.
y_train = make_labels(train_images)
y_validation = make_labels(validation_images)
y_test = make_labels(test_images)

print("Training photos:", len(train_images))
print("Validation photos:", len(validation_images))
print("Testing photos:", len(test_images))

#<Cell 5> Open and Preview an Image
# Open the photo, correct its orientation, and convert it to RGB.
def read_image(filename):
    with Image.open(filename) as image:
        return ImageOps.exif_transpose(image).convert("RGB")

# Show the photo with a title and hide the plot axes.
def display_image(filename, title):
    plt.imshow(read_image(filename))
    plt.title(title)
    plt.axis("off")
    plt.show()

display_image(cat_train[0], "Cat")
display_image(dog_train[0], "Dog")

#<Cell 6> Load an Image Feature Extractor
# CUDA lets PyTorch use a compatible NVIDIA GPU. Otherwise, use the CPU.
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
# Weights are numbers the network learned during earlier training.
# Use the matching transforms to prepare our photos the same way.
weights = MobileNet_V3_Small_Weights.DEFAULT
prepare = weights.transforms()

extractor = mobilenet_v3_small(weights=weights)
# Replace MobileNet's original classifier with Identity, which passes its input
# through unchanged. The model now returns image features.
extractor.classifier = torch.nn.Identity()
extractor = extractor.to(device).eval()

#<Cell 7> Turn the Photos Into Numeric Features
# A feature is a number that represents a pattern in a photo, such as an edge or texture.
# Prepare one photo, run it through MobileNet, and return its features as a flat array.
def extract_features(filename):
    image = read_image(filename)
    image = prepare(image).unsqueeze(0).to(device)

    with torch.inference_mode():
        features = extractor(image)

    return features.cpu().numpy().flatten()

# Collect the feature arrays into a table with one row per photo.
def extract_dataset_features(images):
    return np.array([extract_features(image) for image in images])

#<Cell 8> Train the Cat/Dog Classifier
# Logistic regression learns which features help distinguish cats from dogs
# by fitting the training features to their correct labels.
def train_classifier(features, labels):
    model = LogisticRegression(max_iter=1000)
    model.fit(features, labels)
    return model

X_train = extract_dataset_features(train_images)
cat_dog_model = train_classifier(X_train, y_train)
print("Learned classes:", cat_dog_model.classes_)

#<Cell 9> Validate the Cat/Dog Classifier
# Compare predicted and correct labels and print the percentage that match.
def check_accuracy(model, features, labels, split):
    accuracy = model.score(features, labels)
    print(f"{split} accuracy: {accuracy:.1%}")

X_validation = extract_dataset_features(validation_images)
check_accuracy(cat_dog_model, X_validation, y_validation, "Validation")

#<Cell 10> Test the Cat/Dog Classifier
# Check the trained classifier on photos held back for the final test.
X_test = extract_dataset_features(test_images)
check_accuracy(cat_dog_model, X_test, y_test, "Test")

#<Cell 11> Classify a Photo
# Extract features from one photo, predict Cat or Dog, and display the result.
def show_prediction(model, filename):
    features = extract_features(filename)
    prediction = model.predict([features])[0]
    display_image(filename, f"Prediction: {prediction}")

# Try one cat and one dog from the test set.
show_prediction(cat_dog_model, test_images[0])
show_prediction(cat_dog_model, test_images[30])

# Optional: use the path to a personal photo, then run:
# show_prediction(cat_dog_model, "my_photo.jpg")

#<Cell 12> Classify a Rabbit Photo
# The classifier has only learned the Cat and Dog labels.
rabbit_photo = dataset_path / "test/rabbits/rabbit_0128.jpg"

print("Actual animal: Rabbit")
show_prediction(cat_dog_model, rabbit_photo)
