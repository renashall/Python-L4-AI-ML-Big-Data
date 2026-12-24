#<Title> Python for AI Machine Learning and Big Data (Level 4)
#<Header 1> Lesson 8 - Medical Cost Prediction
#<Body> Use linear regression to predict medical insurance charges.

#<Cell 1> Import Tools
# Matplotlib and Seaborn display the data and the model's predictions.
import matplotlib.pyplot as pyplot
import numpy as np
# pandas reads and prepares the insurance table.
import pandas as pd
import seaborn as sns
# Linear regression predicts a number from the input features.
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

#<Cell 2> Read and Inspect the Insurance Dataset
dataset_url = "https://raw.githubusercontent.com/renashall/Python-L4-AI-ML-Big-Data/main/Materials/Datasets/Lessons/insurance.csv"
data = pd.read_csv(dataset_url)

# Check the column names, the number of rows and columns, and the first few records.
print(data.columns)
print(data.shape)
print(data.head())

#<Cell 3> Encode Categories and Remove Missing Data
# Convert categories into indicator columns. The omitted category has all zeros.
category_col = ['sex', 'smoker', 'region']
data = pd.get_dummies(data, columns=category_col, prefix_sep='_', drop_first=True)
data.dropna(inplace=True)
print(data.head(10))

#<Cell 4> Plot the Distribution of Each Numeric Column
# Histograms show how many observations fall into each range of values.
data.hist(figsize=(15, 10))
pyplot.show()

#<Cell 5> Compare Pairs of Variables
# A pair plot shows how pairs of selected variables relate to each other.
features = ['age', 'bmi', 'children', 'sex_male', 'smoker_yes', 'charges']
sns.pairplot(data[features], height=1.5, aspect=2.0)
pyplot.show()

#<Cell 6> Split the Features and Charges for Training and Validation
# Keep charges as the prediction target and use the other columns as inputs.
c = list(data.columns)
c.remove('charges')
x = data[c]
y = data['charges']

x_train, x_validation, y_train, y_validation = train_test_split(x, y)

#<Cell 7> Train the Linear Regression Model
# Fit the model so it learns how to combine the features to estimate charges.
lr = LinearRegression()
lr.fit(x_train, y_train)

#<Cell 8> Score the Model on the Validation Set
# R² compares the model's squared error with the error from always predicting the mean charge.
# A score of 1 is perfect, and a negative score is worse than that baseline.
print(lr.score(x_validation, y_validation))

#<Cell 9> Plot Predicted Charges Against Actual Charges
predictions = lr.predict(x_validation)
pyplot.scatter(y_validation, predictions)

pyplot.title('Cost Accuracy')
pyplot.ylabel('predictions')
pyplot.xlabel('answers')

# Points on the red line have predicted charges equal to the actual charges.
x = np.linspace(0, max(y_validation), 2)
pyplot.plot(x, x + 0, '-r')
pyplot.show()
