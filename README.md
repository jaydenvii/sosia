# Sosia

Sosia is a machine learning web app that takes your face and finds your historical doppelganger via a classical painting.

## Tech Used

Sosia was built with a React frontend and a FastAPI backend that utilized InsightFace's buffalo_1 model for facial processing. PostgreSQL was used as the database and Docker was used to containerize the whole application.

## Some Examples

<img src="./docs/readme/homepreview.png" alt="Home Preview" width="600">
<img src="./docs/readme/test1.png" alt="Test 1" width="600">
<img src="./docs/readme/test2.png" alt="Test 2" width="600">
<img src="./docs/readme/test3.png" alt="Test 3" width="600">

## Installation

You will need to download the dataset yourself as it is too big for GitHub (~40GB). To do so, create a Kaggle account, generate a **legacy API key**, and agree to the terms of [Painters by Numbers](https://www.kaggle.com/competitions/painter-by-numbers/overview)

Then from your terminal run

```
kaggle competitions download -c painter-by-numbers -f train.zip
```

and extract the zip into the `backend/paintings` directory.

Then run the preprocessing for the images by running

```
python preprocess_parallel.py
```

in the backend container.
