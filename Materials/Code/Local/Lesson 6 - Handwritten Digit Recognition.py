#<Title> Python for AI Machine Learning and Big Data (Level 4)
#<Header 1> Lesson 6 - Handwritten Digit Recognition
#<Body> Train a logistic regression model to recognize handwritten digits from MNIST.

#<Cell 1> Import Tools
import random
from io import BytesIO
from urllib.request import urlopen

# NumPy stores pixels in arrays. Matplotlib can display those arrays as images.
import numpy as np
from matplotlib import pyplot as plt
# scikit-learn provides the digit classifier and the tools to evaluate it.
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import ConfusionMatrixDisplay, accuracy_score

#<Cell 2> Load the MNIST Dataset
# MNIST provides separate training and test sets of labeled handwritten digits.
dataset_url = "https://raw.githubusercontent.com/renashall/Python-L4-AI-ML-Big-Data/main/Materials/Datasets/Lessons/mnist.npz"
with urlopen(dataset_url) as response, np.load(BytesIO(response.read())) as dataset:
    tr_X, tr_y = dataset["x_train"], dataset["y_train"]
    te_X, te_y = dataset["x_test"], dataset["y_test"]

#<Cell 3> Inspect the Training and Test Sets
# Each input is a 28 by 28 image and each label is a single number from 0 to 9.
len_tr = len(tr_y)
len_te = len(te_y)
shape_X = tr_X[0].shape
shape_y = tr_y[0].shape
print("Training size", len_tr)
print("Testing size", len_te)
print("X Shape", tr_X[0].shape)
print("y shape", shape_y)

#<Cell 4> Preview a Sample Digit
# Display the same pixel values as a grayscale image and as a table of numbers.
sample = random.choice(tr_X)
plt.imshow(sample, cmap = plt.get_cmap('gray'))
print(sample)
plt.show()

#<Cell 5> Flatten the Images
# Give each image one row of 784 features, one for each pixel, in both sets.
tr_X_flat = np.ndarray(shape = (len_tr, 784))
for i in range(len_tr):
    tr_X_flat[i] = tr_X[i].flatten()

te_X_flat = np.ndarray(shape = (len_te, 784))
for i in range(len_te):
    te_X_flat[i] = te_X[i].flatten()

#<Cell 6> Train the Classifier
# Logistic regression learns how pixel values relate to each digit label.
lr_model = LogisticRegression()
lr_model.fit(tr_X_flat, tr_y)

#<Cell 7> Measure Accuracy
# Predict on unseen test images and count the fraction of correct labels.
y_pred = lr_model.predict(te_X_flat)
accuracy = accuracy_score(te_y, y_pred)
print("Accuracy: %.2f%%"% (accuracy * 100))

#<Cell 8> Plot the Confusion Matrix
# The off-diagonal counts show which digits the classifier confuses with others.
ConfusionMatrixDisplay.from_predictions(te_y, y_pred)
plt.title("Actual vs Prediction", fontsize=16)
plt.show()

#<Cell 9> Inspect Incorrect Predictions
# Compare predicted and actual labels for up to ten misclassified images.
imgs = 0
max_imgs = 10

for i in range(len(te_y)):
    if y_pred[i] != te_y[i]:
        print('Prediction', i, ':', int(y_pred[i]))
        print("True Label", i, ":", te_y[i])
        plt.imshow(te_X[i], cmap = plt.get_cmap('gray'))
        plt.show()
        imgs+=1
    if imgs == max_imgs:
        break
