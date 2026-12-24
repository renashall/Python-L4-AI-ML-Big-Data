#<Title> Python for AI Machine Learning and Big Data (Level 4)
#<Header 1> Lesson 3 - Stock Price Prediction
#<Body> Use linear regression to predict Microsoft's closing price five trading sessions ahead and compare its error with a baseline that uses the current closing price.

#<Cell 1> Import Tools
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

#<Cell 2> Open and Inspect the CSV
dataset_url = "https://raw.githubusercontent.com/renashall/Python-L4-AI-ML-Big-Data/main/Materials/Datasets/Lessons/MSFT-stock-data-02-2022.csv"
stocks = pd.read_csv(dataset_url)
print(stocks.head())

#<Cell 3> Split the Rows in Time Order
# The CSV is already in trading order and includes the future closing price.
features = ["Open", "High", "Low", "Close", "Volume"]
target = "Close in 5 days"
forecast_sessions = 5

# Test on the latest 20% of rows. Leave five rows out before the split,
# so every training row's future close is still from before the test period.
test_start = int(len(stocks) * 0.8)
train = stocks.iloc[:test_start - forecast_sessions]
test = stocks.iloc[test_start:]
print(f"Training rows: {len(train)}. Test rows: {len(test)}.")

#<Cell 4> Train the Model
# Features are the inputs. The target is the value the model learns to predict.
model = LinearRegression()
model.fit(train[features], train[target])

#<Cell 5> Compare With a Simple Baseline
predictions = model.predict(test[features])
# The baseline predicts that the closing price will stay the same.
baseline = test["Close"]

# Mean absolute error is the average size of a prediction miss in dollars.
model_mae = mean_absolute_error(test[target], predictions)
baseline_mae = mean_absolute_error(test[target], baseline)
print(f"Model MAE:    ${model_mae:.2f}")
print(f"Baseline MAE: ${baseline_mae:.2f}")

#<Cell 6> Plot Predicted vs. Actual Prices
results = pd.DataFrame({
    "Actual": test[target],
    "Model": predictions,
    "Baseline": baseline,
}).reset_index(drop=True)
print(results.head().round(2))

plt.figure()
plt.scatter(results["Actual"], results["Model"])
plt.title("Microsoft closing price five trading sessions ahead")
plt.xlabel("Actual closing price (USD)")
plt.ylabel("Predicted closing price (USD)")
# The diagonal marks where the prediction equals the actual price.
lowest_actual = results["Actual"].min()
plt.axline((lowest_actual, lowest_actual), slope=1, color="red", label="Perfect prediction")
plt.gca().set_aspect("equal", adjustable="box")
plt.legend()
plt.show()

#<Cell 7> Explore Feature Relationships
# Pair each feature value with the prediction for the same test row.
for feature in features:
    plt.figure()
    plt.scatter(test[feature], predictions)
    plt.title(f"Predicted closing price vs. {feature}")
    plt.xlabel(feature)
    plt.ylabel("Predicted closing price (USD)")
    plt.show()

#<Cell 8> Predict From One Trading Session
# Double brackets keep the selected row as a table for predict().
one_session = test[features].iloc[[0]]
prediction = model.predict(one_session)[0]
actual = test[target].iloc[0]
print(one_session)
print(f"Predicted close: ${prediction:.2f}")
print(f"Actual close:    ${actual:.2f}")

#<Cell 9> Optional Challenge - Train Without Volume
# Keep the training and test rows the same so only the inputs change.
price_features = features.copy()
price_features.remove("Volume")
price_model = LinearRegression()
price_model.fit(train[price_features], train[target])
price_predictions = price_model.predict(test[price_features])
price_mae = mean_absolute_error(test[target], price_predictions)
print(f"With Volume MAE:    ${model_mae:.2f}")
print(f"Without Volume MAE: ${price_mae:.2f}")
