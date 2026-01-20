# Sosia

Sosia is a machine learning web app that takes your face and finds your historical doppelganger via a classical painting.

## Some examples

![Home Preview](./docs/readme/homepreview.png)
![Test 1](./docs/readme/test1.png)
![Test 2](./docs/readme/test2.png)
![Test 3](./docs/readme/test3.png)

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
