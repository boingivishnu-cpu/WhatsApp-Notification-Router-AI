"""
===========================================
Evaluator
===========================================
"""

import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)

from backend.config import (
    OUTPUT_CSV,
)
class Evaluator:

    def __init__(self):

        print("Evaluator Ready")
    def load_predictions(

        self,

        file_path=OUTPUT_CSV,

    ):

        return pd.read_csv(file_path)
    def evaluate(

        self,

        dataframe,

        truth_column,

    prediction_column,

    ):

        y_true = dataframe[truth_column]

        y_pred = dataframe[prediction_column]

        results = {

            "accuracy": accuracy_score(

                y_true,

                y_pred,

            ),

            "precision": precision_score(

                y_true,

                y_pred,

                average="weighted",

                zero_division=0,

            ),

            "recall": recall_score(

                y_true,

                y_pred,

                average="weighted",

                zero_division=0,

            ),

            "f1": f1_score(

                y_true,

                y_pred,

                average="weighted",

                zero_division=0,

            ),

        }

        return results
    def get_confusion_matrix(

        self,

        dataframe,

        truth_column,

        prediction_column,

    ):

        return confusion_matrix(

            dataframe[truth_column],

            dataframe[prediction_column],

        )
    def report(

        self,

        dataframe,

        truth_column,

        prediction_column,

    ):

            return classification_report(

            dataframe[truth_column],

            dataframe[prediction_column],

            zero_division=0,

        )
    def print_results(

        self,

        results,

    ):

        print("\nEvaluation Results")

        print("-" * 30)

        print(

            "Accuracy :", round(

                results["accuracy"],

                4,

            )

        )

        print(

            "Precision:", round(

                results["precision"],

                4,

            )

        )

        print(

            "Recall   :", round(

                results["recall"],

                4,

            )

        )

        print(

            "F1 Score :", round(

                results["f1"],

                4,

            )

        )
    def run(

        self,

        truth_column,

        prediction_column,

    ):

        dataframe = self.load_predictions()

        results = self.evaluate(

            dataframe,

            truth_column,

            prediction_column,

        )

        self.print_results(

            results,

        )

        print("\nConfusion Matrix")

        print(

            self.get_confusion_matrix(

                dataframe,

                truth_column,

                prediction_column,

            )

        )

        print("\nClassification Report")

        print(

            self.report(

                dataframe,

                truth_column,

                prediction_column,

            )

        )
        