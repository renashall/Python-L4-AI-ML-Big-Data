#<Title> Python for AI Machine Learning and Big Data (Level 4)
#<Header 1> Lesson 4 - Flower Classification
#<Body> Explore the Iris dataset, classify flowers from their sepal and petal measurements with linear discriminant analysis, and evaluate the predictions with a confusion matrix.

#<Cell 1> Import Tools
# pandas loads the CSV into a table. Seaborn and Matplotlib visualize the data.
import pandas as pd
import seaborn as sns
from matplotlib import pyplot
# scikit-learn splits the data, trains the classifier, and measures its predictions.
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.metrics import ConfusionMatrixDisplay, accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split

#<Cell 2> Load the Iris Dataset
dataset_url = "https://raw.githubusercontent.com/renashall/Python-L4-AI-ML-Big-Data/main/Materials/Datasets/Lessons/iris.csv"
# The CSV has no header, so supply the names of its measurement and species columns.
column_names = ['sepal-length', 'sepal-width', 'petal-length', 'petal-width', 'class']
dataset = pd.read_csv(dataset_url, names = column_names)

#<Cell 3> Inspect the Dataset
# Look at its dimensions, sample rows, summary statistics, and flower counts by species.
print(dataset.shape)
print(dataset.head(5))
print(dataset.describe())
print(dataset.groupby('class').size())

#<Cell 4> Plot Box Plots
# Compare the median, spread, and potential outliers of each measurement.
dataset.plot(kind = "box", subplots = True, layout = (2,2), sharex = False, sharey = False)
pyplot.show()

#<Cell 5> Plot Histograms
# Show how often measurements fall into each range.
dataset.hist()
pyplot.show()

#<Cell 6> Compare Measurements by Species
# Plot pairs of measurements and color points by species to see which groups separate.
sns.pairplot(dataset, height = 1.5, aspect = 1.5, hue="class")
pyplot.show()

#<Cell 7> Split the Features and Labels
# The four measurements are the inputs. The species is the label to predict.
features = ['petal-length', 'petal-width','sepal-length', 'sepal-width']
x = dataset[features]
y = dataset['class']
# Hold back part of the data to check the classifier on flowers it did not train on.
x_train, x_validation, y_train, y_validation = train_test_split(x, y)

#<Cell 8> Train the Flower Classifier
# Linear Discriminant Analysis learns how combinations of measurements separate species.
lda_model = LinearDiscriminantAnalysis()
lda_model.fit(x_train, y_train)

#<Cell 9> Predict and Measure Accuracy
predictions = lda_model.predict(x_validation)
print(predictions)

# Accuracy is the fraction of validation flowers assigned to the correct species.
print(accuracy_score(y_validation, predictions))

#<Cell 10> Display the Confusion Matrix
# Rows show actual species, columns show predictions, and diagonal counts are correct.
print(confusion_matrix(y_validation, predictions))
ConfusionMatrixDisplay.from_predictions(y_validation, predictions)
pyplot.title("Actual vs Prediction", fontsize=16)
pyplot.show()
