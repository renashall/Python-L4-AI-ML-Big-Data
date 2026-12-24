#<Title> Python for AI Machine Learning and Big Data (Level 4)
#<Header 1> HW 5 - NBA Pick Numbers
#<Body> Use NBA combine measurements to predict draft pick numbers and compare the validation accuracy of linear discriminant analysis and Gaussian naive Bayes.

#<Cell 1> Import Tools
# pandas loads and cleans the table. Matplotlib and Seaborn plot the measurements.
import pandas as pd
import matplotlib.pyplot as pyplot
import seaborn as sns
# scikit-learn provides the data split, both classifiers, and the accuracy score.
from sklearn.model_selection import train_test_split
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.metrics import accuracy_score
from sklearn.naive_bayes import GaussianNB

#<Cell 2> Load the NBA Draft Dataset
dataset_url = "https://raw.githubusercontent.com/renashall/Python-L4-AI-ML-Big-Data/main/Materials/Datasets/Lessons/nba-draft-2009-2017.csv"

dataset = pd.read_csv(dataset_url)

#<Cell 3> Select Columns and Check for Missing Values
# Keep the draft pick and combine measurements, then count missing entries in each column.
dataset = dataset[['Draft pick', 'Standing reach', 'Wingspan','Vertical (Max)', 'Bench', 'Agility', 'Sprint']]
print(dataset.isnull().sum())

#<Cell 4> Plot Histograms
dataset.hist(figsize = (20,15))
pyplot.show()

#<Cell 5> Handle Missing Values
# Use 0 for a missing draft pick and store the pick numbers as integers.
dataset = dataset.fillna(value={'Draft pick': 0})
dataset['Draft pick'] = dataset['Draft pick'].astype('int')
# Drop players who still have missing combine measurements.
dataset = dataset.dropna()

print(dataset.isnull().sum())

#<Cell 6> Plot Feature Pairs
# Compare pairs of columns to see how the measurements and pick numbers vary together.
sns.pairplot(dataset, height = 1.5, aspect = 2.0)
pyplot.show()

#<Cell 7> Split the Dataset
# Use four combine measurements as inputs and treat each pick number as a class.
features = ['Wingspan', 'Vertical (Max)','Bench','Agility']
X = dataset[features]
y = dataset['Draft pick']

X_train, X_validation, y_train, y_validation = train_test_split(X, y)

#<Cell 8> Train the LDA Classifier
# LDA learns linear boundaries between the draft pick classes.
lda_model = LinearDiscriminantAnalysis()
lda_model.fit(X_train, y_train)

#<Cell 9> Measure LDA Accuracy
# A prediction is correct when it matches the exact pick number in the validation set.
predictions = lda_model.predict(X_validation)
print(accuracy_score(y_validation, predictions))

#<Cell 10> Train and Evaluate Gaussian Naive Bayes
# Gaussian Naive Bayes models each measurement with a bell curve for each pick class.
# Use the same validation players to compare the two models fairly.
gnb_model = GaussianNB()
gnb_model.fit(X_train, y_train)

predictions = gnb_model.predict(X_validation)
print(accuracy_score(y_validation, predictions))
