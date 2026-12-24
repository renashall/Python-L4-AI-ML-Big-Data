#<Title> Python for AI Machine Learning and Big Data (Level 4)
#<Header 1> HW 8 - Medical
#<Body> Predict medical insurance charges with a decision tree and a random forest.

#<Cell 1> Import Tools
# pandas loads and prepares the table. Matplotlib and Seaborn make plots.
import pandas as pd
import matplotlib.pyplot as pyplot
import seaborn as sns
# scikit-learn supplies the data split, two regression models, and mean squared error.
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeRegressor
# NumPy calculates the square root of the error and creates points for the reference line.
import numpy as np
from sklearn.metrics import mean_squared_error
from sklearn.ensemble import RandomForestRegressor

#<Cell 2> Load the Insurance Dataset
dataset_url = "https://raw.githubusercontent.com/renashall/Python-L4-AI-ML-Big-Data/main/Materials/Datasets/Lessons/insurance.csv"
data = pd.read_csv(dataset_url)
print(data.columns)

#<Cell 3> Inspect the Dataset
print(data.shape)
print(data.head())

#<Cell 4> Encode Categorical Features
# Turn categories into indicator columns. An all-zero group represents the omitted category.
category_col = ['sex', 'smoker', 'region']
data = pd.get_dummies(data, columns=category_col, prefix_sep='_', drop_first=True)
data.dropna(inplace=True)
print(data.head(10))

#<Cell 5> Plot Histograms
data.hist(figsize=(15,10))
pyplot.show()

#<Cell 6> Plot Feature Pairs
# Compare selected inputs with one another and with the insurance charges.
features = ['age', 'bmi', 'children', 'sex_male', 'smoker_yes', 'charges']
sns.pairplot(data[features], height=1.5, aspect=2.0)
pyplot.show()

#<Cell 7> Select Features and Target
# Use the other columns as inputs and set charges aside as the value to predict.
c = list(data.columns)
c.remove('charges')
x = data[c]
y = data['charges']

#<Cell 8> Split the Dataset
x_train, x_validation, y_train, y_validation = train_test_split(x, y)

#<Cell 9> Train and Score the Decision Tree
# A regression tree splits similar records into groups and predicts each group's average charge.
DTR = DecisionTreeRegressor()

DTR.fit(x_train, y_train)

# score reports R² on the validation set. A perfect prediction scores 1.
print(DTR.score(x_validation, y_validation))

#<Cell 10> Plot Decision Tree Predictions
# Plot actual charges on the x-axis and predicted charges on the y-axis.
predictions = DTR.predict(x_validation)
pyplot.scatter(y_validation, predictions)

pyplot.title('Cost Accuracy')
pyplot.ylabel('predictions')
pyplot.xlabel('answers')

# Points on the red line are exact predictions.
x = np.linspace(0, max(y_validation), 2)
pyplot.plot(x, x+0, '-r')
pyplot.show()

#<Cell 11> Measure Decision Tree Error
# MSE averages the squared errors. RMSE expresses the error in the same units as charges.
mse = mean_squared_error(y_validation, predictions)
print(mse)
print(np.sqrt(mse))

#<Cell 12> Train and Score the Random Forest
# The forest averages predictions from many trees. max_depth limits how far each tree can split.
regr = RandomForestRegressor(max_depth=10, random_state=0)
regr.fit(x_train, y_train)

print(regr.score(x_validation, y_validation))

#<Cell 13> Plot Random Forest Predictions
# Use the same validation charges and reference line to compare with the decision tree.
predictions = regr.predict(x_validation)
pyplot.scatter(y_validation, predictions)

pyplot.title('Cost Accuracy')
pyplot.ylabel('predictions')
pyplot.xlabel('answers')

x = np.linspace(0, max(y_validation), 2)
pyplot.plot(x, x+0, '-r')
pyplot.show()
