# main.py

# from run_collector import CollectorRunner
from parallel_runner import ParallelCollectorRunner

repositories = [

    ##########################################################
    # Good repositories
    ##########################################################

    {
        "owner": "pallets",
        "repo": "flask",
        "package": "flask",
        "label": 0,
    },

    {
        "owner": "expressjs",
        "repo": "express",
        "package": "express",
        "label": 0,
    },

    {
        "owner": "numpy",
        "repo": "numpy",
        "package": "numpy",
        "label": 0,
    },

]


if __name__ == "__main__":

    #runner = CollectorRunner()
    runner = ParallelCollectorRunner(
    max_workers=5
    )

    runner.run(
        repositories,
        output_file="dataset.json",
    )