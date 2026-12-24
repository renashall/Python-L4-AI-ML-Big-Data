#<Title> Python for AI Machine Learning and Big Data (Level 4)
#<Header 1> HW 4 - Iris
#<Body> Explore iris measurements, then use quadratic discriminant analysis to classify the flowers by species and measure validation accuracy.

#<Cell 1> Import Tools
# pandas reads the CSV. Matplotlib and Seaborn make plots from the measurements.
import pandas as pd
from matplotlib import pyplot
import seaborn as sns
# scikit-learn splits the data, trains the classifier, and measures accuracy.
from sklearn.model_selection import train_test_split
from sklearn.discriminant_analysis import QuadraticDiscriminantAnalysis
from sklearn.metrics import accuracy_score

#<Cell 2> Load the Iris Dataset
dataset_url = "https://raw.githubusercontent.com/renashall/Python-L4-AI-ML-Big-Data/main/Materials/Datasets/Lessons/iris.csv"
# The CSV has no header, so supply the names of its measurement and species columns.
column_names = ['sepal-length', 'sepal-width', 'petal-length', 'petal-width', 'class']

dataset = pd.read_csv(dataset_url, names = column_names)

#<Cell 3> Inspect the Dataset
# Check the table size, sample rows, measurement summaries, and counts by species.
print(dataset.shape)
print(dataset.head(2))
print(dataset.describe())
print(dataset.groupby('class').size())

#<Cell 4> Plot Box Plots
# Compare the median, spread, and potential outliers for each measurement.
dataset.plot(kind = "box", subplots = True, layout = (2,2), sharex = False, sharey = False)
pyplot.show()

#<Cell 5> Plot Histograms
# See how often each measurement falls into different ranges.
dataset.hist()
pyplot.show()

#<Cell 6> Plot Feature Pairs
# Color each point by species to see which pairs of measurements separate the groups.
sns.pairplot(dataset, height = 1.5, aspect = 1.5, hue="class")
pyplot.show()

#<Cell 7> Split the Dataset
# Use the four measurements to predict species and set aside flowers for validation.
features = ['petal-length', 'petal-width','sepal-length', 'sepal-width']
x = dataset[features]
y = dataset['class']
x_train, x_validation, y_train, y_validation = train_test_split(x, y)

#<Cell 8> Train the Classifier
# QDA learns how measurements vary within each species and can draw curved boundaries between them.
qda_model = QuadraticDiscriminantAnalysis()

qda_model.fit(x_train, y_train)

#<Cell 9> Predict Flower Classes
predictions = qda_model.predict(x_validation)
print(predictions)

#<Cell 10> Measure Accuracy
# Accuracy is the fraction of validation flowers assigned to the correct species.
print(accuracy_score(y_validation, predictions))
