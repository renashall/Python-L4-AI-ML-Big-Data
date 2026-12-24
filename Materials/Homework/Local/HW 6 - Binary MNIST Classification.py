#<Title> Python for AI Machine Learning and Big Data (Level 4)
#<Header 1> HW 6 - Binary MNIST Classification
#<Body> Convert MNIST digit images to black and white using a pixel threshold, then train a classifier and inspect its errors.

#<Cell 1> Import Tools
# urlopen downloads the dataset and BytesIO lets NumPy read it directly from memory.
from io import BytesIO
from urllib.request import urlopen
import random

# NumPy stores and transforms pixel arrays. Matplotlib displays the digits.
import numpy as np
from matplotlib import pyplot as plt
# scikit-learn provides the digit classifier and tools for evaluating it.
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.metrics import ConfusionMatrixDisplay

#<Cell 2> Load the MNIST Dataset
# MNIST provides separate training and test sets of labeled handwritten digits.
dataset_url = "https://raw.githubusercontent.com/renashall/Python-L4-AI-ML-Big-Data/main/Materials/Datasets/Lessons/mnist.npz"
with urlopen(dataset_url) as response, np.load(BytesIO(response.read())) as dataset:
    tr_X, tr_y = dataset["x_train"], dataset["y_train"]
    te_X, te_y = dataset["x_test"], dataset["y_test"]

#<Cell 3> Inspect the Training and Test Sets
len_tr = len(tr_y)
len_te = len(te_y)
shape_X = tr_X[0].shape
shape_y = tr_y[0].shape
print("Training size", len_tr)
print("Testing size", len_te)
print("X Shape", shape_X)
print("y shape", shape_y)

#<Cell 4> Preview a Sample Digit
# Show a random training image in grayscale before applying the threshold.
sample = random.choice(tr_X)

plt.imshow(sample, cmap = plt.get_cmap('gray'))
plt.show()

#<Cell 5> Flatten and Binarize the Images
# Turn each 28-by-28 image into 784 features. Pixels below the threshold become black (0).
# Pixels at or above the threshold become white (255). Apply the same rule to both sets.
threshold = 128

tr_X_flat = np.ndarray(shape = (len_tr, 784))
for i in range(len_tr):
  tr_X_flat[i] = tr_X[i].flatten()
  tr_X_flat[i] = np.where(tr_X_flat[i] < threshold, 0, tr_X_flat[i])
  tr_X_flat[i] = np.where(tr_X_flat[i] >= threshold, 255, tr_X_flat[i])

te_X_flat = np.ndarray(shape = (len_te, 784))
for i in range(len_te):
  te_X_flat[i] = te_X[i].flatten()
  te_X_flat[i] = np.where(te_X_flat[i] < threshold, 0, te_X_flat[i])
  te_X_flat[i] = np.where(te_X_flat[i] >= threshold, 255, te_X_flat[i])

#<Cell 6> Preview a Binarized Digit
# Group the flat pixel values into rows for display and use the digit label as the title.
def plot_digit(image_data, width, label):
  img_list = []
  temp = []
  count = 0

  for pixel in image_data:
    if (count == width):
      count = 0
      img_list.append(temp)
      temp =[]
    temp.append(pixel)
    count+= 1

  plt.imshow(img_list, cmap = 'gray')
  plt.title(str(label))


index = random.randint(0,100)
plot_digit(te_X_flat[index], 28, te_y[index])
plt.show()

#<Cell 7> Train the Classifier
# Logistic regression learns to predict a digit from its 784 pixel values.
lr_model = LogisticRegression()
lr_model.fit(tr_X_flat, tr_y)

#<Cell 8> Measure Accuracy
y_pred = lr_model.predict(te_X_flat)
accuracy = accuracy_score(te_y, y_pred)
print("Accuracy: %.2f%%"% (accuracy * 100))

#<Cell 9> Plot the Confusion Matrix
# Rows show actual digits, columns show predicted digits, and the diagonal shows correct predictions.
ConfusionMatrixDisplay.from_predictions(te_y, y_pred)
plt.title("Actual vs Prediction", fontsize=16)
plt.show()

#<Cell 10> Inspect Incorrect Predictions
# Show the first ten mistakes so you can compare the written digit with the prediction.
imgs = 0
max_imgs = 10

for i in range(len(te_y)):
  if y_pred[i] != te_y[i]:
    print('Prediction', i, ':', int(y_pred[i]))
    print("True Label", i, ":", te_y[i])
    plot_digit(te_X_flat[i], 28, te_y[i])
    plt.show()
    imgs+=1
  if imgs == max_imgs:
    break
