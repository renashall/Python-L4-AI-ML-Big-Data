#<Title> Python for AI Machine Learning and Big Data (Level 4)
#<Header 1> Lesson 5 - NBA Draft Prediction
#<Body> Use NBA draft combine measurements to predict whether a player was drafted.

#<Cell 1> Import Tools
# Matplotlib and Seaborn visualize the data. pandas loads and cleans the CSV table.
import matplotlib.pyplot as pyplot
import pandas as pd
import seaborn as sns
# scikit-learn provides the classifiers, data splitting, and evaluation tools.
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.metrics import ConfusionMatrixDisplay, accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB

#<Cell 2> Load the NBA Draft Dataset
dataset_url = "https://raw.githubusercontent.com/renashall/Python-L4-AI-ML-Big-Data/main/Materials/Datasets/Lessons/nba-draft-2009-2017.csv"
dataset = pd.read_csv(dataset_url)

#<Cell 3> Inspect the Dataset
print(dataset.head(5))
print(dataset.shape)
print(dataset.describe())

# Count missing values in each column before choosing which columns to keep.
print(dataset.isnull().sum())

#<Cell 4> Select Draft and Combine Columns
# Keep the draft outcome and the measurements selected for this example.
features = ['Draft pick', 'Standing reach', 'Wingspan',
            'Vertical (Max)','Bench', 'Agility', 'Sprint']
dataset = dataset[features]
print(dataset.isnull().sum())

#<Cell 5> Encode the Draft Outcome
# A missing draft pick means the player went undrafted, so assign it 0.
dataset = dataset.fillna(value={'Draft pick': 0})
print(dataset.isnull().sum())

# Replace each positive draft position with 1 to mark that the player was drafted.
dataset['Draft pick'] = dataset['Draft pick'].where(dataset['Draft pick']<1, 1)
dataset['Draft pick'] = dataset['Draft pick'].astype('int')
print(dataset.head(5))

#<Cell 6> Drop Incomplete Rows
# Discard players whose selected measurements are still missing.
dataset = dataset.dropna()
print(dataset.isnull().sum())
print(dataset.shape)

#<Cell 7> Plot Distributions and Relationships
# Histograms show one column at a time. The pairplot colors players by draft outcome.
dataset.hist(figsize = (20,15))
pyplot.show()

sns.pairplot(dataset, height = 1.5, aspect = 2.0, hue = "Draft pick")
pyplot.show()

#<Cell 8> Split the Features and Labels
# This example includes the draft outcome in both X and y. This is target leakage.
# It gives the models the answer, which can inflate validation accuracy.
X = dataset[features]
y = dataset['Draft pick']

X_train, X_validation, y_train, y_validation = train_test_split(X, y)

#<Cell 9> Train the Linear Discriminant Analysis Model
# Linear Discriminant Analysis learns a boundary between the two draft outcomes.
lda_model = LinearDiscriminantAnalysis()
lda_model.fit(X_train, y_train)

#<Cell 10> Evaluate Linear Discriminant Analysis
predictions = lda_model.predict(X_validation)
print(accuracy_score(y_validation, predictions))

# The confusion matrix counts correct and incorrect predictions for each outcome.
ConfusionMatrixDisplay.from_predictions(y_validation, predictions,
                                        display_labels = ['Not Picked', 'Picked']
                                        )
pyplot.title("Actual vs Prediction", fontsize=16)
pyplot.show()

#<Cell 11> Train the Gaussian Naive Bayes Model
# Gaussian Naive Bayes models each feature as a bell-shaped distribution within each class.
gnb_model = GaussianNB()
gnb_model.fit(X_train, y_train)

#<Cell 12> Evaluate Gaussian Naive Bayes
# Reuse the same validation players so both models are evaluated on the same rows.
predictions = gnb_model.predict(X_validation)
print(accuracy_score(y_validation, predictions))

ConfusionMatrixDisplay.from_predictions(y_validation, predictions, display_labels = ['Not Picked', 'Picked'])
pyplot.title("Actual vs Prediction", fontsize=16)
pyplot.show()
